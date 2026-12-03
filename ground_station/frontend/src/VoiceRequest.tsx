// W08 "Sesli İstek" tab of the mission commands: the operator speaks or types a
// request, the backend turns it into ONE high-level draft (navigate / survey /
// stop / return home) and the operator approves or rejects it. Nothing is sent
// before "Onayla ve gönder". Driving words (ileri, sola, hız, motor) and safety
// bypass are refused by the backend. The draft's target or area is previewed
// on the map (App) so the operator checks it with their own eyes.
import { useEffect, useRef, useState } from "react";
import {
  ACTION_LABEL,
  canApprove,
  type Draft,
  EXAMPLES,
  type Recognizer,
  secondsLeft,
  SPEECH_ERROR_TEXT,
  speechRecognizer,
  STATUS_LABEL,
  transcript,
} from "./voice";

interface Props {
  draft: Draft | null;
  busy: boolean;
  now: number;
  onCreate: (text: string, source: "voice" | "typed") => void;
  onApprove: () => void;
  onReject: () => void;
}

export default function VoiceRequest({ draft, busy, now, onCreate, onApprove, onReject }: Props) {
  const [text, setText] = useState("");
  const [listening, setListening] = useState(false);
  const [micError, setMicError] = useState<string | null>(null);
  const rec = useRef<Recognizer | null>(null);
  const Speech = speechRecognizer();

  useEffect(() => () => rec.current?.stop(), []);

  const listen = () => {
    if (!Speech) return;
    if (listening) {
      rec.current?.stop();
      return;
    }
    const r = new Speech();
    r.lang = "tr-TR";
    r.interimResults = true;
    r.continuous = false;
    r.onresult = (e) => {
      const { text: heard, final } = transcript(e.results);
      setText(heard);
      if (final && heard) onCreate(heard, "voice"); // a draft only; still needs approval
    };
    r.onerror = (e) => setMicError(SPEECH_ERROR_TEXT[e.error] ?? e.error);
    r.onend = () => setListening(false);
    rec.current = r;
    setMicError(null);
    setListening(true);
    r.start();
  };

  const left = draft ? secondsLeft(draft, now) : 0;
  const label = draft ? STATUS_LABEL[draft.status] : null;

  return (
    <div className="mc-body voice">
      <strong>Sesli / yazılı istek</strong>
      <div className="vr-input">
        <button
          className={listening ? "vr-mic on" : "vr-mic"}
          onClick={listen}
          disabled={!Speech}
          title={Speech ? (listening ? "Dinlemeyi bitir" : "Konuş (Türkçe)") : "Bu tarayıcıda konuşma tanıma yok; yazarak kullanın"}
          aria-label="Mikrofon"
        >
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM5 11a7 7 0 0 0 14 0M12 18v3" /></svg>
        </button>
        <input
          value={text}
          maxLength={300}
          placeholder={listening ? "Dinliyorum…" : "ör. x 5 y 3 noktasına git"}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && text.trim() && onCreate(text.trim(), "typed")}
        />
        <button className="ghost" disabled={busy || !text.trim()} onClick={() => onCreate(text.trim(), "typed")}>
          Taslak
        </button>
      </div>
      {micError && <p className="hint">Mikrofon: {micError}</p>}
      {!draft && (
        <p className="detail vr-examples">
          Örnekler: {EXAMPLES.map((x) => <code key={x} onClick={() => setText(x)}>{x}</code>)}
        </p>
      )}

      {draft && label && (
        <div className={`vr-draft ${label.tone}`}>
          <div className="vr-head">
            <span className={`state ${label.tone}`}>{label.text}</span>
            <code>{ACTION_LABEL[draft.action ?? "unknown"] ?? draft.action}</code>
            {draft.decision === null && draft.status === "ready" && <small>{left} sn</small>}
          </div>
          <p className="vr-summary">{draft.summary}</p>
          <small className="vr-said">{draft.source === "voice" ? "Duyulan" : "Yazılan"}: “{draft.text}”</small>
          {draft.problems.map((p) => <p key={p} className="hint">{p}</p>)}
          {draft.warnings.map((w) => <p key={w} className="vr-warn">{w}</p>)}
          {draft.decision === "approved" && <p className="vr-done">✓ Onaylandı ve gönderildi.</p>}
          {draft.decision === "rejected" && <p className="vr-done">Reddedildi, hiçbir şey gönderilmedi.</p>}
          {draft.decision === null && draft.status === "ready" && left === 0 && (
            <p className="hint">Süresi doldu; isteği yeniden söyleyin.</p>
          )}
          {draft.decision === null && (
            <div className="mc-tools">
              <button className="go" disabled={busy || !canApprove(draft, now)} onClick={onApprove}>✓ Onayla ve gönder</button>
              <button className="ghost" disabled={busy} onClick={onReject}>Reddet</button>
            </div>
          )}
        </div>
      )}
      <small className="detail">Taslak kendi başına hiçbir şey göndermez. Ses metne tarayıcıda çevrilir.</small>
    </div>
  );
}
