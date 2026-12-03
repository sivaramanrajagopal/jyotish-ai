import { describe, expect, it } from 'vitest'
import {
  NAKSHATRA_TA, PAKSHA_TA, SIGN_TA, TITHI_TA, YOGA_TA, taDate, taLine, taOf, taTithi,
} from './jyotishTa'

const RASIS = [
  'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
  'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces',
]

const STARS = [
  'Ashwini', 'Bharani', 'Krittika', 'Rohini', 'Mrigashira', 'Ardra',
  'Punarvasu', 'Pushya', 'Ashlesha', 'Magha', 'Purva Phalguni', 'Uttara Phalguni',
  'Hasta', 'Chitra', 'Swati', 'Vishakha', 'Anuradha', 'Jyeshtha',
  'Mula', 'Purva Ashadha', 'Uttara Ashadha', 'Shravana', 'Dhanishta', 'Shatabhisha',
  'Purva Bhadrapada', 'Uttara Bhadrapada', 'Revati',
]

const YOGAS = [
  'Vishkambha', 'Priti', 'Ayushman', 'Saubhagya', 'Shobhana',
  'Atiganda', 'Sukarma', 'Dhriti', 'Shula', 'Ganda',
  'Vriddhi', 'Dhruva', 'Vyaghata', 'Harshana', 'Vajra',
  'Siddhi', 'Vyatipata', 'Variyana', 'Parigha', 'Shiva',
  'Siddha', 'Sadhya', 'Shubha', 'Shukla', 'Brahma',
  'Indra', 'Vaidhriti',
]

const TITHIS = [
  'Pratipada', 'Dwitiya', 'Tritiya', 'Chaturthi', 'Panchami',
  'Shashthi', 'Saptami', 'Ashtami', 'Navami', 'Dashami',
  'Ekadashi', 'Dwadashi', 'Trayodashi', 'Chaturdashi', 'Purnima', 'Amavasya',
]

describe('jyotishTa', () => {
  it('names every rasi, star, yoga, and tithi used by the chart', () => {
    expect(RASIS).toHaveLength(12)
    expect(STARS).toHaveLength(27)
    expect(YOGAS).toHaveLength(27)
    for (const sign of RASIS) expect(SIGN_TA[sign]).toMatch(/^[^\sA-Za-z]+$/)
    for (const star of STARS) expect(NAKSHATRA_TA[star]).toBeTruthy()
    for (const yoga of YOGAS) expect(YOGA_TA[yoga]).toBeTruthy()
    for (const tithi of TITHIS) expect(TITHI_TA[tithi]).toBeTruthy()
  })

  it('keeps Shukla paksha distinct from Shukla yoga', () => {
    expect(taTithi('Shukla', 'Pratipada')).toBe('சுக்ல பிரதமை')
    expect(PAKSHA_TA.Shukla).toBe('சுக்ல')
    expect(YOGA_TA.Shukla).toBe('சுக்லம்')
  })

  it('pairs weekday, dasha, gandanta, and place words', () => {
    expect(taOf('Monday')).toBe('திங்கட்கிழமை')
    expect(taOf('Saturday')).toBe('சனிக்கிழமை')
    expect(taOf('Saturn')).toBe('சனி')
    expect(taOf('Venus')).toBe('சுக்கிரன்')
    expect(taLine('Moon / Ketu')).toBe('சந்திரன் / கேது')
    expect(taLine('Mercury (Jyeshtha)')).toBe('புதன் (கேட்டை)')
    expect(taLine('Leo · house 7')).toBe('சிம்மம் · வீடு 7')
    expect(taLine('Pisces/Aries')).toBe('மீனம்/மேஷம்')
    expect(taLine('Chennai, India')).toBe('சென்னை, இந்தியா')
    expect(taDate('1978-09-18')).toBe('18 செப்டம்பர் 1978')
  })
})
