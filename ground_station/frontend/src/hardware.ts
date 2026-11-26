// Hardware delivery status (W06), from GET /api/hardware (backend hardware.py,
// which reads config/hardware/bom.yaml read-only).
// Four groups are shown apart: Ölçüldü / Geldi, ölçülmedi / Gelecek / Gelmedi
// (+ Bilinmiyor for a state the backend does not know; never guessed).
// Delivery is not the data source: until runtime_mode is "real", every value on
// screen comes from Fake Rover / Gazebo.

export type HardwareGroup = "olculdu" | "geldi" | "gelecek" | "gelmedi" | "bilinmiyor";

export const GROUP_ORDER: HardwareGroup[] = ["olculdu", "geldi", "gelecek", "gelmedi", "bilinmiyor"];

export interface HardwareItem {
  key: string;
  name: string;
  group: HardwareGroup;
  group_label: string;
  physical_state: string | null;
  physical_text: string;
  selection_state: string | null;
  selection_text: string;
  model: string;
  screen_source: string | null;
}

export interface HardwareStatus {
  available: boolean;
  source: string;
  status_date?: string;
  operating_mode?: string;
  error?: string;
  groups: Record<HardwareGroup, string>;
  counts: Partial<Record<HardwareGroup, number>>;
  components: HardwareItem[];
}

export interface HardwareSection {
  group: HardwareGroup;
  label: string;
  items: HardwareItem[];
}

// Groups in a fixed order; empty groups are kept, so "Ölçüldü 0" is visible too.
// "Bilinmiyor" is only shown when something is in it.
export function hardwareSections(status: HardwareStatus | null): HardwareSection[] {
  if (!status?.available) return [];
  return GROUP_ORDER.map((group) => ({
    group,
    label: status.groups[group] ?? group,
    items: status.components.filter((c) => c.group === group),
  })).filter((s) => s.group !== "bilinmiyor" || s.items.length > 0);
}

// CSS class for the group badge: measured = ok, here-but-unmeasured / unknown = warn.
export function groupClass(group: HardwareGroup): string {
  if (group === "olculdu") return "badge ok";
  if (group === "geldi" || group === "bilinmiyor") return "badge warn";
  return "badge";
}
