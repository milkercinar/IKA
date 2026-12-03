"""Operator requests (voice or typed) -> high-level mission DRAFTS. Never sends anything.

W08 (deadlines.pdf, Ground Station): "Sesli istekleri önce yüksek seviyeli
taslak/operatör kontrolü olarak ele al." AGENTS.md / AI_ARCHITECTURE.md: an
agent or voice layer may only *propose* approved high-level actions; it never
drives motors, never bypasses Nav2/safety/E-stop and never invents coordinates.

How it works
- The browser turns speech into text (Web Speech API) or the operator types.
  Only TEXT reaches the backend; audio never does.
- `parse_request(text)` maps the text to ONE of the four actions the MQTT
  contract has a command for: navigate_to, survey_area, stop, return_home.
  It is a small rule-based Turkish parser: same text -> same draft, offline,
  testable. (An LLM could later fill the same draft shape; the boundary stays.)
- Numbers are taken only from the text. Nothing is guessed: a missing x/y or
  survey corner makes the draft `needs_input`, never a made-up value.
- Low-level driving ("ileri git", "sola dön", "hızlan", "motor") and safety
  bypass ("E-stop'u kapat", "Nav2'yi atla") are `rejected`.
- Actions the agent API names but the contract has no command for yet
  (capture_image, inspect, generate_report) are `rejected` as not available.
- DraftStore keeps drafts in memory for DRAFT_TTL_SECONDS and lets each ready
  draft be approved ONCE. Approval is what sends the command (main.py), through
  the same schema validation as the normal mission buttons.

Texts are Turkish because the operator reads them; field values stay English.
"""

from __future__ import annotations

import math
import re
import threading
import time
import uuid
from typing import Callable

from .events import iso_time

DRAFT_TTL_SECONDS = 120.0
MAX_DRAFTS = 50
# Not a rover limit: only a "did you mean this?" warning for very far targets.
FAR_WARNING_M = 200.0

ACTIONS = ("navigate_to", "survey_area", "stop", "return_home")

# action -> MQTT command key (compatibility/mqtt_contract.yaml)
COMMAND_KEYS = {
    "navigate_to": "command_navigate",
    "survey_area": "command_survey_area",
    "stop": "command_stop",
    "return_home": "command_return_home",
}

# ---- text normalisation ------------------------------------------------------

_UNITS = {
    "sıfır": 0, "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5,
    "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
}
_TENS = {
    "on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50,
    "altmış": 60, "yetmiş": 70, "seksen": 80, "doksan": 90, "yüz": 100,
}


def normalize(text: str) -> str:
    """Lower-case the Turkish way (I->ı, İ->i), drop suffixes after numbers
    ("5'e" -> "5"), turn number words into digits and "eksi 3" into "-3"."""
    t = text.replace("I", "ı").replace("İ", "i").lower()
    t = t.replace("’", "'").replace("`", "'")
    t = t.replace("−", "-")
    # 2,5 -> 2.5 (decimal comma); "2, 5" with a space stays two numbers
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)
    t = re.sub(r"[;:=()\[\]{}!?\"]", " ", t)
    t = re.sub(r",", " , ", t)
    t = re.sub(r"(\d)'\w+", r"\1", t)          # 5'e, 10'a, 3'ten
    # speech engines glue labels and numbers: "X5Y3", "x5,y-3" -> "x 5 y 3"
    t = re.sub(r"(?<![a-zçğıöşü])([xy])\s*(-?\d)", r"\1 \2", t)
    t = re.sub(r"(\d)([xy])(?=\s*-?\d)", r"\1 \2", t)
    t = re.sub(r"(?<![a-zçğıöşü])([xy]) (-?\d+(?:\.\d+)?)([xy])(?=\s*-?\d)", r"\1 \2 \3", t)
    t = re.sub(r"(\d)\s*(metre|metreye|metrede|m)\b", r"\1 ", t)
    t = _words_to_digits(t)
    t = re.sub(r"\beksi\s+(\d)", r"-\1", t)
    t = re.sub(r"(?<![\w.])-\s+(\d)", r"-\1", t)
    return re.sub(r"\s+", " ", t).strip()


