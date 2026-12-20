/** Shared Recharts tooltip: title row plus one row per series, values in text colour. */
export default function ChartTooltip({ active, payload, label, labelFormatter, valueFormatter }) {
  if (!active || !payload?.length) return null
  return (
    <div className="chart-tooltip">
      <div className="tt-title">{labelFormatter ? labelFormatter(label) : label}</div>
      {payload.map((p) => (
        <div className="tt-row" key={p.dataKey}>
          <span className="tt-key">
            <span className="tt-swatch" style={{ background: p.color }} />
            {p.name}
          </span>
          <span className="tt-value">{valueFormatter ? valueFormatter(p.value, p) : p.value}</span>
        </div>
      ))}
    </div>
  )
}
