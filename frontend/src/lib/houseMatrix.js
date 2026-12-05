/**
 * Twelve-house glance from lagna only. Kendra / trikona are never counted
 * from another house. Facts and meanings — no score.
 */

import { PLANET_TA, SIGN_TA } from './jyotishTa'

const SIGNS = [
  'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
  'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces',
]

const SIGN_LORDS = [
  'Mars', 'Venus', 'Mercury', 'Moon', 'Sun', 'Mercury',
  'Venus', 'Mars', 'Jupiter', 'Saturn', 'Saturn', 'Jupiter',
]

const OWN_SIGNS = {
  Sun: [4],
  Moon: [3],
  Mars: [0, 7],
  Mercury: [2, 5],
  Jupiter: [8, 11],
  Venus: [1, 6],
  Saturn: [9, 10],
}

const EXALT_SIGN = {
  Sun: 0, Moon: 1, Mars: 9, Mercury: 5, Jupiter: 3, Venus: 11, Saturn: 6,
}

const DEB_SIGN = {
  Sun: 6, Moon: 7, Mars: 3, Mercury: 11, Jupiter: 9, Venus: 5, Saturn: 0,
}

const MOOLATRIKONA = {
  Sun: { sign: 4, from: 0, to: 20 },
  Moon: { sign: 1, from: 3, to: 30 },
  Mars: { sign: 0, from: 0, to: 12 },
  Mercury: { sign: 5, from: 15, to: 20 },
  Jupiter: { sign: 8, from: 0, to: 10 },
  Venus: { sign: 6, from: 0, to: 15 },
  Saturn: { sign: 10, from: 0, to: 20 },
}

const BODIES = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']

/** Whole-sign Parashari drishti from the planet’s house (lagna count). */
export const ASPECT_STEPS = {
  Sun: [7],
  Moon: [7],
  Mars: [4, 7, 8],
  Mercury: [7],
  Jupiter: [5, 7, 9],
  Venus: [7],
  Saturn: [3, 7, 10],
  Rahu: [3, 7, 11],
  Ketu: [3, 7, 11],
}

export function aspectOrdinal(step) {
  if (step === 1) return '1st'
  if (step === 2) return '2nd'
  if (step === 3) return '3rd'
  return `${step}th`
}

export function housesAspected(fromHouse, planet) {
  const steps = ASPECT_STEPS[planet] || [7]
  if (!fromHouse) return []
  return steps.map((step) => ({
    step,
    house: ((fromHouse - 1 + step - 1) % 12) + 1,
  }))
}