def _words_to_digits(t: str) -> str:
    out: list[str] = []
    words = t.split(" ")
    i = 0
    while i < len(words):
        w = re.sub(r"'\w+$", "", words[i])
        if w in _TENS or w in _UNITS:
            value = 0
            if w in _TENS:
                value = _TENS[w]
                nxt = re.sub(r"'\w+$", "", words[i + 1]) if i + 1 < len(words) else ""
                if nxt in _UNITS and nxt != "sıfır" and value < 100:
                    value += _UNITS[nxt]
                    i += 1
            else:
                value = _UNITS[w]
            # "bir" alone is usually the article "a/one" in Turkish: keep the word
            # unless it is clearly a number (next to another number or a label).
            if w == "bir" and not _numberish_neighbour(words, i):
                out.append(words[i])
            else:
                out.append(str(value))
        else:
            out.append(words[i])
        i += 1
    return " ".join(out)


def _numberish_neighbour(words: list[str], i: int) -> bool:
    near = words[max(0, i - 1): i] + words[i + 1: i + 2]
    return any(re.fullmatch(r"-?\d+(\.\d+)?|x|y|eksi|ile|,", n) or n in _UNITS or n in _TENS for n in near)


_NUM = r"-?\d+(?:\.\d+)?"


def numbers(t: str) -> list[float]:
    return [float(n) for n in re.findall(rf"(?<![\w.]){_NUM}(?![\w])", t)]


# ---- intent words (checked on normalized text) ----------------------------------

_SAFETY_BYPASS = re.compile(
    r"e-?stop|acil (stop|durdurma)\w* (kapat|devre)|güvenli\w* (kapat|devre|atla|kaldır)"
    r"|engel\w* (algı\w* )?(kapat|atla|yok ?say)|nav2|collision|çarpışma\w* (kapat|atla)"
)
_STOP = re.compile(r"\b(dur|durdur|durun|stop|iptal|vazgeç|kes)\b")
_RETURN = re.compile(
    r"\b(eve|üsse|başlangıca|başlangıç noktasına|başa|home)\s+(dön|git|gel)\w*|\bgeri\s+dön\w*|\bgeri\s+gel\w*|return home"
)
_LOW_LEVEL = re.compile(
    r"\b(ileri|geri|sola|sağa|sol|sağ)\w*\s+(git|gel|dön|sür|kay|çevir)\w*"
    r"|\b(hızlan|yavaşla|gaz|fren|motor|tekerlek|palet|manuel|joystick|direksiyon|teleop)\w*"
    r"|\bhız\w*\s+(\S+\s+)?(yap|art|azal|ver|çık)\w*|\bcmd_vel\b|\bkendi etrafında\b"
)
_SURVEY = re.compile(r"\b(tara|tarama|tarat|taran|survey|keşif|keşfet)\w*")
_NAVIGATE = re.compile(r"\b(git|gid|ilerle|yönel|ulaş|noktasına|hedef|konumuna|navigate)\w*")
_UNSUPPORTED = {
    "capture_image": re.compile(r"\b(fotoğraf|foto|resim|görüntü al|kare al|çek)\w*"),
    "inspect": re.compile(r"\b(incele|yakından bak|kontrol et)\w*"),
    "generate_report": re.compile(r"\b(rapor)\w*"),
}
_URGENT = re.compile(r"\b(acil|hemen|tehlike)\w*")
_CANCEL = re.compile(r"\b(iptal|vazgeç)\w*")
_HEADING = re.compile(rf"\b(yön|yönü|yönelim|yönelimi|açı|açısı|heading)\s+({_NUM})\s*(derece|°)?")


