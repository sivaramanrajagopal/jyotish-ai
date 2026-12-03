/** Central app branding — feature-descriptive naming */
export const APP_NAME = 'Parashara Jyotish'
export const APP_SHORT = 'Parashara'

/** Traditional Ganesha photo (banner + home hero) */
export const APP_GANESHA_IMG = '/images/ganesha-traditional.png'

/** Ganesha mantra — English, Sanskrit (Devanagari), Tamil */
export const APP_MANTRA_EN = 'Om Shri Maha Ganapatheye Namah'
export const APP_MANTRA_SANSKRIT = 'ॐ श्री महा गणपतये नमः'
export const APP_MANTRA_TAMIL = 'ஓம் ஸ்ரீ மஹா கணபதியே நமஹ'

/** One line under the title on the home hero */
export const APP_TAGLINE = 'Free Vedic chart, Dasha & Gochara — AI with daily limits'

/** Credibility strip under tagline */
export const APP_TRUST_LINE = 'Sidereal · Lahiri · Vimshottari · Parashari'

/** Value props on Home (above birth form) — shortcuts to main tabs after chart exists */
export const APP_VALUE_CARDS = [
  {
    icon: '⭐',
    title: 'Birth chart',
    desc: 'D1, D9, Dasha & Ashtakavarga',
    tab: 'chart',
    hint: 'Your sidereal natal chart and dasha timeline',
  },
  {
    icon: '🪐',
    title: 'Transit scores',
    desc: 'Gochara ratings by house',
    tab: 'gochar',
    hint: 'How today’s planets affect your chart',
  },
  {
    icon: '🔮',
    title: 'Ask Jyotish AI',
    desc: 'Chat & daily forecast',
    tab: 'chat',
    hint: 'AI answers grounded in your chart',
  },
]

/** Compact feature pills (home hero) — tab + optional section scroll */
export const APP_FEATURE_LINKS = [
  { label: 'D1 / D9', tab: 'chart' },
  { label: 'Dasha', tab: 'chart' },
  { label: 'Ashtakavarga', tab: 'chart', section: 'ashtakavarga' },
  { label: 'Tamil Doshas', tab: 'chart', section: 'tamil-doshas' },
  { label: 'Indu Lagna', tab: 'chart', section: 'indu-lagna' },
  { label: 'Career', tab: 'career' },
  { label: 'Ripu (D6)', tab: 'd6' },
  { label: 'Health', tab: 'health' },
  { label: 'Children (D7)', tab: 'd7' },
  { label: 'D7 method', tab: 'd7', section: 'how-d7' },
  { label: 'Union (D9)', tab: 'd9' },
  { label: 'Wealth (D2)', tab: 'd2' },
  { label: 'Parents (D12)', tab: 'd12' },
  { label: 'D12 method', tab: 'd12', section: 'how-d12' },
  { label: 'Property (D4)', tab: 'd4' },
  { label: 'D4 method', tab: 'd4', section: 'how-d4' },
  { label: 'Vehicles (D16)', tab: 'd16' },
  { label: 'Education (D24)', tab: 'd24' },
  { label: 'Away (12th)', tab: 'foreign' },
  { label: 'Dosha Radar', tab: 'dosha-radar' },
  { label: 'Avastha', tab: 'avastha' },
  { label: 'House Links', tab: 'house-links' },
  { label: 'Gochara', tab: 'gochar' },
  { label: 'Life Cycle', tab: 'life-cycle' },
  { label: 'Panchangam', tab: 'panchangam' },
  { label: 'AI Chat', tab: 'chat' },
]

/** Longer copy for SEO / meta only */
export const APP_DESCRIPTION =
  'Free Vedic natal chart (D1/D9), Vimshottari Dasha, Ashtakavarga, Gochara forecast with date picker, daily Panchangam with Horai, Dosha Radar (Pushkara), Tara Balam, and AI guidance.'