/** House type from the rising sign only. 1st is both kendra and trikona. */
export const KIND_FROM_LAGNA = {
  1: {
    labels: ['kendra', 'trikona'],
    en: 'Kendra and trikona',
    ta: 'கேந்திரம் மற்றும் திரிகோணம்',
    meaningEn: 'From lagna, house 1 is both a kendra (pillars: 1, 4, 7, 10) and a trikona (fortune houses: 1, 5, 9). One house, two roles.',
    meaningTa: 'லக்னத்திலிருந்து 1-ஆம் வீடு கேந்திரம் (1, 4, 7, 10) மற்றும் திரிகோணம் (1, 5, 9). ஒரே வீடு, இரண்டு பங்கு.',
  },
  2: {
    labels: [],
    en: '2nd',
    ta: '2-ஆம் வீடு',
    meaningEn: 'Speech, family money, food. From lagna this is not a kendra and not a trikona.',
    meaningTa: 'பேச்சு, குடும்பப் பொருள். லக்னத்திலிருந்து இது கேந்திரம் அல்ல, திரிகோணம் அல்ல.',
  },
  3: {
    labels: ['upachaya'],
    en: 'Upachaya',
    ta: 'உபசயம்',
    meaningEn: 'Effort, siblings, short travel. Upachaya houses from lagna are 3, 6, 10, 11 — they can grow with work.',
    meaningTa: 'முயற்சி, உடன்பிறப்பு. உபசயம் லக்னத்திலிருந்து 3, 6, 10, 11.',
  },
  4: {
    labels: ['kendra'],
    en: 'Kendra',
    ta: 'கேந்திரம்',
    meaningEn: 'Home, mother, land. A kendra from lagna. Kendras are only 1, 4, 7, 10.',
    meaningTa: 'வீடு, தாய், நிலம். கேந்திரம் லக்னத்திலிருந்து 1, 4, 7, 10 மட்டும்.',
  },
  5: {
    labels: ['trikona'],
    en: 'Trikona',
    ta: 'திரிகோணம்',
    meaningEn: 'Mind, children, past merit. A trikona from lagna. Trikonas are only 1, 5, 9.',
    meaningTa: 'புத்தி, பிள்ளை. திரிகோணம் லக்னத்திலிருந்து 1, 5, 9 மட்டும்.',
  },
  6: {
    labels: ['dusthana', 'upachaya'],
    en: 'Dusthana and upachaya',
    ta: 'துஷ்டானம் மற்றும் உபசயம்',
    meaningEn: 'Work, debt, rivals. From lagna this is a dusthana (6, 8, 12) and an upachaya (3, 6, 10, 11). It is not a trikona.',
    meaningTa: 'வேலை, கடன், போட்டி. லக்னத்திலிருந்து துஷ்டானம் (6, 8, 12) மற்றும் உபசயம். இது திரிகோணம் அல்ல.',
  },
  7: {
    labels: ['kendra'],
    en: 'Kendra',
    ta: 'கேந்திரம்',
    meaningEn: 'Partners and the other. A kendra from lagna (1, 4, 7, 10).',
    meaningTa: 'கூட்டாளர். கேந்திரம் லக்னத்திலிருந்து 1, 4, 7, 10.',
  },
  8: {
    labels: ['dusthana'],
    en: 'Dusthana',
    ta: 'துஷ்டானம்',
    meaningEn: 'Hidden matters, breaks. A dusthana from lagna (6, 8, 12). Not a kendra or trikona.',
    meaningTa: 'மறைவு. துஷ்டானம் லக்னத்திலிருந்து 6, 8, 12. கேந்திரம் / திரிகோணம் அல்ல.',
  },
  9: {
    labels: ['trikona'],
    en: 'Trikona',
    ta: 'திரிகோணம்',
    meaningEn: 'Dharma, father, long travel. A trikona from lagna. Trikonas are only 1, 5, 9.',
    meaningTa: 'தர்மம், தந்தை. திரிகோணம் லக்னத்திலிருந்து 1, 5, 9 மட்டும்.',
  },
  10: {
    labels: ['kendra', 'upachaya'],
    en: 'Kendra and upachaya',
    ta: 'கேந்திரம் மற்றும் உபசயம்',
    meaningEn: 'Work and status. A kendra (1, 4, 7, 10) and an upachaya (3, 6, 10, 11) from lagna. Not a trikona.',
    meaningTa: 'தொழில். கேந்திரம் மற்றும் உபசயம். திரிகோணம் அல்ல.',
  },
  11: {
    labels: ['upachaya'],
    en: 'Upachaya',
    ta: 'உபசயம்',
    meaningEn: 'Gains and friends. An upachaya from lagna (3, 6, 10, 11). Not a kendra or trikona.',
    meaningTa: 'லாபம், நண்பர். உபசயம். கேந்திரம் / திரிகோணம் அல்ல.',
  },
  12: {
    labels: ['dusthana'],
    en: 'Dusthana',
    ta: 'துஷ்டானம்',
    meaningEn: 'Away, expense, sleep. A dusthana from lagna (6, 8, 12). Not a kendra or trikona.',
    meaningTa: 'வெளி, செலவு. துஷ்டானம் 6, 8, 12. கேந்திரம் / திரிகோணம் அல்ல.',
  },
}

export const HOUSE_THEMES = [
  { en: 'Self', ta: 'சுயம்' },
  { en: 'Speech & means', ta: 'வாக்கு / பொருள்' },
  { en: 'Effort', ta: 'முயற்சி' },
  { en: 'Home', ta: 'வீடு' },
  { en: 'Mind & children', ta: 'புத்தி / பிள்ளை' },
  { en: 'Service', ta: 'சேவை' },
  { en: 'Partners', ta: 'கூட்டாளர்' },
  { en: 'Hidden', ta: 'மறைவு' },
  { en: 'Dharma', ta: 'தர்மம்' },
  { en: 'Work', ta: 'தொழில்' },
  { en: 'Gains', ta: 'லாபம்' },
  { en: 'Away', ta: 'வெளி' },
]

function signIndexOf(row) {
  if (!row) return null
  if (row.sign_index != null && row.sign_index !== '') return Number(row.sign_index) % 12
  const named = SIGNS.indexOf(row.sign)
  return named >= 0 ? named : null
}

