import { useState } from 'react'

/**
 * Card wrapper that lets the reader switch a chart to a plain table view
 * (an accessible alternative to reading values off the chart).
 */
export default function DataTableToggle({ title, subtitle, actions, columns, rows, children }) {
  const [view, setView] = useState('chart')
  return (
    <div className="card">
      <div className="card-header">
        <div>
          <h2>{title}</h2>
          {subtitle && <p>{subtitle}</p>}
        </div>
        <div className="btn-group">
          {actions}
          <div className="segmented" role="tablist" aria-label="View">
            <button className={view === 'chart' ? 'active' : ''} onClick={() => setView('chart')}>
              Chart
            </button>
            <button className={view === 'table' ? 'active' : ''} onClick={() => setView('table')}>
              Table
            </button>
          </div>
        </div>
      </div>
      {view === 'chart' ? (
        children
      ) : (
        <div className="table-wrap" style={{ maxHeight: 320, overflowY: 'auto' }}>
          <table className="table">
            <thead>
              <tr>
                {columns.map((c) => (
                  <th key={c.key} className={c.align === 'right' ? 'right' : ''}>
                    {c.label}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row, i) => (
                <tr key={i}>
                  {columns.map((c) => (
                    <td key={c.key} className={c.align === 'right' ? 'right num' : ''}>
                      {c.format ? c.format(row[c.key], row) : row[c.key]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