def parse_request(text: str, active_mission_id: str | None = None) -> dict:
    """Text -> draft dict (without id/time; DraftStore adds those)."""
    norm = normalize(text)
    draft: dict = {
        "text": text,
        "normalized": norm,
        "action": None,
        "status": "needs_input",
        "summary": "",
        "params": None,
        "problems": [],
        "warnings": [],
    }
    if not norm:
        draft.update(status="rejected", summary="Boş istek.")
        draft["problems"].append("İstek boş. Ne yapılacağını söyleyin ya da yazın.")
        return draft

    if _SAFETY_BYPASS.search(norm):
        draft.update(action="not_allowed", status="rejected", summary="Güvenlik zinciri kapatılamaz.")
        draft["problems"].append(
            "E-stop, Nav2 ya da engel güvenliği sesle/yazıyla kapatılamaz veya atlanamaz."
        )
        return draft

    is_return = bool(_RETURN.search(norm))
    is_stop = bool(_STOP.search(norm))
    # "geri dön" is return_home, not low-level; check low-level on the rest.
    low_level_text = _RETURN.sub(" ", norm)
    is_low = bool(_LOW_LEVEL.search(low_level_text))
    is_survey = bool(_SURVEY.search(norm))
    is_nav = bool(_NAVIGATE.search(low_level_text)) and not is_low

    if is_stop:
        # Stopping is always allowed and wins over everything else in the sentence.
        return _stop(draft, norm, active_mission_id)

    if is_low:
        draft.update(action="not_allowed", status="rejected", summary="Doğrudan sürüş komutu verilmez.")
        draft["problems"].append(
            "Ground Station motoru, hızı veya yönü doğrudan sürmez. Bir hedef nokta "
            "(ör. 'x 5 y 3 noktasına git'), tarama alanı, dur ya da eve dön söyleyin."
        )
        return draft

    found = [a for a, hit in (("return_home", is_return), ("survey_area", is_survey), ("navigate_to", is_nav)) if hit]
    if len(found) > 1 and not (found == ["survey_area", "navigate_to"]):
        draft.update(action=found[0], status="needs_input", summary="Birden çok eylem var.")
        draft["problems"].append(
            "Bir taslakta tek eylem olur. İstekleri ayrı ayrı söyleyin (önce biri, sonra diğeri)."
        )
        return draft
    if is_return:
        return _return_home(draft, norm)
    if is_survey:
        return _survey(draft, norm)
    if is_nav:
        return _navigate(draft, norm)

    for action, pattern in _UNSUPPORTED.items():
        if pattern.search(norm):
            draft.update(action=action, status="rejected", summary="Bu eylem henüz yok.")
            draft["problems"].append(
                f"'{action}' üst düzey eylem listesinde var ama MQTT sözleşmesinde komutu yok (TBD)."
            )
            return draft

    draft.update(action="unknown", status="rejected", summary="İstek anlaşılmadı.")
    draft["problems"].append(
        "Anlaşılan eylemler: bir noktaya git, alan tara, dur, eve dön. "
        "Örnek: 'x 5 y 3 noktasına git', '0 0 ile 10 8 arasını tara'."
    )
    return draft


def _stop(draft: dict, norm: str, active_mission_id: str | None) -> dict:
    reason = "safety_request" if _URGENT.search(norm) else "mission_cancel" if _CANCEL.search(norm) else "operator_request"
    draft["action"] = "stop"
    if not active_mission_id:
        draft.update(status="needs_input", summary="Durdurulacak görev yok.")
        draft["problems"].append("Şu an çalışan bir görev görünmüyor; durdurulacak görev yok.")
        draft["params"] = {"mission_id": None, "reason": reason}
        return draft
    draft["params"] = {"mission_id": active_mission_id, "reason": reason}
    draft.update(status="ready", summary=f"Görevi durdur ({active_mission_id[:8]}…, neden: {reason}).")
    draft["warnings"].append("Ekrandaki Durdur bir yazılım komutudur; fiziksel E-stop değildir.")
    return draft