function houseOf(row, ascIndex) {
  if (row?.house != null && row.house !== '') return Number(row.house)
  const signIndex = signIndexOf(row)
  if (signIndex == null || ascIndex == null) return null
  return ((signIndex - ascIndex + 12) % 12) + 1
}

function housesRuled(planet, ascIndex) {
  if (!planet || planet === 'Rahu' || planet === 'Ketu' || ascIndex == null) return []
  const houses = []
  for (let sign = 0; sign < 12; sign += 1) {
    if (SIGN_LORDS[sign] === planet) houses.push(((sign - ascIndex + 12) % 12) + 1)
  }
  return houses.sort((a, b) => a - b)
}

function dignityOf(planet, signIndex, degree) {
  if (!planet || planet === 'Rahu' || planet === 'Ketu' || signIndex == null) return null
  if (EXALT_SIGN[planet] === signIndex) return { en: 'exalted', ta: 'உச்சம்' }
  if (DEB_SIGN[planet] === signIndex) return { en: 'debilitated', ta: 'நீசம்' }
  const band = MOOLATRIKONA[planet]
  const deg = degree == null || degree === '' ? null : Number(degree)
  if (band && band.sign === signIndex && deg != null && deg >= band.from && deg < band.to) {
    return { en: 'moolatrikona', ta: 'மூலத்திரிகோணம்' }
  }
  if ((OWN_SIGNS[planet] || []).includes(signIndex)) return { en: 'own sign', ta: 'சுயராசி' }
  return null
}

function pairKey(a, b) {
  return a < b ? `${a}-${b}` : `${b}-${a}`
}

function occupantEn(row) {
  const owns = row.rules.length ? ` owns ${row.rules.join(' & ')}` : ''
  const dig = row.dignity ? `, ${row.dignity.en}` : ''
  return `${row.planet}${owns}${dig}`
}

function occupantTa(row) {
  const owns = row.rules.length ? ` வீடு ${row.rules.join(' & ')}` : ''
  const dig = row.dignity ? `, ${row.dignity.ta}` : ''
  return `${PLANET_TA[row.planet] || row.planet}${owns}${dig}`
}

function occupantCellEn(row) {
  const owns = row.rules.length ? ` (${row.rules.join(', ')})` : ''
  return `${row.planet}${owns}`
}

function occupantCellTa(row) {
  return PLANET_TA[row.planet] || row.planet
}

function planetTa(name) {
  return PLANET_TA[name] || name
}

/**
 * Carry = houses the occupant rules.
 * Drop = they land in this house; this house’s lord lands in lordHouse.
 * Permission = dignity + dispositor (this house’s lord). Notes (swap) ride with permission.
 * Sthana is from lagna only.
 */
export function formulaParts({ house, occupants, lord, lordHouse, notes }) {
  const carryEn = []
  const carryTa = []
  const dropEn = []
  const dropTa = []
  const permitEn = []
  const permitTa = []

  if (occupants.length) {
    occupants.forEach((row) => {
      const ta = planetTa(row.planet)
      if (row.rules.length) {
        const rules = row.rules.join(' & ')
        carryEn.push(`${row.planet} carries ${rules}.`)
        carryTa.push(`${ta} வீடு ${rules}-ஐ சுமக்கிறது.`)
      } else {
        carryEn.push(`${row.planet} carries no sign lordship.`)
        carryTa.push(`${ta} ராசியதிபதி அல்ல.`)
      }
      dropEn.push(`${row.planet} drops into ${house}.`)
      dropTa.push(`${ta} வீடு ${house}-இல் இறக்கிறது.`)
      if (row.dignity) {
        permitEn.push(`${row.planet} ${row.dignity.en}.`)
        permitTa.push(`${ta} ${row.dignity.ta}.`)
      }
    })
  } else {
    carryEn.push(`Empty. ${lord} still carries ${house}.`)
    carryTa.push(`காலி. ${planetTa(lord)} இன்னும் வீடு ${house}-ஐ சுமக்கிறார்.`)
    dropEn.push(`House ${house} drops through ${lord} in ${lordHouse}.`)
    dropTa.push(`வீடு ${house} ${planetTa(lord)} வீடு ${lordHouse} வழியே.`)
  }

  if (occupants.length) {
    dropEn.push(`Lord of ${house} (${lord}) sits in ${lordHouse}.`)
    dropTa.push(`வீடு ${house} அதிபதி ${planetTa(lord)} வீடு ${lordHouse}-இல்.`)
  }
  permitEn.push(`${lord} is the dispositor.`)
  permitTa.push(`${planetTa(lord)} அனுமதி (ராசியதிபதி).`)
  ;(notes || []).forEach((note) => {
    permitEn.push(`${note.en}.`)
    permitTa.push(`${note.ta}.`)
  })

  const carry = { en: carryEn.join(' '), ta: carryTa.join(' ') }
  const drop = { en: dropEn.join(' '), ta: dropTa.join(' ') }
  const permit = { en: permitEn.join(' '), ta: permitTa.join(' ') }
  return {
    carry,
    drop,
    permit,
    remark: {
      en: [carry.en, drop.en, permit.en].join(' '),
      ta: [carry.ta, drop.ta, permit.ta].join(' '),
    },
  }
}

