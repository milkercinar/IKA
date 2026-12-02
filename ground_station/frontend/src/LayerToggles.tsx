// Map layers list (W10, TURAN Ground design "Harita Katmanları"). One switch
// per overlay layer, with the same colour sample the map uses.
// The same switches work for the 2D map and the 3D view (App filters the data),
// so a layer turned off is off in both. Nothing is deleted, only hidden.
// The design's "Yasak bölgeler" layer has no contract message yet (no-go is not
// a canonical command), so it is listed greyed out.
export type LayerKey = "trail" | "area" | "passed" | "route" | "hazards" | "camera";
export type VisibleLayers = Record<LayerKey, boolean>;

export const ALL_LAYERS: VisibleLayers = { trail: true, area: true, passed: true, route: true, hazards: true, camera: true };

const LABELS: { key: LayerKey; label: string; hint: string; swatch: string }[] = [
  { key: "trail", label: "Araç izi", hint: "rover'ın geçtiği yol (local_map)", swatch: "lg-trail" },
  { key: "route", label: "Planlanan rota", hint: "rover'ın tarama için planladığı rota", swatch: "lg-route" },
  { key: "passed", label: "Taranan şerit", hint: "tarama sırasında geçilen şerit (tahmini genişlik)", swatch: "lg-passed" },
  { key: "area", label: "Görev alanı", hint: "gönderilen tarama alanı", swatch: "lg-area" },
  { key: "hazards", label: "Şüpheli noktalar", hint: "rover'ın bildirdiği aday noktalar; listeden çıkanlar gri", swatch: "lg-hazard" },
  { key: "camera", label: "Kamera yönleri", hint: "kameranın gördüğü alan ve nesnelerin yönü (mesafe yok)", swatch: "lg-ray" },
];

interface Props {
  visible: VisibleLayers;
  onToggle: (key: LayerKey) => void;
}

export default function LayerToggles({ visible, onToggle }: Props) {
  return (
    <section className="panel layers-panel">
      <h2>Harita katmanları</h2>
      <ul className="layer-list" role="group" aria-label="harita katmanları">
        {LABELS.map((l) => (
          <li key={l.key} title={l.hint} className={visible[l.key] ? "on" : ""}>
            <label>
              <input type="checkbox" checked={visible[l.key]} onChange={() => onToggle(l.key)} />
              <span>{l.label}</span>
              <i className={l.swatch} />
            </label>
          </li>
        ))}
        <li className="off" title="Yasak bölge (no-go) bugün sözleşmede yok; ADR + yeni sürüm gerekir.">
          <label>
            <input type="checkbox" disabled />
            <span>Yasak bölgeler <small className="na">TBD</small></span>
            <i className="lg-nogo" />
          </label>
        </li>
      </ul>
    </section>
  );
}
