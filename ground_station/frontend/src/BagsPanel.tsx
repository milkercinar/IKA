// "Kayitlar" paneli: ~/ika_bags klasorundeki rosbag kayitlari.
// Her kayit icin ozet (tarih, sure, boyut, topic'ler) ve hazirsa CSV/Excel
// indirme baglantilari. Cevirme isi ground_station/tools/bag_to_csv.py'dedir.
import { useCallback, useEffect, useState } from "react";
import { exportUrl, formatDuration, formatSize, getBags, sortExports, type BagInfo } from "./bags";

export default function BagsPanel() {
  const [bags, setBags] = useState<BagInfo[]>([]);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    getBags()
      .then((list) => {
        setBags(list);
        setError(null);
      })
      .catch((e) => setError(e instanceof Error ? e.message : String(e)));
  }, []);

  useEffect(refresh, [refresh]);

  return (
    <section className="panel bags-panel">
      <div className="bags-head">
        <h2>Kayıtlar <span>{bags.length}</span></h2>
        <button className="ghost" onClick={refresh}>Yenile</button>
      </div>
      {error && <p className="error">Kayıtlar okunamadı: {error}</p>}
      {!error && bags.length === 0 && <p className="empty">~/ika_bags klasöründe kayıt yok.</p>}
      <ul className="bag-list">
        {bags.map((bag) => (
          <li key={bag.name}>
            <details>
              <summary>
                <strong>{bag.name}</strong>
                <span className={bag.exports.length ? "badge ok" : "badge"}>
                  {bag.exports.length ? "CSV hazır" : "çevrilmedi"}
                </span>
                <small>
                  {new Date(bag.start_time).toLocaleString("tr-TR")} · {formatDuration(bag.duration_s)} ·{" "}
                  {formatSize(bag.size_bytes)} · {bag.topics.length} topic
                </small>
              </summary>
              {bag.exports.length > 0 ? (
                <div className="bag-files">
                  {sortExports(bag.exports).map((file) => (
                    <a key={file} href={exportUrl(bag.name, file)} download>
                      {file.endsWith(".xlsx") ? "Excel (tüm topic'ler)" : file}
                    </a>
                  ))}
                </div>
              ) : (
                <p className="hint">
                  Çevirmek için: <code>bag_to_csv.py ~/ika_bags/{bag.name} --excel</code>
                </p>
              )}
              <table className="bag-topics">
                <tbody>
                  {bag.topics.map((t) => (
                    <tr key={t.name} title={t.type}>
                      <td>{t.name}</td>
                      <td><code>{t.message_count}</code></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </details>
          </li>
        ))}
      </ul>
    </section>
  );
}
