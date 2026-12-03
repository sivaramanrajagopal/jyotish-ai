/**
 * Plain-text sitting note from the Reading payload. No extra API.
 * Marriage stays last in consult order.
 */

const MARRIAGE_IDS = new Set(['marriage', 'marriage_venus', 'marriage_mars'])

function fruitLine(row) {
  const lines = row?.house?.lines || []
  return lines[0] || row?.analysis || ''
}

function isMarriage(id) {
  return MARRIAGE_IDS.has(id)
}

export function formatSittingBrief(data) {
  if (!data) return ''
  const who = data.who || {}
  const chapter = data.chapter || {}
  const life = data.life || []
  const open = life.filter((row) => row.open && !isMarriage(row.id)).slice(0, 3)
  const care = life.filter((row) => !row.open && !isMarriage(row.id)).slice(0, 2)
  const marriage = life.filter((row) => isMarriage(row.id)).slice(0, 1)
  const nxt = data.next?.sentence || ''
  const conduct = data.conduct?.sentence || ''
  const gochara = data.pressing?.sentence || ''

  const lines = [
    who.born ? `${who.born}${who.place ? ` · ${who.place}` : ''}` : '',
    who.sentence || '',
    chapter.sentence || '',
    '',
    'Open now',
    ...(open.length ? open.map((row) => `• ${row.label}: ${fruitLine(row)}`) : ['• No season is open besides the chapter above.']),
    '',
    'Extra care',
    ...(care.length ? care.map((row) => `• ${row.label}: ${fruitLine(row)}`) : ['• None listed.']),
  ]
  if (marriage.length) {
    lines.push('', 'Partnership (last)', ...marriage.map((row) => `• ${row.label}: ${fruitLine(row)}`))
  }
  if (gochara) lines.push('', 'Sky', gochara)
  if (nxt) lines.push('', 'Next', nxt)
  if (conduct) lines.push('', 'Conduct', conduct)
  lines.push('', 'Natal fruit first. Dasha is the clock. Gochara times a result; it does not rewrite fruit.')
  return lines.filter((line, i, arr) => !(line === '' && arr[i - 1] === '')).join('\n').trim()
}
