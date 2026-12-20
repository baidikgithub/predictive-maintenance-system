import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import useChartColors from '../../hooks/useChartColors'
import { formatAxisTime, formatDateTime, formatNumber } from '../../utils/formatters'
import ChartTooltip from './ChartTooltip'

/** One sensor over time. Used as a small multiple: each sensor has its own unit, so its own chart. */
export default function SensorTrendChart({ readings, sensor, height = 150 }) {
  const c = useChartColors()
  const latest = readings.length ? readings[readings.length - 1][sensor.key] : null

  return (
    <div>
      <div className="chart-title-row">
        <h3>
          {sensor.label} <span className="muted small">({sensor.unit})</span>
        </h3>
        <span className="latest">
          {formatNumber(latest, sensor.digits)} <span className="muted small">{sensor.unit}</span>
        </span>
      </div>
      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={readings} margin={{ top: 6, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid stroke={c.grid} vertical={false} />
          <XAxis
            dataKey="timestamp"
            tickFormatter={formatAxisTime}
            tick={{ fill: c.axis, fontSize: 11 }}
            axisLine={{ stroke: c.grid }}
            tickLine={false}
            minTickGap={40}
          />
          <YAxis
            domain={['auto', 'auto']}
            tick={{ fill: c.axis, fontSize: 11 }}
            axisLine={false}
            tickLine={false}
            width={48}
            tickFormatter={(v) => formatNumber(v, sensor.digits > 1 ? 1 : 0)}
          />
          <Tooltip
            cursor={{ stroke: c.axis, strokeDasharray: '3 3' }}
            content={
              <ChartTooltip
                labelFormatter={formatDateTime}
                valueFormatter={(v) => `${formatNumber(v, sensor.digits)} ${sensor.unit}`}
              />
            }
          />
          <Line
            type="monotone"
            dataKey={sensor.key}
            name={sensor.label}
            stroke={c.series1}
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 4, stroke: c.surface, strokeWidth: 2 }}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}
