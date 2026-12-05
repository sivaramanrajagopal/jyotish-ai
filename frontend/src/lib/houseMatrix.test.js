import { describe, expect, it } from 'vitest'
import { buildHouseMatrix, buildPlanetMatrix } from './houseMatrix'

const CHENNAI = {
  ascendant: { sign: 'Aquarius', sign_index: 10 },
  planet_positions: {
    Sun: { sign_index: 5, house: 8, sign: 'Virgo' },
    Moon: { sign_index: 11, house: 2, sign: 'Pisces' },
    Mars: { sign_index: 6, house: 9, sign: 'Libra' },
    Mercury: { sign_index: 4, house: 7, sign: 'Leo' },
    Jupiter: { sign_index: 3, house: 6, sign: 'Cancer', degree_in_sign: 8.85 },
    Venus: { sign_index: 6, house: 9, sign: 'Libra' },
    Saturn: { sign_index: 4, house: 7, sign: 'Leo' },
    Rahu: { sign_index: 5, house: 8, sign: 'Virgo' },
    Ketu: { sign_index: 11, house: 2, sign: 'Pisces' },
  },
}

describe('buildHouseMatrix', () => {
  it('keeps kendra and trikona as lagna counts only', () => {
    const rows = buildHouseMatrix(CHENNAI)
    expect(rows).toHaveLength(12)
    expect(rows.every((row) => row.score == null)).toBe(true)

    expect(rows[0].kind.labels).toEqual(['kendra', 'trikona'])
    expect(rows[3].kind.labels).toEqual(['kendra'])
    expect(rows[4].kind.labels).toEqual(['trikona'])
    expect(rows[5].kind.labels).toEqual(['dusthana', 'upachaya'])
    expect(rows[5].kind.labels).not.toContain('trikona')
    expect(rows[5].kind.labels).not.toContain('kendra')
    expect(rows[6].kind.labels).toEqual(['kendra'])
    expect(rows[8].kind.labels).toEqual(['trikona'])

    const blob = JSON.stringify(rows)
    expect(blob).not.toMatch(/from own/)
    expect(blob).not.toMatch(/lord in trikona/)
    expect(blob).not.toMatch(/lord in kendra/)
  })

  it('reads Jupiter in the 6th as dusthana from lagna, not as a trikona', () => {
    const sixth = buildHouseMatrix(CHENNAI)[5]
    expect(sixth.sign).toBe('Cancer')
    expect(sixth.lord).toBe('Moon')
    expect(sixth.lordHouse).toBe(2)
    expect(sixth.occupants.map((row) => row.planet)).toEqual(['Jupiter'])
    expect(sixth.occupants[0].rules).toEqual([2, 11])
    expect(sixth.occupants[0].dignity.en).toBe('exalted')
    expect(sixth.whoEn).toMatch(/Jupiter/)
    expect(sixth.whoEn).toMatch(/2 & 11/)
    expect(sixth.lordEn).toBe('Moon went to house 2')
    expect(sixth.notes.some((note) => /2 and 6/.test(note.en))).toBe(true)
    expect(sixth.meaningEn).toMatch(/not a trikona/i)
    expect(sixth.carryEn).toMatch(/Jupiter carries 2 & 11/)
    expect(sixth.dropEn).toMatch(/Jupiter drops into 6/)
    expect(sixth.dropEn).toMatch(/Lord of 6 \(Moon\) sits in 2/)
    expect(sixth.permitEn).toMatch(/Jupiter exalted/)
    expect(sixth.permitEn).toMatch(/Moon is the dispositor/)
    expect(sixth.permitEn).toMatch(/2 and 6 swap/)
    expect(sixth.remarkEn).toMatch(/Jupiter carries 2 & 11/)
    expect(sixth.remarkEn).not.toMatch(/from own/)
    expect(sixth.remarkTa).toMatch(/குரு/)
  })

  it('marks an empty first house and sends Saturn to the 7th kendra', () => {
    const first = buildHouseMatrix(CHENNAI)[0]
    expect(first.occupants).toEqual([])
    expect(first.whoEn).toBe('Nobody sits here')
    expect(first.lord).toBe('Saturn')
    expect(first.lordHouse).toBe(7)
    expect(first.kind.en).toBe('Kendra and trikona')
    expect(first.signTa).toBe('கும்பம்')
    expect(first.lordTaName).toBe('சனி')
    expect(first.carryEn).toMatch(/Empty\. Saturn still carries 1/)
    expect(first.dropEn).toMatch(/House 1 drops through Saturn in 7/)
    expect(first.permitEn).toMatch(/Saturn is the dispositor/)
    expect(first.remarkEn).toMatch(/Saturn still carries 1/)
    expect(rowsKind(first)).not.toMatch(/from own/)
  })
})

function rowsKind(row) {
  return `${row.kind.en} ${row.lordEn}`
}

describe('buildPlanetMatrix', () => {
  it('sets the seated house as the goal, fed by owned houses', () => {
    const byName = Object.fromEntries(buildPlanetMatrix(CHENNAI).map((row) => [row.planet, row]))
    expect(byName.Jupiter.house).toBe(6)
    expect(byName.Jupiter.rules).toEqual([2, 11])
    expect(byName.Jupiter.goalEn).toBe('2 & 11 → 6 Service')
    expect(byName.Jupiter.dispositor).toBe('Moon')
    expect(byName.Jupiter.dispHouse).toBe(2)
    expect(byName.Jupiter.gaze.map((row) => row.house)).toEqual([10, 12, 2])
    expect(byName.Moon.dispositor).toBe('Jupiter')
    expect(byName.Venus.landlordHome).toBe(true)
    expect(byName.Ketu.rules).toEqual([])
    expect(byName.Ketu.goalEn).toBe('→ 2 Speech & means')
    expect(byName.Ketu.dispositor).toBe('Jupiter')
    expect(byName.Saturn.gazeStepsEn).toBe('3rd→9 · 7th→1 · 10th→4')
    expect(JSON.stringify(byName)).not.toMatch(/from own/)
  })
})
