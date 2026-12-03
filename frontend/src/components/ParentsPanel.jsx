/**
 * ParentsPanel — D1 + D12 Dwadasamsa, mother / father / lineage.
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
  if (n === 4) return '4th'
  if (n === 9) return '9th'
  return `${n}th`
}

export default function ParentsPanel({ chart, userId, enabled = true }) {
  const req = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|d12` : null,
    () => api.post('/d12/analyze', chartPayload(chart, userId)).then((r) => r.data),
  )
  const { data, loading } = req
  const error = req.error ? errorText(req.error, 'Could not load D12 parents analysis.') : ''
  const [open, setOpen] = useState(['h4'])

  if (!enabled) {
    return <div className="td-loading" style={{ opacity: 0.6 }}>Open Parents after calculating your chart…</div>
  }
  if (loading && !data) return <div className="td-loading">Computing D1 + D12 Dwadasamsa…</div>
  if (error) return <div className="td-error" role="alert">{error}</div>
  if (!data) return null

  const s = data.summary || {}
  const d12Asc = data.dwadasamsa_ascendant || {}
  const d12Pos = data.dwadasamsa_positions || {}
  const topics = data.topics || []
  const sitBy = Object.fromEntries((data.sitting?.answers || []).map((a) => [a.id, a]))
  const toggle = (id) => {
    setOpen((cur) => (cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]))
  }

  return (
    <div className="td-panel cr-panel rp-panel ch-panel">
      <p className="hl-disclaimer" role="note">{data.disclaimer}</p>

      <details className="ch-method" id="how-d12">
        <summary className="ch-method__sum">How this is calculated</summary>
        <div className="ch-method__body">
          <p>Each sign is 12 parts of 2.5°. Count from the same sign. That matches this app’s Shadbala D12.</p>
          <p>Mother: D1 4th then D12 4th (Moon). Father: D1 9th then D12 9th (Sun). D12 lagna is lineage. Dasha of those lords is when a parent chapter can ripen. Jupiter and Saturn this month are the sky.</p>
        </div>
      </details>

      <div className="cr-hero">
        <div className="cr-hero__top">
          <span className="cr-hero__label">Parents (D12)</span>
          <span className="cr-hero__rules">Dasa {s.maha_dasa}–{s.bhukti}</span>
        </div>
        {data.hero?.headline && <p className="cr-hero__headline">{data.hero.headline}</p>}
        <p className="cr-hero__meta">
          D12 Lagna <strong>{s.d12_lagna}</strong> ({s.d12_lagna_lord})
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
        Left chart is D1 only. Right chart is D12 only. Extra care is delay or effort, not a medical or legal no.
      </p>

      <h3 className="cr-layer-title">Natal promise</h3>
      <p className="td-card__hint">{data.layers?.promise}</p>

      <div className="cr-charts-grid">
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D1 — Rasi (planets here are D1 only)</h4>
          <SouthIndianChart
            title="D1"
            subtitle={`${chart.birth_data?.dob || ''} · 4 / 9`}
            planetPositions={chart.planet_positions}
            lagnaSignIndex={chart.ascendant?.sign_index}
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d1}
          />
        </div>
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D12 — Dwadasamsa (planets here are D12 only)</h4>
          <SouthIndianChart
            title="D12"
            subtitle={`Lagna: ${d12Asc.sign || '—'}`}
            planetPositions={d12Pos}
            lagnaSignIndex={d12Asc.sign_index}
            dwadasamsa
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d12}
          />
        </div>
      </div>

      <ul className="ch-kids">
        {topics.map((row) => {
          const expanded = open.includes(row.id)
          const sitLabel = (
            (row.id === 'h4' && sitBy.mother?.answer)
            || (row.id === 'h9' && sitBy.father?.answer)
            || (row.id === 'lineage' && sitBy.lineage?.answer)
            || row.read_en
            || row.promise
          )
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
                  <Tone value={row.promise} label={sitLabel} />
                </span>
                <span className="ch-kid__meta">
                  D1 {nth(row.d1_house)} · D12 {nth(row.d12_house)}
                </span>
              </button>
              {expanded && (
                <div className="ch-kid__body">
                  <p className="td-card__hint">{row.logic}</p>
                  {row.why && <p className="ch-kid__layer"><strong>In short.</strong> {row.why}</p>}
                  <p className="ch-kid__layer"><strong>D1 only.</strong> {row.d1.line}</p>
                  <p className="ch-kid__layer"><strong>D12 only.</strong> {row.d12.line}</p>
                  <p className="ch-kid__layer"><strong>D1 lord in D12.</strong> {row.cross.line}</p>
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
            <p className="td-card__hint">No parent chapter is open today.</p>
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
            <p className="td-card__hint">No further parent chapters listed.</p>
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