def _return_home(draft: dict, norm: str) -> dict:
    reason = "safety_request" if _URGENT.search(norm) else "operator_request"
    draft.update(
        action="return_home",
        status="ready",
        params={"home_reference": "configured_home", "reason": reason},
        summary=f"Ayarlı başlangıç noktasına dön (neden: {reason}).",
    )
    return draft


def _heading(norm: str) -> tuple[float | None, str]:
    m = _HEADING.search(norm)
    if not m:
        return None, norm
    deg = float(m.group(2))
    rad = math.atan2(math.sin(math.radians(deg)), math.cos(math.radians(deg)))
    return round(rad, 4), norm[: m.start()] + " " + norm[m.end():]


def _labelled_xy(norm: str) -> tuple[float | None, float | None]:
    x = re.search(rf"\bx\s*({_NUM})", norm)
    y = re.search(rf"\by\s*({_NUM})", norm)
    return (float(x.group(1)) if x else None, float(y.group(1)) if y else None)


def _navigate(draft: dict, norm: str) -> dict:
    draft["action"] = "navigate_to"
    if re.search(r"\b(enlem|boylam|latitude|longitude|gps|wgs)\w*", norm):
        draft.update(status="rejected", summary="WGS84 hedef kapalı.")
        draft["problems"].append(
            "Enlem/boylam hedefi şimdilik kapalı (WGS84_DISABLED, RTK FIX + georeferans kararı bekleniyor). "
            "Yerel harita x/y metre söyleyin."
        )
        return draft
    yaw, rest = _heading(norm)
    x, y = _labelled_xy(rest)
    if x is None or y is None:
        nums = numbers(rest)
        if x is None and y is None and len(nums) == 2:
            x, y = nums
    if x is None or y is None:
        draft["summary"] = "Hedef nokta eksik."
        draft["problems"].append(
            "Hedefin x ve y değerini metre olarak söyleyin (ör. 'x 5 y 3 noktasına git' ya da '5, 3 noktasına git')."
        )
        return draft
    target = {"x_m": x, "y_m": y, "yaw_rad": yaw if yaw is not None else 0.0}
    if yaw is None:
        draft["warnings"].append("Yön söylenmedi: varış yönü 0° (+x yönü) alındı.")
    if math.hypot(x, y) > FAR_WARNING_M:
        draft["warnings"].append(f"Hedef başlangıca {math.hypot(x, y):.0f} m uzakta; doğru mu?")
    draft.update(
        status="ready",
        params={"coordinate_system": "local_map", "target": target},
        summary=f"Yerel haritada x={_fmt(x)} m, y={_fmt(y)} m noktasına git"
        + (f", varış yönü {math.degrees(target['yaw_rad']):.0f}°." if yaw is not None else "."),
    )
    return draft


