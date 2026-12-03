/**
 * ReadingPanel — one sitting, spoken in order after the chart is calculated.
 */
import { useMemo, useState } from 'react'
import { useApiResult, objectKey, errorText } from '../hooks/useApiResult'
import api from '../api/client'
import { chartPayload } from '../lib/chartPayload'
import { getNativeNote, saveNativeNote } from '../lib/nativeNote'
import { classicalForHouse, useClassicalRules } from '../hooks/useClassicalRules'
import ClassicalCard, { ToneBadge } from './ClassicalCard'
import { formatSittingBrief } from '../lib/sittingBrief'
import YearClock from './YearClock'

function Movement({ index, title, children }) {
  return (
    <section className="space-y-2">
      <h3 className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
        {index} · {title}
      </h3>
      {children}
    </section>
  )
}

function Band({ title, hint, children }) {
  return (
    <div
      className="space-y-3 rounded-md px-2.5 py-3 min-w-0 max-w-full"
      style={{ border: '1px solid var(--card-border)', overflowWrap: 'anywhere' }}
    >
      <header>
        <p className="text-sm font-semibold m-0" style={{ color: 'var(--text-primary)' }}>{title}</p>
        {hint && (
          <p className="text-sm m-0 mt-1" style={{ color: 'var(--text-muted)', overflowWrap: 'anywhere' }}>
            {hint}
          </p>
        )}
      </header>
      <div className="space-y-4">{children}</div>
    </div>
  )
}

function Said({ children }) {
  return (
    <p className="text-sm" style={{ color: 'var(--text-primary)', overflowWrap: 'anywhere' }}>
      {children}
    </p>
  )
}

const STHULA_MEANING = {
  Deepta: 'Bright, strongly expressive',
  Sthamitha: 'Stable in its own strength',
  Muditha: 'Comfortable, supported',
  Santha: 'Calm, moderate output',
  Sakta: 'Constrained, often by retrograde',
  Heenasakstha: 'Weakened capacity',
  Deena: 'Distressed, an inimical setting',
  Peethya: 'At the edge of the sign, unstable',
  Peeda: 'Pressured by fast motion',
  Vikala: 'Impaired by combustion',
  Kala: 'Dark, debilitated',
}

const SUKSHMA_MEANING = {
  Sayana: 'Resting, slow to deliver',
  Upaveshana: 'Seated, preparing',
  Netrapani: 'Watching, strategic',
  Prakasha: 'Fully lit, peak output',
  Gamana: 'Moving, unstable',
  Aagamana: 'Arriving, productive',
  Aasthani: 'Settled high, peak output',
  Aagama: 'Coming in, material gains',
  Bhoji: 'Enjoying, high yield',
  Nritya: 'Active, productive',
  Kauthuka: 'Curious, moderate',
  Nidra: 'Asleep, dormant',
}

function Condition({ row }) {
  const gross = STHULA_MEANING[row.condition]
  const subtle = SUKSHMA_MEANING[row.sukshma]
  return (
    <div style={{ overflowWrap: 'anywhere' }}>
      <p>
        {row.condition || '—'}
        {row.net != null ? ` · ${row.net}` : ''}
      </p>
      {gross && <p style={{ color: 'var(--text-muted)' }}>Sthula: {gross}</p>}
      {row.sukshma && (
        <p style={{ color: 'var(--text-muted)' }}>
          Sukshma {row.sukshma}{subtle ? `: ${subtle}` : ''}
        </p>
      )}
    </div>
  )
}

