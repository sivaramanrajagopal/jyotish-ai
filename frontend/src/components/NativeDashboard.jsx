/**
 * Native sheet — who, identity, panchanga, yogi, lords, dasha, triggers.
 * Each label and jyotish word is shown in English and Tamil.
 */
import { useEffect, useMemo, useState } from 'react'
import { useApiResult, objectKey } from '../hooks/useApiResult'
import api from '../api/client'
import { chartPayload } from '../lib/chartPayload'
import {
  buildNativeDashboard,
  formatHotspotValue,
  formatTodayLine,
  formatTriggerItem,
  natalGandanta,
  transitGandanta,
} from '../lib/nativeDashboard'
import { buildJanmaPanchanga } from '../lib/janmaPanchanga'
import { resolvePanchangamLocation } from '../lib/resolveLocation'
import { KIND_TA, LABEL_TA, NOTE_TA, YOGA_TA, taDate, taLine, taOf, taTithi } from '../lib/jyotishTa'

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

function formatBirthDate(iso) {
  if (!iso) return ''
  const [year, month, day] = String(iso).split('-').map(Number)
  if (!year || !month || !day) return String(iso)
  return `${day} ${MONTHS[month - 1]} ${year}`
}

function both(en, ta) {
  const english = en || ''
  const tamil = ta || ''
  if (!english) return tamil
  if (!tamil || tamil === english) return english
  return `${english} · ${tamil}`
}

function withStar(planet, star) {
  if (!planet) return ''
  const en = star ? `${planet} (${star})` : planet
  const ta = star ? `${taOf(planet)} (${taOf(star)})` : taOf(planet)
  return both(en, ta)
}

function pointLine(points) {
  if (!points?.length) return both('None', 'இல்லை')
  const en = points.map((point) => `${point.planet} · house ${point.house}`).join(', ')
  return both(en, taLine(en))
}

function pointJunctions(points) {
  if (!points?.length) return ''
  const en = [...new Set(points.map((point) => point.junction))].join(', ')
  return both(en, taLine(en))
}

function deg(value) {
  return typeof value === 'number' && Number.isFinite(value) ? `${value.toFixed(2)}°` : ''
}

function nakLine(row) {
  if (!row) return ''
  const en = [
    row.nakshatra,
    row.pada != null ? `pada ${row.pada}` : '',
    row.nakshatra_lord ? `lord ${row.nakshatra_lord}` : '',
  ].filter(Boolean).join(' · ')
  return both(en, taLine(en))
}

function Row({ label, value, sub, warn = false }) {
  if (!value) return null
  const labelTa = LABEL_TA[label]
  const showSub = sub && sub !== value
  return (
    <tr className={warn ? 'nd-sheet__warn' : undefined}>
      <th scope="row">
        {label}
        {labelTa ? <span className="nd-sheet__sub">{labelTa}</span> : null}
      </th>
      <td>
        {value}
        {showSub ? <span className="nd-sheet__sub">{sub}</span> : null}
      </td>
    </tr>
  )
}

function Block({ title, children }) {
  return (
    <div className="nd-sheet__block">
      <h3 className="nd-sheet__h">
        <span className="nd-sheet__h-en">{title}</span>
        {LABEL_TA[title] ? <span className="nd-sheet__h-ta">{LABEL_TA[title]}</span> : null}
      </h3>
      <table className="nd-sheet__table">
        <tbody>{children}</tbody>
      </table>
    </div>
  )
}

