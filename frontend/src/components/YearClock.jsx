/**
 * Open now / Next / this month’s sky. Dasha is the clock; sky is weather.
 */
const TONE = {
  holds: 'ch-tone--holds',
  available: 'ch-tone--available',
  ordinary: 'ch-tone--ordinary',
  careful: 'ch-tone--careful',
  thinner: 'ch-tone--thinner',
  watch: 'ch-tone--ordinary',
  challenging: 'ch-tone--careful',
}

function Tone({ value, label }) {
  const cls = TONE[value] || TONE.ordinary
  return <span className={`ch-tone ${cls}`}>{label || value}</span>
}

export default function YearClock({
  gochara,
  timing,
  hint,
  emptyNow = 'No chapter is open today.',
  emptyNext = 'No further chapters listed.',
  showArea = false,
}) {
  const current = timing?.current || timing?.open || []
  const upcoming = timing?.upcoming || timing?.next || []
  return (
    <div className="yc-clock">
      <h3 className="cr-layer-title">When it can show</h3>
      {hint && <p className="td-card__hint">{hint}</p>}
      {gochara?.line_en && (
        <article className="td-card">
          <h4 className="td-card__title">This month’s sky</h4>
          <p className="rp-meaning__en">
            <Tone value={gochara.read} label={gochara.read_en} /> {gochara.line_en}
          </p>
        </article>
      )}
      <div className="cr-grid">
        <article className="td-card">
          <h4 className="td-card__title">Open now</h4>
          {current.length === 0 && <p className="td-card__hint">{emptyNow}</p>}
          <ul className="ch-windows">
            {current.slice(0, 8).map((row) => (
              <li key={`${row.tab || ''}-${row.label}-${row.start}`}>
                {showArea && row.area && <span className="ch-kid__meta">{row.area}</span>}
                <strong>{row.label}</strong>
                <span className="ch-kid__meta">{row.start} → {row.end}</span>
                <p className="td-card__hint">{row.say_en || row.read_en}</p>
              </li>
            ))}
          </ul>
        </article>
        <article className="td-card">
          <h4 className="td-card__title">Next</h4>
          {upcoming.length === 0 && <p className="td-card__hint">{emptyNext}</p>}
          <ul className="ch-windows">
            {upcoming.slice(0, 6).map((row) => (
              <li key={`${row.tab || ''}-${row.label}-${row.start}`}>
                {showArea && row.area && <span className="ch-kid__meta">{row.area}</span>}
                <strong>{row.label}</strong>
                <span className="ch-kid__meta">{row.start} → {row.end}</span>
                <p className="td-card__hint">{row.say_en || row.read_en}</p>
              </li>
            ))}
          </ul>
        </article>
      </div>
    </div>
  )
}
