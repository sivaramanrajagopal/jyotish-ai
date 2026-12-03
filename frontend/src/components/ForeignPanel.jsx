/**
 * ForeignPanel — D1 12th + D9 12th, away from home. Union stays on D9 7th.
 */
import { useState } from 'react'
import { useApiResult, objectKey, errorText } from '../hooks/useApiResult'
import api from '../api/client'
import { chartPayload } from '../lib/chartPayload'
import SouthIndianChart from './SouthIndianChart'
import ClientQuestions from './ClientQuestions'
import YearClock from './YearClock'

const TONE = {
  holds: 'ch-tone--holds',
  available: 'ch-tone--available',
  ordinary: 'ch-tone--ordinary',
  careful: 'ch-tone--careful',
  thinner: 'ch-tone--thinner',
  watch: 'ch-tone--ordinary',
  stay: 'ch-tone--available',
  visit: 'ch-tone--ordinary',
  home: 'ch-tone--holds',
  mixed: 'ch-tone--careful',
}

function Tone({ value, label }) {
  const cls = TONE[value] || TONE.ordinary
  return <span className={`ch-tone ${cls}`}>{label || value}</span>
}

function nth(n) {
  if (n === 9) return '9th'
  if (n === 12) return '12th'
  return `${n}th`
}

export default function ForeignPanel({ chart, userId, enabled = true }) {
  const req = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|foreign` : null,
    () => api.post('/foreign/analyze', chartPayload(chart, userId)).then((r) => r.data),
  )
  const { data, loading } = req
  const error = req.error ? errorText(req.error, 'Could not load away analysis.') : ''
  const [open, setOpen] = useState(['h12'])

  if (!enabled) {
    return <div className="td-loading" style={{ opacity: 0.6 }}>Open Away after calculating your chart…</div>
  }
  if (loading && !data) return <div className="td-loading">Computing D1 12th + D9 12th…</div>
  if (error) return <div className="td-error" role="alert">{error}</div>
  if (!data) return null

  const s = data.summary || {}
  const d9Asc = data.navamsa_ascendant || {}
  const d9Pos = data.navamsa_positions || {}
  const topics = data.topics || []
  const toggle = (id) => {
    setOpen((cur) => (cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]))
  }

  return (
    <div className="td-panel cr-panel rp-panel ch-panel">
      <p className="hl-disclaimer" role="note">{data.disclaimer}</p>

      <details className="ch-method" id="how-foreign">
        <summary className="ch-method__sum">How this is calculated</summary>
        <div className="ch-method__body">
          <p>Read D1 12th for being away and expenses, then the same house in D9. The 9th is long travel flavour. Rahu can add a far stamp.</p>
          <p>Not a visa or a country. Home is Property (D4). D9 7th is Union. Father is Parents (D12).</p>
        </div>
      </details>

      <div className="cr-hero">
        <div className="cr-hero__top">
          <span className="cr-hero__label">Away (12th)</span>
          <span className="cr-hero__rules">Dasa {s.maha_dasa}–{s.bhukti}</span>
        </div>
        {data.hero?.headline && <p className="cr-hero__headline">{data.hero.headline}</p>}
        <p className="cr-hero__meta">
          D9 Lagna <strong>{s.d9_lagna}</strong> ({s.d9_lagna_lord})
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

      {(data.legend || []).length > 0 && (
        <details className="ch-legend">
          <summary className="ch-legend__sum">Badge meanings</summary>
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

      <h3 className="cr-layer-title">Natal promise</h3>
      <p className="td-card__hint">{data.layers?.promise}</p>
      <h3 className="cr-layer-title">D1 &amp; D9 charts</h3>
      <div className="cr-charts-grid">
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D1 — Rasi (12th)</h4>
          <SouthIndianChart
            title="D1"
            subtitle={`${chart.birth_data?.dob || ''} · 12th`}
            planetPositions={chart.planet_positions}
            lagnaSignIndex={chart.ascendant?.sign_index}
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d1}
          />
        </div>
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D9 — Navamsa (12th / 9th)</h4>
          <SouthIndianChart
            title="D9"
            subtitle={`Lagna: ${d9Asc.sign || '—'} · lord ${d9Asc.sign_lord || '—'}`}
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
                className="ch-kid__btn"
                aria-expanded={expanded}
                onClick={() => toggle(row.id)}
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

      <YearClock
        gochara={data.gochara}
        timing={data.timing}
        hint={data.layers?.clock}
        emptyNow="No away chapter is open today."
        emptyNext="No further away chapters listed."
      />
    </div>
  )
}
