/**
 * WealthPanel — D1 + D2 Hora capacity, Indu snapshot. My Chart Indu is unchanged.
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
  if (n === 11) return '11th'
  return `${n}th`
}

export default function WealthPanel({ chart, userId, enabled = true }) {
  const req = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|d2` : null,
    () => api.post('/d2/analyze', chartPayload(chart, userId)).then((r) => r.data),
  )
  const { data, loading } = req
  const error = req.error ? errorText(req.error, 'Could not load D2 wealth analysis.') : ''
  const [open, setOpen] = useState(['h2'])

  if (!enabled) {
    return <div className="td-loading" style={{ opacity: 0.6 }}>Open Wealth after calculating your chart…</div>
  }
  if (loading && !data) return <div className="td-loading">Computing D1 + D2 Hora…</div>
  if (error) return <div className="td-error" role="alert">{error}</div>
  if (!data) return null

  const s = data.summary || {}
  const d2Asc = data.hora_ascendant || {}
  const d2Pos = data.hora_positions || {}
  const indu = data.indu
  const topics = data.topics || []
  const toggle = (id) => {
    setOpen((cur) => (cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]))
  }

  return (
    <div className="td-panel cr-panel rp-panel ch-panel">
      <p className="hl-disclaimer" role="note">{data.disclaimer}</p>

      <details className="ch-method" id="how-d2">
        <summary className="ch-method__sum">How this is calculated</summary>
        <div className="ch-method__body">
          <p>Each sign splits at 15°. Odd signs: first half Sun hora (Leo), second half Moon hora (Cancer). Even signs reverse.</p>
          <p>Read D1 2nd and 11th, then D2 lagna. Indu Lagna on My Chart is the fortune clock.</p>
        </div>
      </details>

      <div className="cr-hero">
        <div className="cr-hero__top">
          <span className="cr-hero__label">Wealth (D2)</span>
          <span className="cr-hero__rules">Dasa {s.maha_dasa}–{s.bhukti}</span>
        </div>
        {data.hero?.headline && <p className="cr-hero__headline">{data.hero.headline}</p>}
        <p className="cr-hero__meta">{s.hora} · {s.dasa_period}</p>
        <p className="cr-hero__meta">
          Sun hora: {(s.sun_hora || []).join(', ') || 'none'} · Moon hora: {(s.moon_hora || []).join(', ') || 'none'}
        </p>
      </div>

      {data.meaning?.en && (
        <article className="td-card rp-meaning">
          <h3 className="td-card__title">What this means for you</h3>
          <p className="rp-meaning__en">{data.meaning.en}</p>
        </article>
      )}

      <ClientQuestions sitting={data.sitting} />

      {indu && (
        <article className="td-card">
          <h3 className="td-card__title">Indu snapshot</h3>
          <p className="rp-meaning__en">
            Indu Lagna {indu.sign} (lord {indu.lord}). {indu.verdict}. {indu.line}
          </p>
          {indu.hero && <p className="td-card__hint">{indu.hero}</p>}
          <p className="td-card__hint">Full Indu periods stay on My Chart.</p>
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

      <h3 className="cr-layer-title">Natal promise</h3>
      <p className="td-card__hint">{data.layers?.promise}</p>

      <div className="cr-charts-grid">
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D1 — Rasi (planets here are D1 only)</h4>
          <SouthIndianChart
            title="D1"
            subtitle={`${chart.birth_data?.dob || ''} · 2 / 11`}
            planetPositions={chart.planet_positions}
            lagnaSignIndex={chart.ascendant?.sign_index}
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d1}
          />
        </div>
        <div className="cr-chart-card">
          <h4 className="cr-chart-card__title">D2 — Hora (Cancer / Leo only)</h4>
          <SouthIndianChart
            title="D2"
            subtitle={`Lagna: ${d2Asc.sign || '—'}`}
            planetPositions={d2Pos}
            lagnaSignIndex={d2Asc.sign_index}
            hora
            variant="classic"
            showDetails
            chartKind="natal"
            highlightBhavaHouses={data.highlight_d2}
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
                  D1 {nth(row.d1_house)} · D2 {nth(row.d2_house)}
                </span>
              </button>
              {expanded && (
                <div className="ch-kid__body">
                  <p className="td-card__hint">{row.logic}</p>
                  {row.why && <p className="ch-kid__layer"><strong>In short.</strong> {row.why}</p>}
                  <p className="ch-kid__layer"><strong>D1 only.</strong> {row.d1.line}</p>
                  <p className="ch-kid__layer"><strong>D2 only.</strong> {row.d2.line}</p>
                  <p className="ch-kid__layer"><strong>D1 lord in D2.</strong> {row.cross.line}</p>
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
            <p className="td-card__hint">No money chapter is open today.</p>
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
            <p className="td-card__hint">No further money chapters listed.</p>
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
