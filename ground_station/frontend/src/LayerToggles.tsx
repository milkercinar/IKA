// Three switches above the map: which overlay layers are drawn.
// The same switches work for the 2D map and the 3D view (App filters the data),
// so a layer turned off is off in both. Nothing is deleted, only hidden.
export type LayerKey = "survey" | "hazards" | "camera";
export type VisibleLayers = Record<LayerKey, boolean>;

export const ALL_LAYERS: VisibleLayers = { survey: true, hazards: true, camera: true };

const LABELS: { key: LayerKey; label: string; hint: string }[] = [
  { key: "survey", label: "Tarama", hint: "tarama alanı, geçilen şerit, plan rota" },
  { key: "hazards", label: "Şüpheli noktalar", hint: "rover'ın bildirdiği noktalar; listeden çıkanlar gri" },
  { key: "camera", label: "Kamera yönleri", hint: "kameranın gördüğü alan ve nesnelerin yönü (mesafe yok)" },
];

interface Props {
  visible: VisibleLayers;
  onToggle: (key: LayerKey) => void;
}

export default function LayerToggles({ visible, onToggle }: Props) {
  return (
    <div className="layer-toggles" role="group" aria-label="harita katmanları">
      <span className="lt-title">Katmanlar</span>
      {LABELS.map((l) => (
        <label key={l.key} title={l.hint} className={visible[l.key] ? "on" : ""}>
          <input type="checkbox" checked={visible[l.key]} onChange={() => onToggle(l.key)} />
          {l.label}
        </label>
      ))}
    </div>
  );
}