function VoiceTable({ rows }) {
  return (
    <>
      <ul className="md:hidden space-y-2" aria-label="Strength held against strength needed, with condition">
        {rows.map((row) => (
          <li
            key={row.planet}
            className="rounded-md px-2.5 py-2 text-sm"
            style={{
              color: 'var(--text-primary)',
              background: 'var(--surface-muted)',
              border: '1px solid var(--card-border)',
              overflowWrap: 'anywhere',
            }}
          >
            <p className="font-semibold">{row.planet}{row.short ? ' · short' : ''}</p>
            <p style={{ color: 'var(--text-muted)' }}>
              Held {row.held} · needed {row.needed}
            </p>
            <Condition row={row} />
          </li>
        ))}
      </ul>
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full text-sm" style={{ borderCollapse: 'collapse' }}>
          <caption className="sr-only">Strength held against strength needed, with condition</caption>
          <thead>
            <tr style={{ color: 'var(--text-muted)', textAlign: 'left' }}>
              <th className="py-1 pr-2 font-semibold">Planet</th>
              <th className="py-1 pr-2 font-semibold">Held</th>
              <th className="py-1 pr-2 font-semibold">Needed</th>
              <th className="py-1 font-semibold">Condition</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.planet} style={{ borderTop: '1px solid var(--card-border)', color: 'var(--text-primary)' }}>
                <td className="py-1.5 pr-2 align-top font-semibold">{row.planet}{row.short ? ' · short' : ''}</td>
                <td className="py-1.5 pr-2 align-top">{row.held}</td>
                <td className="py-1.5 pr-2 align-top">{row.needed}</td>
                <td className="py-1.5 align-top"><Condition row={row} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}

function ClassicalSupport({ match }) {
  if (!match) return null
  return (
    <p className="text-sm m-0 pt-1" style={{ color: 'var(--text-primary)', overflowWrap: 'anywhere' }}>
      <span className="font-semibold">Classical support: </span>
      {match.source.cite} <ToneBadge tone={match.tone} />
      {match.strength_label ? ` · ${match.strength_label}. ` : ' '}
      {match.summary}
    </p>
  )
}

const NOTES = [
  { id: '', label: 'No note' },
  { id: 'married', label: 'Already married' },
  { id: 'work', label: 'The question is work' },
]

function Timeline({ timeline }) {
  if (!timeline) return null
  const items = [
    ['Dasha past', timeline.past],
    ['This dasha', timeline.today],
    ['Next dasha', timeline.next],
  ]
  return (
    <ol className="grid grid-cols-1 sm:grid-cols-3 gap-2 list-none p-0 m-0">
      {items.map(([label, text]) => (
        <li
          key={label}
          className="rounded-md px-2.5 py-2"
          style={{ background: 'var(--surface-muted)', border: '1px solid var(--card-border)' }}
        >
          <span className="text-xs font-semibold" style={{ color: 'var(--text-muted)' }}>{label}</span>
          <span className="block text-sm" style={{ color: 'var(--text-primary)', overflowWrap: 'anywhere' }}>{text}</span>
        </li>
      ))}
    </ol>
  )
}

