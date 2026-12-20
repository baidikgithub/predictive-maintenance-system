import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import useChartColors from '../../hooks/useChartColors'
import { CRITICAL_THRESHOLD, FAILURE_LABELS, WARNING_THRESHOLD } from '../../utils/constants'
import { formatAxisTime, formatDateTime, formatPercent } from '../../utils/formatters'
import ChartTooltip from './ChartTooltip'

/** Failure probability over time for one machine, with warning/critical thresholds. */
export default function ProbabilityTrendChart({ predictions, height = 240 }) {
  const c = useChartColors()
  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={predictions} margin={{ top: 10, right: 80, bottom: 0, left: 0 }}>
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
        <ReferenceLine
          y={WARNING_THRESHOLD}
          stroke={c.warning}
          strokeDasharray="4 4"
          label={{ value: `Warning ${formatPercent(WARNING_THRESHOLD)}`, position: 'right', fill: c.text, fontSize: 11 }}
        />
        <ReferenceLine
          y={CRITICAL_THRESHOLD}
          stroke={c.critical}
          strokeDasharray="4 4"
          label={{ value: `Critical ${formatPercent(CRITICAL_THRESHOLD)}`, position: 'right', fill: c.text, fontSize: 11 }}
        />
        <Tooltip
          cursor={{ stroke: c.axis, strokeDasharray: '3 3' }}
          content={
            <ChartTooltip
              labelFormatter={formatDateTime}
              valueFormatter={(v, p) =>
                `${formatPercent(v)} · ${FAILURE_LABELS[p.payload.predicted_failure_type] || ''}`
              }
            />
          }
        />
        <Line
          type="monotone"
          dataKey="failure_probability"
          name="Failure probability"
          stroke={c.series1}
          strokeWidth={2}
          dot={false}
          activeDot={{ r: 4, stroke: c.surface, strokeWidth: 2 }}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
