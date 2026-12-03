/**
 * ChildrenPanel — D1 + D7 Saptamsa, child-by-child promise, dasha then gochara.
 */
import { useState } from 'react'
import { useApiResult, objectKey, errorText } from '../hooks/useApiResult'
import api from '../api/client'
import { chartPayload } from '../lib/chartPayload'
import SouthIndianChart from './SouthIndianChart'
import ClientQuestions from './ClientQuestions'
import ChildrenMethodGuide from './ChildrenMethodGuide'

function nth(n) {
  if (n === 1) return '1st'
  if (n === 2) return '2nd'
  if (n === 3) return '3rd'
  return `${n}th`
}

const TONE = {
  holds: 'ch-tone--holds',
  available: 'ch-tone--available',
  ordinary: 'ch-tone--ordinary',
  careful: 'ch-tone--careful',
  thinner: 'ch-tone--thinner',
  watch: 'ch-tone--ordinary',
}

function Tone({ value, label }) {
  const cls = TONE[value] || TONE.ordinary
  return <span className={`ch-tone ${cls}`}>{label || value}</span>
}

export default function ChildrenPanel({ chart, userId, gender = 'male', enabled = true }) {
  const req = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|d7|${gender}` : null,
    () => api.post('/d7/analyze', chartPayload(chart, userId, { gender })).then((r) => r.data),
  )
  const { data, loading } = req
  const error = req.error ? errorText(req.error, 'Could not load D7 children analysis.') : ''
  const [open, setOpen] = useState([1])

  if (!enabled) {
    return <div className="td-loading" style={{ opacity: 0.6 }}>Open Children after calculating your chart…</div>
  }
  if (loading && !data) return <div className="td-loading">Computing D1 + D7 Saptamsa…</div>
  if (error) return <div className="td-error" role="alert">{error}</div>
  if (!data) return null

  const s = data.summary || {}
  const window = s.window || {}
  const d7Asc = data.saptamsa_ascendant || {}
  const d7Pos = data.saptamsa_positions || {}
  const firstThree = (data.children || []).slice(0, 3)
  const toggle = (n) => {
    setOpen((cur) => (cur.includes(n) ? cur.filter((x) => x !== n) : [...cur, n]))
  }

  return (
    <div className="td-panel cr-panel rp-panel ch-panel">
      <p className="hl-disclaimer" role="note">{data.disclaimer}</p>
      <ChildrenMethodGuide data={data} />

      <div className="cr-hero">
        <div className="cr-hero__top">
          <span className="cr-hero__label">Children (D7)</span>
          <span className="cr-hero__rules">Dasa {s.maha_dasa}–{s.bhukti}</span>
        </div>
        {data.hero?.headline && <p className="cr-hero__headline">{data.hero.headline}</p>}
        <p className="cr-hero__meta">
          D7 Lagna <strong>{s.d7_lagna}</strong> ({s.d7_lagna_lord}) · count {s.count}
        </p>
        <p className="cr-hero__meta">{s.dasa_period}</p>
      </div>

      {data.meaning?.en && (
        <article className="td-card rp-meaning">
          <h3 className="td-card__title">What this means for you</h3>
          <p className="rp-meaning__en">{data.meaning.en}</p>
        </article>
      )}

      <ClientQuestions sitting={data.sitting} />

      {firstThree.length > 0 && (
        <ul className="ch-strip" aria-label="First three children at a glance">
          {firstThree.map((child) => (
            <li key={child.n} className="ch-strip__item">
              <span className="ch-strip__label">{child.label}</span>
              <Tone value={child.promise} label={child.read_en} />
              <span className="ch-kid__meta">D1 {nth(child.d1_house)} · D7 {nth(child.d7_house)}</span>
            </li>
          ))}
        </ul>
      )}

      {window.line && (
        <article className="td-card">
          <h3 className="td-card__title">Years this tab uses</h3>
          <p className="rp-meaning__en">{window.line}</p>
        </article>
      )}

      {(data.legend || []).length > 0 && (
        <details className="ch-legend">
          <summary className="ch-legend__sum">House notes for the astrologer</summary>
          <dl>
            {data.legend.map((row) => (
              <div key={row.id} className="ch-legend__row">
                <dt><Tone value={row.id === 'mixed' ? 'careful' : row.id} label={row.title} /></dt>
                <dd>{row.body}</dd>
              </div>
            ))}
          </dl>
        </details>
      )}

      <p className="td-card__hint rp-primer">
        Left chart is D1 only. Right chart is D7 only. D7 7th is the 2nd child, never marriage.
        Odd D7 lagna counts 5-7-9; even counts 9-7-5.
      </p>

      <h3 className="cr-layer-title">Natal promise</h3>
      <p className="td-card__hint">{data.layers?.promise}</p>

      <div className="cr-charts-grid">
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D1 — Rasi (planets here are D1 only)</h4>
          <SouthIndianChart
            title="D1"
            subtitle={`${chart.birth_data?.dob || ''} · 5 / 7 / 9`}
            planetPositions={chart.planet_positions}
            lagnaSignIndex={chart.ascendant?.sign_index}
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d1}
          />
        </div>
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D7 — Saptamsa (planets here are D7 only)</h4>
          <SouthIndianChart
            title="D7"
            subtitle={`Lagna: ${d7Asc.sign || '—'} · ${s.count}`}
            planetPositions={d7Pos}
            lagnaSignIndex={d7Asc.sign_index}
            saptamsa
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d7}
          />
        </div>
      </div>

      {(data.sphutas?.shown || []).length > 0 && (
        <div className="ch-sphutas">
          {data.sphutas.shown.map((row) => (
            <article key={row.id} className="td-card">
              <h4 className="td-card__title">
                {row.id === 'beeja' ? 'Beeja sphuta (male chart)' : 'Kshetra sphuta (female chart)'}
              </h4>
              <p className="td-card__hint">{row.formula}. {row.rule}</p>
              <p className="rp-meaning__en">
                {row.sign}, Navamsa {row.navamsa}. {row.fruit}
              </p>
            </article>
          ))}
        </div>
      )}

      <ul className="ch-kids">
        {(data.children || []).map((child) => {
          const expanded = open.includes(child.n)
          return (
            <li key={child.n}>
              <button
                type="button"
                aria-expanded={expanded}
                onClick={() => toggle(child.n)}
                className="ch-kid__btn"
              >
                <span className="ch-kid__title">
                  {child.label}
                  <Tone value={child.promise} label={child.read_en || child.promise} />
                </span>
                <span className="ch-kid__meta">
                  D1 {nth(child.d1_house)} · D7 {nth(child.d7_house)}
                </span>
              </button>
              {expanded && (
                <div className="ch-kid__body">
                  <p className="td-card__hint">{child.logic}</p>
                  {child.why && <p className="ch-kid__layer"><strong>In short.</strong> {child.why}</p>}
                  <p className="ch-kid__layer"><strong>D1 only.</strong> {child.d1.line}</p>
                  <p className="ch-kid__layer"><strong>D7 only.</strong> {child.d7.line}</p>
                  <p className="ch-kid__layer"><strong>D1 lord in D7.</strong> {child.cross.line}</p>
                  <p className="td-card__hint">{child.note}</p>
                </div>
              )}
            </li>
          )
        })}
      </ul>

      <h3 className="cr-layer-title">When it can show</h3>
      <p className="td-card__hint">{data.layers?.clock}</p>

      {data.gochara?.line_en && (
        <article className="td-card">
          <h4 className="td-card__title">This month’s sky</h4>
          <p className="rp-meaning__en">
            <Tone value={data.gochara.read} label={data.gochara.read_en} /> {data.gochara.line_en}
          </p>
        </article>
      )}

      <div className="cr-grid">
        <article className="td-card">
          <h4 className="td-card__title">Open now</h4>
          {(data.timing?.current || []).length === 0 && (
            <p className="td-card__hint">No child chapter is open today.</p>
          )}
          <ul className="ch-windows">
            {(data.timing?.current || []).map((row) => (
              <li key={`${row.label}-${row.start}`}>
                <strong>{row.label}</strong>
                <span className="ch-kid__meta">{row.start} → {row.end}</span>
                <p className="td-card__hint">{row.say_en || row.read_en}</p>
              </li>
            ))}
          </ul>
        </article>
        <article className="td-card">
          <h4 className="td-card__title">Next</h4>
          {(data.timing?.upcoming || []).length === 0 && (
            <p className="td-card__hint">No further child chapters in the years this tab uses.</p>
          )}
          <ul className="ch-windows">
            {(data.timing?.upcoming || []).slice(0, 6).map((row) => (
              <li key={`${row.label}-${row.start}`}>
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
