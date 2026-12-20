import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import useChartColors from '../../hooks/useChartColors'
import { formatAxisTime, formatDateTime, formatPercent } from '../../utils/formatters'
import ChartTooltip from './ChartTooltip'

const SERIES = [
  { key: 'max_probability', name: 'Highest machine', color: 'series2' },
  { key: 'avg_probability', name: 'Fleet average', color: 'series1' },
]

/** Fleet-wide hourly failure risk: average and worst machine. */
export default function RiskTrendChart({ data, height = 260 }) {
  const c = useChartColors()
  const last = data.length - 1

  // Name each line at its right end, so identity never relies on colour alone.
  const endLabel = (name) =>
    function EndLabel({ x, y, index }) {
      if (index !== last) return null
      return (
        <text x={x + 8} y={y} dy={4} fill={c.text} fontSize={11}>
          {name}
        </text>
      )
    }

  return (
    <>
      <div className="chart-legend" style={{ marginBottom: 8 }}>
        {SERIES.map((s) => (
          <span key={s.key}>
            <i style={{ background: c[s.color] }} />
            {s.name}
          </span>
        ))}
      </div>
      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={data} margin={{ top: 10, right: 104, bottom: 0, left: 0 }}>
          <CartesianGrid stroke={c.grid} vertical={false} />
          <XAxis
            dataKey="timestamp"
            tickFormatter={formatAxisTime}
            tick={{ fill: c.axis, fontSize: 11 }}
            axisLine={{ stroke: c.grid }}
            tickLine={false}
            minTickGap={50}
          />
          <YAxis
            domain={[0, 1]}
            ticks={[0, 0.25, 0.5, 0.75, 1]}
            tickFormatter={(v) => formatPercent(v)}
            tick={{ fill: c.axis, fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            width={44}
          />
          <Tooltip
            cursor={{ stroke: c.axis, strokeDasharray: '3 3' }}
            content={<ChartTooltip labelFormatter={formatDateTime} valueFormatter={(v) => formatPercent(v, 1)} />}
          />
          {SERIES.map((s) => (
            <Line
              key={s.key}
              type="monotone"
              dataKey={s.key}
              name={s.name}
              stroke={c[s.color]}
              strokeWidth={2}
              dot={false}
              activeDot={{ r: 4, stroke: c.surface, strokeWidth: 2 }}
              label={endLabel(s.name)}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </>
  )
}
