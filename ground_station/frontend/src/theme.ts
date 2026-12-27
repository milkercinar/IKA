// TURAN brand theme (2026-12-27, owner request): black and white concept colours,
// a dark and a light mode, and the TURAN logo in the top bar (white logo on dark,
// black logo on light). Only the neutral look changes (backgrounds, panels, lines,
// text, buttons, the selected tab). State colours (green ok, amber warn, red bad,
// blue "running"), the map's data layers (rover trail, area, suspected points,
// target) and the detection class colours stay as they were: they carry meaning.
// The choice is kept in the browser (localStorage); the default is dark.

export type Theme = "dark" | "light";

export const THEME_KEY = "turan-theme";
export const THEME_EVENT = "turan-theme";

interface KeyStore {
  getItem(key: string): string | null;
  setItem(key: string, value: string): void;
}

function store(): KeyStore | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null; // storage blocked (private mode): the theme is just not remembered
  }
}

export function readTheme(s: KeyStore | null = store()): Theme {
  try {
    return s?.getItem(THEME_KEY) === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

export function otherTheme(t: Theme): Theme {
  return t === "dark" ? "light" : "dark";
}

// Puts the theme on <html data-theme="..."> (theme.css reads it), remembers it and
// tells the 3D view, which draws its own background.
export function applyTheme(t: Theme, s: KeyStore | null = store()): void {
  if (typeof document !== "undefined") {
    document.documentElement.dataset.theme = t;
    document.documentElement.style.colorScheme = t;
  }
  try {
    s?.setItem(THEME_KEY, t);
  } catch {
    // not remembered, still applied
  }
  if (typeof window !== "undefined") window.dispatchEvent(new CustomEvent(THEME_EVENT, { detail: t }));
}

// Logo files in public/brand, cut from the owner's logos (logos/turan_beyaz.png,
// logos/turan_siyah.png): the wolf mark and the "TURAN" word under it.
export function brandLogos(t: Theme): { mark: string; word: string } {
  const c = t === "light" ? "siyah" : "beyaz";
  return { mark: `/brand/turan_kurt_${c}.png`, word: `/brand/turan_yazi_${c}.png` };
}

// 3D view background and grid. The 3D view stays dark in both themes: the point
// cloud is coloured by height / camera colour and its light points vanish on white
// (checked 2026-12-27). Light mode only lifts it to a softer dark grey.
export function sceneColors(t: Theme): { background: number; gridMajor: number; grid: number } {
  return t === "light"
    ? { background: 0x1c1c1c, gridMajor: 0x4a4a4a, grid: 0x2c2c2c }
    : { background: 0x0b0b0b, gridMajor: 0x3a3a3a, grid: 0x1f1f1f };
}

export const THEME_TEXT: Record<Theme, string> = { dark: "Koyu tema", light: "Açık tema" };
