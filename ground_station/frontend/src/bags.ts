// Kayitlar (rosbag) paneli icin veri tipleri, backend cagrisi ve kucuk yardimcilar.
// Backend ~/ika_bags klasorunu okur: GET /api/bags ve
// GET /api/bags/{bag}/files/{dosya} (CSV/Excel indirme).

export interface BagTopic {
  name: string;
  type: string;
  message_count: number;
}

export interface BagInfo {
  name: string;
  start_time: string; // ISO, UTC
  duration_s: number;
  message_count: number;
  storage: string;
  size_bytes: number;
  topics: BagTopic[];
  exports: string[]; // hazir CSV/Excel dosyalari; bos ise henuz cevrilmedi
}

export async function getBags(): Promise<BagInfo[]> {
  const response = await fetch("/api/bags");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

export function exportUrl(bag: string, file: string): string {
  return `/api/bags/${encodeURIComponent(bag)}/files/${encodeURIComponent(file)}`;
}

// 101.5 -> "1 dk 42 sn", 42 -> "42 sn"
export function formatDuration(seconds: number): string {
  const total = Math.round(seconds);
  const min = Math.floor(total / 60);
  const sec = total % 60;
  return min > 0 ? `${min} dk ${sec} sn` : `${sec} sn`;
}

// 82968311 -> "79.1 MB"
export function formatSize(bytes: number): string {
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${bytes} B`;
}

// Excel once, sonra CSV'ler alfabetik.
export function sortExports(files: string[]): string[] {
  return [...files].sort((a, b) => Number(b.endsWith(".xlsx")) - Number(a.endsWith(".xlsx")) || a.localeCompare(b));
}
