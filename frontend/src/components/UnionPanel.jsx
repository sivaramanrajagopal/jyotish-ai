/**
 * UnionPanel — D1 + D9 Navamsa, partnership promise, dasha from age 18.
 */
import { useState } from 'react'
import { useApiResult, objectKey, errorText } from '../hooks/useApiResult'
import api from '../api/client'
import { chartPayload } from '../lib/chartPayload'
import SouthIndianChart from './SouthIndianChart'
import ClientQuestions from './ClientQuestions'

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

function nth(n) {
  if (n === 1) return '1st'
  if (n === 2) return '2nd'
  if (n === 3) return '3rd'
  if (n === 7) return '7th'
  return `${n}th`
}

export default function UnionPanel({ chart, userId, gender = 'male', enabled = true }) {
  const req = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|d9|${gender}` : null,
    () => api.post('/d9/analyze', chartPayload(chart, userId, { gender })).then((r) => r.data),
  )
  const { data, loading } = req
  const error = req.error ? errorText(req.error, 'Could not load D9 union analysis.') : ''
  const [open, setOpen] = useState(['partnership'])

  if (!enabled) {
    return <div className="td-loading" style={{ opacity: 0.6 }}>Open Union after calculating your chart…</div>
  }
  if (loading && !data) return <div className="td-loading">Computing D1 + D9 Navamsa…</div>
  if (error) return <div className="td-error" role="alert">{error}</div>
  if (!data) return null

  const s = data.summary || {}
  const window = s.window || {}
  const d9Asc = data.navamsa_ascendant || {}
  const d9Pos = data.navamsa_positions || {}
  const topics = data.topics || []
  const toggle = (id) => {
    setOpen((cur) => (cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]))
  }

  return (
    <div className="td-panel cr-panel rp-panel ch-panel">
      <p className="hl-disclaimer" role="note">{data.disclaimer}</p>

      <details className="ch-method" id="how-d9">
        <summary className="ch-method__sum">How this is calculated</summary>
        <div className="ch-method__body">
          <p>D1 7th is the public union. D9 7th is the spouse in Navamsa. D9 lagna is inner dharma of the union.</p>
          <p>Karaka: Venus on a male chart, Mars on a female chart, both when gender is Other.</p>
          <p>Dasha of those lords from age 18, then Jupiter and Saturn this month. Love vs family path is flavour. Across community is Rahu/12th flavour — not a caste name. D7 7th is the 2nd child.</p>
        </div>
      </details>

      <div className="cr-hero">
        <div className="cr-hero__top">
          <span className="cr-hero__label">Union (D9)</span>
          <span className="cr-hero__rules">Dasa {s.maha_dasa}–{s.bhukti}</span>
        </div>
        {data.hero?.headline && <p className="cr-hero__headline">{data.hero.headline}</p>}
        <p className="cr-hero__meta">
          D9 Lagna <strong>{s.d9_lagna}</strong> ({s.d9_lagna_lord}) · karaka {(s.karakas || []).join(', ')}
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
        Left chart is D1 only. Right chart is D9 only. D7 7th is never used here.
      </p>

      <h3 className="cr-layer-title">Natal promise</h3>
      <p className="td-card__hint">{data.layers?.promise}</p>

      <div className="cr-charts-grid">
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D1 — Rasi (planets here are D1 only)</h4>
          <SouthIndianChart
            title="D1"
            subtitle={`${chart.birth_data?.dob || ''} · 7th`}
            planetPositions={chart.planet_positions}
            lagnaSignIndex={chart.ascendant?.sign_index}
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d1}
          />
        </div>
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D9 — Navamsa (planets here are D9 only)</h4>
          <SouthIndianChart
            title="D9"
            subtitle={`Lagna: ${d9Asc.sign || '—'}`}
            planetPositions={d9Pos}
            lagnaSignIndex={d9Asc.sign_index}
            navamsa
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d9}
          />
        </div>
      </div>

      <ul className="ch-kids">
        {topics.map((row) => {
          const expanded = open.includes(row.id)
          return (
            <li key={row.id}>
              <button
                type="button"
                aria-expanded={expanded}
                onClick={() => toggle(row.id)}
                className="ch-kid__btn"
              >
                <span className="ch-kid__title">
                  {row.label}
                  <Tone value={row.promise} label={row.read_en || row.promise} />
                </span>
                <span className="ch-kid__meta">
                  D1 {nth(row.d1_house)} · D9 {nth(row.d9_house)}
                </span>
              </button>
              {expanded && (
                <div className="ch-kid__body">
                  <p className="td-card__hint">{row.logic}</p>
                  {row.why && <p className="ch-kid__layer"><strong>In short.</strong> {row.why}</p>}
                  <p className="ch-kid__layer"><strong>D1 only.</strong> {row.d1.line}</p>
                  <p className="ch-kid__layer"><strong>D9 only.</strong> {row.d9.line}</p>
                  <p className="ch-kid__layer"><strong>D1 lord in D9.</strong> {row.cross.line}</p>
                  <p className="td-card__hint">{row.note}</p>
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
            <p className="td-card__hint">No union chapter is open today.</p>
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
            <p className="td-card__hint">No further union chapters listed from age 18.</p>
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
