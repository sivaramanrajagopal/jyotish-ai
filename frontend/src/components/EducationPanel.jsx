/**
 * EducationPanel — D1 + D24 Siddhamsa, learning. Exam fight stays on Ripu.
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
  if (n === 5) return '5th'
  if (n === 9) return '9th'
  return `${n}th`
}

export default function EducationPanel({ chart, userId, enabled = true }) {
  const req = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|d24` : null,
    () => api.post('/d24/analyze', chartPayload(chart, userId)).then((r) => r.data),
  )
  const { data, loading } = req
  const error = req.error ? errorText(req.error, 'Could not load D24 education analysis.') : ''
  const [open, setOpen] = useState(['h4'])

  if (!enabled) {
    return <div className="td-loading" style={{ opacity: 0.6 }}>Open Education after calculating your chart…</div>
  }
  if (loading && !data) return <div className="td-loading">Computing D1 + D24 Siddhamsa…</div>
  if (error) return <div className="td-error" role="alert">{error}</div>
  if (!data) return null

  const s = data.summary || {}
  const d24Asc = data.siddhamsa_ascendant || {}
  const d24Pos = data.siddhamsa_positions || {}
  const topics = data.topics || []
  const toggle = (id) => {
    setOpen((cur) => (cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]))
  }

  return (
    <div className="td-panel cr-panel rp-panel ch-panel">
      <p className="hl-disclaimer" role="note">{data.disclaimer}</p>

      <details className="ch-method" id="how-d24">
        <summary className="ch-method__sum">How this is calculated</summary>
        <div className="ch-method__body">
          <p>Each sign is 24 parts of 1°15′. Odd signs count from Leo, even from Cancer (BPHS Siddhamsa).</p>
          <p>Read D1 4th (school), 5th (intellect), 9th (higher vidya), then the same houses in D24. Mercury and Jupiter are learning karakas.</p>
          <p>This chart is the subject. Clearing a paper or rival stays on Ripu (D6). Not a pass mark or university name.</p>
        </div>
      </details>

      <div className="cr-hero">
        <div className="cr-hero__top">
          <span className="cr-hero__label">Education (D24)</span>
          <span className="cr-hero__rules">Dasa {s.maha_dasa}–{s.bhukti}</span>
        </div>
        {data.hero?.headline && <p className="cr-hero__headline">{data.hero.headline}</p>}
        <p className="cr-hero__meta">
          D24 Lagna <strong>{s.d24_lagna}</strong> ({s.d24_lagna_lord})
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

      <div className="cr-charts-grid">
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D1 — Rasi (planets here are D1 only)</h4>
          <SouthIndianChart
            title="D1"
            subtitle={`${chart.birth_data?.dob || ''} · 4 / 5 / 9`}
            planetPositions={chart.planet_positions}
            lagnaSignIndex={chart.ascendant?.sign_index}
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d1}
          />
        </div>
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D24 — Siddhamsa (planets here are D24 only)</h4>
          <SouthIndianChart
            title="D24"
            subtitle={`Lagna: ${d24Asc.sign || '—'}`}
            planetPositions={d24Pos}
            lagnaSignIndex={d24Asc.sign_index}
            siddhamsa
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d24}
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
                  D1 {nth(row.d1_house)} · D24 {nth(row.d24_house)}
                </span>
              </button>
              {expanded && (
                <div className="ch-kid__body">
                  <p className="td-card__hint">{row.logic}</p>
                  {row.why && <p className="ch-kid__layer"><strong>In short.</strong> {row.why}</p>}
                  <p className="ch-kid__layer"><strong>D1 only.</strong> {row.d1.line}</p>
                  <p className="ch-kid__layer"><strong>D24 only.</strong> {(row.varga || row.d24).line}</p>
                  <p className="ch-kid__layer"><strong>D1 lord in D24.</strong> {row.cross.line}</p>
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
            <p className="td-card__hint">No study chapter is open today.</p>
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
            <p className="td-card__hint">No further study chapters listed.</p>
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
