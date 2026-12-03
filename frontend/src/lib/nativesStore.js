/**
 * Local list of birth details for consults. Device only — not the signed-in natal chart.
 */

const KEY = 'jyotish-natives-v1'
const MAX = 20

function loadAll() {
  try {
    const raw = localStorage.getItem(KEY)
    const list = raw ? JSON.parse(raw) : []
    return Array.isArray(list) ? list : []
  } catch {
    return []
  }
}

function saveAll(list) {
  try {
    localStorage.setItem(KEY, JSON.stringify(list.slice(0, MAX)))
  } catch { /* private mode or full */ }
}

function nativeId(form) {
  return [form.name || '', form.dob || '', form.tob || '', form.place_of_birth || '', form.gender || '']
    .join('|')
    .toLowerCase()
}

export function listNatives() {
  return loadAll()
}

export function rememberNative(form) {
  if (!form?.dob || !form?.place_of_birth) return loadAll()
  const id = nativeId(form)
  const next = {
    id,
    name: form.name || '',
    dob: form.dob,
    tob: form.tob || '',
    place_of_birth: form.place_of_birth,
    gender: form.gender || 'male',
    time_unknown: !!form.time_unknown,
    savedAt: new Date().toISOString(),
  }
  const rest = loadAll().filter((row) => row.id !== id)
  const list = [next, ...rest].slice(0, MAX)
  saveAll(list)
  return list
}

export function forgetNative(id) {
  const list = loadAll().filter((row) => row.id !== id)
  saveAll(list)
  return list
}