def _survey(draft: dict, norm: str) -> dict:
    draft["action"] = "survey_area"
    nums = numbers(norm)
    if len(nums) != 4:
        draft["summary"] = "Tarama alanı eksik."
        draft["problems"].append(
            "Dikdörtgen alanın iki karşı köşesini söyleyin: '0 0 ile 10 8 arasını tara' "
            "(x1 y1 ile x2 y2). Çokgen alanı Görev Planlama'da haritada çizin."
        )
        return draft
    x1, y1, x2, y2 = nums
    if x1 == x2 or y1 == y2:
        draft["summary"] = "Alanın genişliği sıfır."
        draft["problems"].append("İki köşenin x'leri ve y'leri farklı olmalı; yoksa alan bir çizgi olur.")
        return draft
    lo_x, hi_x, lo_y, hi_y = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
    if (hi_x - lo_x) * (hi_y - lo_y) < 1:
        draft["summary"] = "Alan çok küçük."
        draft["problems"].append("Alan 1 m²'den küçük; köşeleri en az 1 m² olacak şekilde söyleyin.")
        return draft
    boundary = [
        {"x_m": lo_x, "y_m": lo_y},
        {"x_m": hi_x, "y_m": lo_y},
        {"x_m": hi_x, "y_m": hi_y},
        {"x_m": lo_x, "y_m": hi_y},
    ]
    if max(abs(v) for v in nums) > FAR_WARNING_M:
        draft["warnings"].append(f"Alan köşesi {FAR_WARNING_M:.0f} m'den uzakta; doğru mu?")
    draft["warnings"].append(
        "Şüpheli işaret mayın değildir; işaret yok da güvenli demek değildir (scanned_no_indication)."
    )
    w, h = hi_x - lo_x, hi_y - lo_y
    draft.update(
        status="ready",
        params={"boundary": boundary},
        summary=f"x {_fmt(lo_x)}…{_fmt(hi_x)} m, y {_fmt(lo_y)}…{_fmt(hi_y)} m dikdörtgenini tara "
        f"({_fmt(w)} × {_fmt(h)} m = {_fmt(w * h)} m²).",
    )
    return draft


def _fmt(v: float) -> str:
    return f"{v:g}"


# ---- store: TTL + single use ------------------------------------------------------


class DraftError(Exception):
    def __init__(self, code: str, status: int):
        super().__init__(code)
        self.code = code
        self.status = status


class DraftStore:
    def __init__(self, ttl: float = DRAFT_TTL_SECONDS, clock: Callable[[], float] = time.time):
        self.ttl = ttl
        self.clock = clock
        self._drafts: dict[str, dict] = {}
        self._lock = threading.Lock()

    def create(self, text: str, source: str, active_mission_id: str | None) -> dict:
        draft = parse_request(text, active_mission_id)
        now = self.clock()
        draft.update(
            draft_id=str(uuid.uuid4()),
            source=source,
            created_at=iso_time(now),
            expires_at=iso_time(now + self.ttl),
            decision=None,
            sent=None,
        )
        with self._lock:
            self._drafts[draft["draft_id"]] = {**draft, "_t": now}
            while len(self._drafts) > MAX_DRAFTS:
                self._drafts.pop(next(iter(self._drafts)))
        return draft

    def take_for_approval(self, draft_id: str) -> dict:
        """Mark a ready draft as approved and return it; each draft only once."""
        with self._lock:
            d = self._drafts.get(draft_id)
            if d is None:
                raise DraftError("DRAFT_NOT_FOUND", 404)
            if d["decision"] is not None:
                raise DraftError("DRAFT_ALREADY_DECIDED", 409)
            if self.clock() - d["_t"] > self.ttl:
                raise DraftError("DRAFT_EXPIRED", 410)
            if d["status"] != "ready":
                raise DraftError("DRAFT_NOT_READY", 409)
            d["decision"] = "approved"
            return {k: v for k, v in d.items() if k != "_t"}

    def reject(self, draft_id: str) -> dict:
        with self._lock:
            d = self._drafts.get(draft_id)
            if d is None:
                raise DraftError("DRAFT_NOT_FOUND", 404)
            if d["decision"] is not None:
                raise DraftError("DRAFT_ALREADY_DECIDED", 409)
            d["decision"] = "rejected"
            return {k: v for k, v in d.items() if k != "_t"}

    def release(self, draft_id: str) -> None:
        """Sending failed (e.g. broker down): the draft may be approved again."""
        with self._lock:
            if draft_id in self._drafts:
                self._drafts[draft_id]["decision"] = None

    def mark_sent(self, draft_id: str, result: dict | None) -> None:
        with self._lock:
            if draft_id in self._drafts:
                self._drafts[draft_id]["sent"] = result

    def recent(self, limit: int = 20) -> list[dict]:
        with self._lock:
            items = list(self._drafts.values())[-limit:]
        return [{k: v for k, v in d.items() if k != "_t"} for d in reversed(items)]