export function buildHouseMatrix(chart) {
  const asc = chart?.ascendant || {}
  const ascIndex = signIndexOf(asc)
  if (ascIndex == null) return []
  const positions = chart?.planet_positions || {}

  const lordByHouse = []
  const lordHouseByHouse = []
  for (let house = 1; house <= 12; house += 1) {
    const signIndex = (ascIndex + house - 1) % 12
    const lord = SIGN_LORDS[signIndex]
    lordByHouse[house] = lord
    lordHouseByHouse[house] = houseOf(positions[lord], ascIndex)
  }

  const occupantsByHouse = Array.from({ length: 13 }, () => [])
  for (const planet of BODIES) {
    const row = positions[planet]
    const house = houseOf(row, ascIndex)
    if (!house) continue
    occupantsByHouse[house].push({
      planet,
      rules: housesRuled(planet, ascIndex),
      dignity: dignityOf(planet, signIndexOf(row), row?.degree_in_sign),
      house,
    })
  }

  const exchanges = []
  for (let a = 1; a <= 12; a += 1) {
    for (let b = a + 1; b <= 12; b += 1) {
      const lordA = lordByHouse[a]
      const lordB = lordByHouse[b]
      if (!lordA || !lordB || lordA === lordB) continue
      if (lordHouseByHouse[a] === b && lordHouseByHouse[b] === a) {
        exchanges.push(pairKey(a, b))
      }
    }
  }

  return Array.from({ length: 12 }, (_, i) => {
    const house = i + 1
    const signIndex = (ascIndex + i) % 12
    const sign = SIGNS[signIndex]
    const lord = lordByHouse[house]
    const lordHouse = lordHouseByHouse[house]
    const occupants = occupantsByHouse[house]
    const kind = KIND_FROM_LAGNA[house]
    const swap = exchanges.filter((key) => key.split('-').map(Number).includes(house))
    const together = occupants.some((row) => row.rules.includes(2) && row.rules.includes(11))
      || (
        occupants.some((row) => row.rules.includes(2))
        && occupants.some((row) => row.rules.includes(11))
        && !occupants.some((row) => row.rules.includes(2) && row.rules.includes(11))
      )
    const notes = [
      ...swap.map((key) => ({
        en: `Houses ${key.replace('-', ' and ')} swap lords`,
        ta: `வீடு ${key.replace('-', ' மற்றும் ')} அதிபதி பரிவர்த்தனை`,
      })),
      ...(together ? [{ en: '2nd and 11th lords sit here', ta: '2 மற்றும் 11 அதிபதி இங்கு' }] : []),
    ]

    const whoEn = occupants.length ? occupants.map(occupantEn).join('; ') : 'Nobody sits here'
    const whoTa = occupants.length ? occupants.map(occupantTa).join('; ') : 'யாரும் இல்லை'
    const whoCellEn = occupants.length ? occupants.map(occupantCellEn).join(', ') : '—'
    const whoCellTa = occupants.length ? occupants.map(occupantCellTa).join(', ') : '—'
    const lordEn = lordHouse ? `${lord} went to house ${lordHouse}` : lord
    const lordTa = lordHouse ? `${PLANET_TA[lord] || lord} வீடு ${lordHouse}-க்கு சென்றார்` : (PLANET_TA[lord] || lord)
    const formula = formulaParts({ house, occupants, lord, lordHouse, notes })

    return {
      house,
      sign,
      theme: HOUSE_THEMES[i],
      kind,
      lord,
      lordHouse,
      occupants,
      notes,
      whoEn,
      whoTa,
      whoCellEn,
      whoCellTa,
      lordTaName: PLANET_TA[lord] || lord,
      signTa: SIGN_TA[sign] || sign,
      lordEn,
      lordTa,
      remarkEn: formula.remark.en,
      remarkTa: formula.remark.ta,
      meaningEn: kind.meaningEn,
      meaningTa: kind.meaningTa,
      carryEn: formula.carry.en,
      carryTa: formula.carry.ta,
      dropEn: formula.drop.en,
      dropTa: formula.drop.ta,
      permitEn: formula.permit.en,
      permitTa: formula.permit.ta,
      incomingEn: whoEn,
      incomingTa: whoTa,
      outgoingEn: lordEn,
      outgoingTa: lordTa,
    }
  })
}

