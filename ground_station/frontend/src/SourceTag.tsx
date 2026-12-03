// Small label that says where a panel's data comes from (W14). See sources.ts.
import type { Source } from "./sources";

export default function SourceTag({ source, prefix }: { source: Source; prefix?: string }) {
  return (
    <span className={`src-tag src-${source.key}`} title={source.text} data-source={source.key}>
      {prefix ? `${prefix} ` : ""}{source.short}
      {source.simulated && source.key !== "sample" && source.key !== "unknown" && <small> · sim</small>}
    </span>
  );
}