export default function NativeDashboard({ chart, keyedName, keyedPlace, userId }) {
  const facts = useMemo(() => buildNativeDashboard({
    ...chart,
    birth_data: {
      ...(chart?.birth_data || {}),
      name: chart?.birth_data?.name || keyedName || '',
      place_of_birth: chart?.birth_data?.place_of_birth || chart?.place_of_birth || keyedPlace || '',
    },
  }), [chart, keyedName, keyedPlace])
  const janma = useMemo(() => buildJanmaPanchanga(chart), [chart])

  const savedNaazhigai = chart?.birth_data?.naazhigai
  const savedVinazhigai = chart?.birth_data?.vinazhigai
  const tamilReq = useApiResult(
    savedNaazhigai == null && chart?.birth_data?.dob ? `${objectKey(chart)}|${userId}` : null,
    () => api.post('/tamil-time', chartPayload(chart, userId)).then((res) => res.data),
  )
  const tamilTime = savedNaazhigai != null
    ? { naazhigai: savedNaazhigai, vinazhigai: savedVinazhigai }
    : (tamilReq.loading || tamilReq.error ? null : tamilReq.data)
  const [triggers, setTriggers] = useState(null)
  const [transitGandantaPoints, setTransitGandantaPoints] = useState([])
  const [karanaOpen, setKaranaOpen] = useState(false)
  const natalGandantaPoints = useMemo(() => natalGandanta(chart), [chart])

  useEffect(() => {
    if (!chart?.birth_data?.dob) return undefined
    let cancelled = false
    api.post('/ashtakavarga/triggers', chartPayload(chart, userId))
      .then((res) => { if (!cancelled) setTriggers(res.data) })
      .catch(() => { if (!cancelled) setTriggers(null) })
    return () => { cancelled = true }
  }, [chart, userId])

  useEffect(() => {
    if (chart?.ascendant?.sign_index == null && !chart?.ascendant?.sign) return undefined
    let cancelled = false
    const location = resolvePanchangamLocation(keyedPlace, chart)
    const tz = chart?.birth_data?.timezone || 'Asia/Kolkata'
    const date = new Date().toLocaleDateString('en-CA', { timeZone: tz })
    api.get('/transit-chart', { params: { date, location } })
      .then((res) => { if (!cancelled) setTransitGandantaPoints(transitGandanta(res.data, chart)) })
      .catch(() => { if (!cancelled) setTransitGandantaPoints([]) })
    return () => { cancelled = true }
  }, [chart, keyedPlace])

  const date = formatBirthDate(facts.date)
  const traditional = tamilTime?.naazhigai != null
    ? `${tamilTime.naazhigai} naazhigai · ${tamilTime.vinazhigai} vinazhigai`
    : ''
  const traditionalTa = tamilTime?.naazhigai != null
    ? `${tamilTime.naazhigai} நாழிகை · ${tamilTime.vinazhigai} வினாழிகை`
    : ''
  const badhakaValue = facts.badhaka
    ? both(
      `${facts.badhaka.planet}${facts.badhaka.star ? ' *' : ''}`,
      `${taOf(facts.badhaka.planet)}${facts.badhaka.star ? ' *' : ''}`,
    )
    : ''
  const todayLine = formatTodayLine(triggers)
  const asc = chart?.ascendant || {}
  const sun = chart?.planet_positions?.Sun || {}
  const moon = chart?.planet_positions?.Moon || {}
  const k = janma?.karana || {}
  const karanaTitle = [k.name, k.alias].filter(Boolean).join(' · ') || facts.karana
  const janmaNak = janma?.nakshatra?.name
    ? both(
      [janma.nakshatra.name, janma.nakshatra.pada != null ? `pada ${janma.nakshatra.pada}` : '', janma.nakshatra.lord ? `lord ${janma.nakshatra.lord}` : ''].filter(Boolean).join(' · '),
      taLine([janma.nakshatra.name, janma.nakshatra.pada != null ? `pada ${janma.nakshatra.pada}` : '', janma.nakshatra.lord ? `lord ${janma.nakshatra.lord}` : ''].filter(Boolean).join(' · ')),
    )
    : ''
  const tithiEn = facts.tithi
  const tithiTa = janma?.tithi ? taTithi(janma.tithi.paksha, janma.tithi.name) : taLine(tithiEn)
  const noteTa = janma?.time_is_noon ? NOTE_TA.noon : NOTE_TA.birth

  if (!facts.name && !date && !facts.lagnaLord) return null

  return (
    <section className="nd-sheet" aria-label="Native dashboard">
      {facts.name && <h2 className="nd-sheet__name">{facts.name}</h2>}

      <Block title="Who">
        <Row label="Date of birth" value={date} sub={taDate(facts.date)} />
        <Row label="Time" value={facts.time} sub={taLine(facts.time)} />
        <Row label="Place" value={facts.place} sub={taLine(facts.place)} />
        <Row label="Weekday" value={both(facts.weekday, taOf(facts.weekday))} />
        <Row label="Tamil time" value={traditional} sub={traditionalTa} />
      </Block>

      <Block title="Chart identity">
        <Row
          label="Lagna"
          value={both(asc.sign, taOf(asc.sign))}
          sub={[deg(asc.degree_in_sign), nakLine(asc)].filter(Boolean).join(' · ')}
        />
        <Row
          label="Chandra rasi"
          value={both(moon.sign, taOf(moon.sign))}
          sub={nakLine(moon) || janmaNak}
        />
        <Row label="Surya rasi" value={both(sun.sign, taOf(sun.sign))} sub={nakLine(sun)} />
      </Block>

      <Block title="Birth panchanga">
        <Row
          label="Vaaram"
          value={both(janma?.vaara?.name, taOf(janma?.vaara?.name))}
          sub={janma?.vaara?.lord ? both(`Lord ${janma.vaara.lord}`, `அதிபதி ${taOf(janma.vaara.lord)}`) : ''}
        />
        <Row label="Tithi" value={both(tithiEn, tithiTa)} />
        <Row label="Yogam" value={both(facts.yoga, YOGA_TA[facts.yoga] || taOf(facts.yoga))} />
        <Row
          label="Karanam"
          value={both(karanaTitle, k.name_ta)}
          sub={k.lord ? both(`Lord ${k.lord}`, `அதிபதி ${k.lord_ta || taOf(k.lord)}`) : ''}
        />
      </Block>
      {janma?.note && (
        <p className="nd-sheet__hint">
          {janma.note}
          <span className="nd-sheet__sub">{noteTa}</span>
        </p>
      )}
      {k.practice?.en && (
        <p className="nd-sheet__hint">
          <strong>{k.animal}</strong>
          {k.animal_ta ? ` · ${k.animal_ta}` : ''}. {k.practice.en}
          {k.practice.ta ? <span className="nd-sheet__sub">{k.practice.ta}</span> : null}
        </p>
      )}
      {(janma?.karanas || []).length > 0 && (
        <>
          <button
            type="button"
            className="nd-sheet__fold"
            aria-expanded={karanaOpen}
            onClick={() => setKaranaOpen((open) => !open)}
          >
            {karanaOpen
              ? both('Hide all 11 karanas', NOTE_TA.hideKaranas)
              : both('All 11 karanas', NOTE_TA.karanas)}
          </button>
          {karanaOpen && (
            <div className="nd-sheet__scroll">
              <table className="nd-sheet__karana">
                <thead>
                  <tr>
                    {['Karana', 'Lord', 'Animal', 'Practice'].map((h) => (
                      <th key={h}>
                        {h}
                        <span className="nd-sheet__sub">{LABEL_TA[h]}</span>
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {janma.karanas.map((row) => (
                    <tr key={row.name} className={row.name === k.name ? 'nd-sheet__on' : undefined}>
                      <td>
                        <strong>{row.name}</strong>
                        {row.alias ? ` · ${row.alias}` : ''}
                        <span className="nd-sheet__sub">{row.name_ta} · {KIND_TA[row.kind] || row.kind}</span>
                      </td>
                      <td>
                        {both(row.lord, row.lord_ta)}
                        <span className="nd-sheet__sub">{both(row.deity, row.deity_ta)}</span>
                      </td>
                      <td>
                        {row.animal}
                        <span className="nd-sheet__sub">{row.animal_ta}</span>
                      </td>
                      <td>
                        {row.practice?.en}
                        {row.practice?.ta ? <span className="nd-sheet__sub">{row.practice.ta}</span> : null}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      <Block title="Yogi set">
        <Row label="Yogi" value={withStar(facts.yogi, facts.yogiStar)} />
        <Row label="Avayogi" value={withStar(facts.avayogi, facts.avayogiStar)} />
        <Row label="Duplicate yogi" value={withStar(facts.duplicateYogi, facts.duplicateStar)} />
        <Row label="Thithi soonyam" value={both(facts.soonya, taLine(facts.soonya))} />
      </Block>

      <Block title="Lords">
        <Row
          label="Lagna lord"
          value={both(facts.lagnaLord?.planet, taOf(facts.lagnaLord?.planet))}
          sub={facts.lagnaLord?.detail ? both(facts.lagnaLord.detail, taLine(facts.lagnaLord.detail)) : ''}
        />
        <Row
          label="Badhaka lord"
          value={badhakaValue}
          sub={facts.badhaka ? both(facts.badhaka.detail, taLine(facts.badhaka.detail)) : ''}
        />
        <Row
          label="Indu lagna"
          value={facts.indu ? both(`${facts.indu.sign} · house ${facts.indu.house}`, taLine(`${facts.indu.sign} · house ${facts.indu.house}`)) : ''}
          sub={facts.indu ? both(`Lord ${facts.indu.lord}`, `அதிபதி ${taOf(facts.indu.lord)}`) : ''}
        />
        <Row label="Gandanta" value={pointLine(natalGandantaPoints)} sub={pointJunctions(natalGandantaPoints)} />
        {transitGandantaPoints.length > 0 && (
          <Row
            warn
            label="Transit in gandanta"
            value={pointLine(transitGandantaPoints)}
            sub={pointJunctions(transitGandantaPoints)}
          />
        )}
      </Block>

      {(facts.period || todayLine) && (
        <Block title="Now">
          <Row label="Dasha / bhukti" value={both(facts.period, taLine(facts.period))} />
          <Row label="Today" value={todayLine} sub={taLine(todayLine)} />
        </Block>
      )}

      {triggers?.available && (
        <Block title="Triggers">
          {(triggers.hotspots || []).map((hotspot) => {
            const en = formatHotspotValue(hotspot, triggers.all_triggers)
            return (
              <Row
                key={hotspot.nakshatra}
                label={hotspot.is_triple_trigger ? 'Triple hotspot' : 'Hotspot'}
                value={both(en, taLine(en))}
              />
            )
          })}
          <tr>
            <th scope="row">
              Trigger nakshatras
              <span className="nd-sheet__sub">{LABEL_TA['Trigger nakshatras']}</span>
            </th>
            <td>
              <ul className="nd-sheet__list">
                {(triggers.all_triggers || []).map((item) => {
                  const en = formatTriggerItem(item)
                  return <li key={item.planet}>{both(en, taLine(en))}</li>
                })}
              </ul>
            </td>
          </tr>
        </Block>
      )}

      {facts.badhaka?.star && (
        <p className="nd-sheet__hint">
          * This lord sits in a kendra, a trikona, or its own sign.
          <span className="nd-sheet__sub">{NOTE_TA.star}</span>
        </p>
      )}
    </section>
  )
}
