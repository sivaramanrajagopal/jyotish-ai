/**
 * Compact current MD–AD strip. Reads existing chart.dasha only.
 */
export default function DashaStick({ chart, onOpenChart }) {
  const md = chart?.dasha?.mahadasha
  const ad = chart?.dasha?.bhukti
  if (!md?.planet) return null
  const label = `${md.planet}–${ad?.planet || '—'} · bhukti to ${ad?.end || md.end || '—'}`
  return (
    <div className="dasha-stick" role="status">
      <button type="button" className="dasha-stick__btn" onClick={onOpenChart}>
        <span className="dasha-stick__k">Dasha</span>
        <span className="dasha-stick__v">{label}</span>
      </button>
    </div>
  )
}