export default function ReadingPanel({ chart, userId, gender = 'male', enabled = true }) {
  const [note, setNote] = useState(getNativeNote)
  const classical = useClassicalRules(chart, userId, enabled)
  const req = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|${gender}|${note}` : null,
    () => api.post('/reading', chartPayload(chart, userId, { gender, note }))
      .then((res) => ({ data: res.data, note })),
  )
  const { loading } = req
  const data = req.data?.data || null
  const error = req.error ? errorText(req.error, 'Could not load the reading.') : ''
  const clockReq = useApiResult(
    chart && enabled ? `${objectKey(chart)}|${userId}|year-clock` : null,
    () => api.post('/year-clock/analyze', chartPayload(chart, userId)).then((r) => r.data),
  )

  // Sections open by default come from each result; the user's toggles last until the next one.
  const defaultOpenIds = useMemo(() => {
    const ids = (data?.life || []).filter((row) => row.open).map((row) => row.id)
    const forNote = req.data?.note
    if (forNote === 'work' && !ids.includes('work')) ids.unshift('work')
    const ranked = forNote === 'married' ? ids.filter((id) => !id.startsWith('marriage')) : ids
    return ranked.slice(0, 1)
  }, [data, req.data?.note])
  const [toggled, setToggled] = useState({ key: null, ids: [] })
  const [copied, setCopied] = useState(false)
  const openIds = toggled.key === req.resultKey ? toggled.ids : defaultOpenIds
  const setOpenIds = (update) => setToggled({ key: req.resultKey, ids: update(openIds) })

  const chooseNote = (value) => {
    setNote(saveNativeNote(value))
  }

  if (!enabled) return null

  const toggle = (id) => {
    setOpenIds((current) => (
      current.includes(id) ? current.filter((item) => item !== id) : [...current, id]
    ))
  }

  return (
    <section className="space-y-4 pb-16 md:pb-0 max-w-full min-w-0" style={{ overflowX: 'hidden' }}>
      <header>
        <h2 className="text-lg font-semibold" style={{ color: 'var(--text-primary)' }}>Reading</h2>
        <p className="text-sm mt-1" style={{ color: 'var(--text-muted)', overflowWrap: 'anywhere' }}>
          {data?.who?.born ? `${data.who.born}${data.who.place ? ` · ${data.who.place}` : ''}. ` : ''}
          Natal promise first (what the chart can give). Then the clock: dasha switches it on, gochara is the sky.
        </p>
        {data && (
          <button
            type="button"
            className="rounded-md px-3 text-sm font-semibold min-h-[44px] mt-2"
            style={{
              background: 'var(--surface-muted)',
              color: 'var(--text-primary)',
              border: '1px solid var(--card-border)',
            }}
            onClick={async () => {
              const text = formatSittingBrief(data)
              try {
                await navigator.clipboard.writeText(text)
                setCopied(true)
                setTimeout(() => setCopied(false), 2000)
              } catch {
                setCopied(false)
              }
            }}
          >
            {copied ? 'Copied sitting' : 'Copy sitting'}
          </button>
        )}
      </header>

      {clockReq.data && (
        <YearClock
          gochara={clockReq.data.sky}
          timing={{ current: clockReq.data.open, upcoming: clockReq.data.next }}
          hint={clockReq.data.layers?.clock}
          emptyNow="No sitting chapter is open today."
          emptyNext="No further sitting chapters listed."
          showArea
        />
      )}

      <div className="space-y-2">
        <p className="text-sm font-semibold m-0" style={{ color: 'var(--text-primary)' }}>A note on this chart</p>
        <div className="flex flex-wrap gap-2">
          {NOTES.map((item) => {
            const selected = note === item.id
            return (
              <button
                key={item.label}
                type="button"
                aria-pressed={selected}
                onClick={() => chooseNote(item.id)}
                className="rounded-md px-3 text-sm font-semibold min-h-[44px] max-w-full"
                style={{
                  background: selected ? 'var(--orange)' : 'var(--surface-muted)',
                  color: selected ? 'var(--accent-dark)' : 'var(--text-primary)',
                  border: '1px solid var(--card-border)',
                }}
              >
                {item.label}
              </button>
            )
          })}
        </div>
      </div>

      {loading && !data && (
        <p className="text-sm" style={{ color: 'var(--text-muted)' }}>Reading the chart…</p>
      )}
      {error && (
        <p className="text-sm" style={{ color: 'var(--orange)' }}>{error}</p>
      )}

      {data && (
        <div
          className="rounded-lg px-3 py-3 space-y-4 min-w-0 max-w-full"
          style={{ background: 'var(--card-bg)', border: '1px solid var(--card-border)', overflowX: 'hidden' }}
        >
          <Band
            title="Natal promise"
            hint={data.layers?.promise || 'What the birth chart can give. Fruit does not move with this year.'}
          >
            <Movement index="1" title="Who this is">
              <Said>{data.who.sentence}</Said>
            </Movement>

            <Movement index="2" title="The shape of the chart">
              {(data.shape?.lines || []).length > 0 ? (
                <ul className="space-y-1 list-none p-0 m-0">
                  {data.shape.lines.map((line) => (
                    <li key={line}>
                      <Said>{line}</Said>
                    </li>
                  ))}
                </ul>
              ) : (
                <Said>{data.shape?.sentence}</Said>
              )}
            </Movement>

            <Movement index="3" title="Who can speak">
              <Said>{data.voice.sentence}</Said>
              {data.voice.rows?.length > 0 && <VoiceTable rows={data.voice.rows} />}
            </Movement>

            <Movement index="4" title="Life areas — natal fruit">
              <Said>
                Each house is the promise. Season open or closed is the clock, below. Consult order: health, work, money, family, then home.
              </Said>
              <ul className="space-y-2">
                {(data.life || []).map((row) => {
                  const expanded = openIds.includes(row.id)
                  return (
                    <li key={row.id}>
                      <button
                        type="button"
                        aria-expanded={expanded}
                        onClick={() => toggle(row.id)}
                        className="w-full text-left rounded-md px-2.5 py-2.5 min-h-[44px]"
                        style={{
                          background: 'var(--surface-muted)',
                          border: '1px solid var(--card-border)',
                          color: 'var(--text-primary)',
                        }}
                      >
                        <span className="text-sm font-semibold" style={{ overflowWrap: 'anywhere' }}>
                          {row.label}
                        </span>
                        <span className="block text-sm" style={{ color: 'var(--text-muted)', overflowWrap: 'anywhere' }}>
                          {row.open ? 'Season open' : 'Season closed'}
                          {row.when ? ` · ${row.when}` : ''}
                        </span>
                      </button>
                      {expanded && (
                        <div className="px-2 py-2 space-y-2">
                          {row.house?.lines?.length > 0 && (
                            <div className="space-y-1">
                              <p className="text-sm font-semibold m-0" style={{ color: 'var(--text-primary)' }}>
                                Natal promise
                              </p>
                              {row.house.lines.map((line) => (
                                <Said key={line}>{line}</Said>
                              ))}
                              <ClassicalSupport match={classicalForHouse(classical.data, row.house.house)} />
                            </div>
                          )}
                          <div className="space-y-1">
                            <p className="text-sm font-semibold m-0" style={{ color: 'var(--text-primary)' }}>
                              This season (dasha)
                            </p>
                            <Said>{row.analysis}</Said>
                            <Said>{row.today}</Said>
                            <Said>{row.season_status}</Said>
                          </div>
                        </div>
                      )}
                    </li>
                  )
                })}
              </ul>
            </Movement>
          </Band>

          <Band
            title="Clock — dasha, then gochara"
            hint={data.layers?.clock || 'Dasha switches a house on. Gochara is the sky. The sky times a result; it does not rewrite fruit.'}
          >
            <Timeline timeline={data.timeline} />

            <Movement index="5" title="Dasha — the chapter now">
              <Said>{data.chapter.sentence}</Said>
            </Movement>

            <Movement index="6" title="Gochara — the sky today">
              <Said>{data.pressing.sentence}</Said>
              {data.pressing.houses?.length > 0 && (
                <ul className="space-y-1">
                  {data.pressing.houses.map((house) => (
                    <li key={house.house} className="text-sm min-w-0" style={{ color: 'var(--text-primary)', overflowWrap: 'anywhere' }}>
                      {house.line}
                    </li>
                  ))}
                </ul>
              )}
            </Movement>

            <Movement index="7" title="What snags">
              <Said>{data.snags.sentence}</Said>
              {data.snags.alerts?.length > 0 && (
                <ul className="space-y-1">
                  {data.snags.alerts.map((alert) => (
                    <li key={`${alert.planet}-${alert.note}`} className="text-sm" style={{ color: 'var(--text-primary)', overflowWrap: 'anywhere' }}>
                      <span className="font-semibold">{alert.planet}. </span>{alert.note}
                    </li>
                  ))}
                </ul>
              )}
            </Movement>

            <Movement index="8" title="What comes next">
              <Said>{data.next.sentence}</Said>
            </Movement>

            <Movement index="9" title="Conduct">
              <Said>{data.conduct?.sentence}</Said>
            </Movement>
          </Band>
        </div>
      )}

      {data && <ClassicalCard data={classical.data} error={classical.error} loading={classical.loading} />}
    </section>
  )
}