/**
 * Planet-first strip: owned houses (fuel) → seated house (goal),
 * dispositor (manager), Parashari drishti. No score. Sthana from lagna.
 */
export function buildPlanetMatrix(chart) {
  const asc = chart?.ascendant || {}
  const ascIndex = signIndexOf(asc)
  if (ascIndex == null) return []
  const positions = chart?.planet_positions || {}

  const bodyHouse = {}
  const bodySignIndex = {}
  const bodyDignity = {}
  for (const planet of BODIES) {
    const row = positions[planet]
    bodyHouse[planet] = houseOf(row, ascIndex)
    bodySignIndex[planet] = signIndexOf(row)
    bodyDignity[planet] = dignityOf(planet, bodySignIndex[planet], row?.degree_in_sign)
  }

  return BODIES.map((planet) => {
    const house = bodyHouse[planet]
    const signIndex = bodySignIndex[planet]
    const sign = signIndex == null ? null : SIGNS[signIndex]
    const rules = housesRuled(planet, ascIndex)
    const dispositor = signIndex == null ? null : SIGN_LORDS[signIndex]
    const dispHouse = dispositor ? bodyHouse[dispositor] : null
    const dispSign = dispositor != null && bodySignIndex[dispositor] != null
      ? SIGNS[bodySignIndex[dispositor]]
      : null
    const dispDignity = dispositor ? bodyDignity[dispositor] : null
    const dispKind = dispHouse ? KIND_FROM_LAGNA[dispHouse] : null
    const theme = house ? HOUSE_THEMES[house - 1] : null
    const gaze = housesAspected(house, planet)
    const landlordHome = Boolean(dispositor && dispositor === planet)
    const goalEn = !house || !theme
      ? '—'
      : rules.length
        ? `${rules.join(' & ')} → ${house} ${theme.en}`
        : `→ ${house} ${theme.en}`
    const goalTa = !house || !theme
      ? '—'
      : rules.length
        ? `${rules.join(' & ')} → ${house} ${theme.ta}`
        : `→ ${house} ${theme.ta}`
    const dispEn = !dispositor
      ? '—'
      : [
        dispositor,
        dispHouse ? `in ${dispHouse}` : null,
        dispDignity ? dispDignity.en : null,
        landlordHome ? 'landlord home' : null,
        dispKind?.labels?.length ? dispKind.en : null,
      ].filter(Boolean).join(' · ')
    const dispTa = !dispositor
      ? '—'
      : [
        PLANET_TA[dispositor] || dispositor,
        dispHouse ? `வீடு ${dispHouse}` : null,
        dispDignity ? dispDignity.ta : null,
        landlordHome ? 'சுயராசி' : null,
        dispKind?.labels?.length ? dispKind.ta : null,
      ].filter(Boolean).join(' · ')

    return {
      planet,
      planetTa: PLANET_TA[planet] || planet,
      house,
      sign,
      signTa: sign ? (SIGN_TA[sign] || sign) : '—',
      rules,
      ownsEn: rules.length ? rules.join(', ') : '—',
      goalEn,
      goalTa,
      dispositor,
      dispHouse,
      dispSign,
      dispEn,
      dispTa,
      landlordHome,
      gaze,
      gazeEn: gaze.length ? gaze.map((row) => row.house).join(', ') : '—',
      gazeStepsEn: gaze.length
        ? gaze.map((row) => `${aspectOrdinal(row.step)}→${row.house}`).join(' · ')
        : '—',
      dignity: bodyDignity[planet],
    }
  })
}
