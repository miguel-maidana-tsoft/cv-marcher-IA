// Central place for the backend base URL. Defaults to the local backend;
// override with VITE_API_URL (.env.development) when needed.
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080'

// Values the model sometimes returns when a field is missing in the CV.
const NAME_PLACEHOLDER =
  /^(no\s+especificad[oa]|sin\s+nombre|n\/?a|not\s+specified|unknown|desconocid[oa]|[—-]+)$/i

// Returns a real candidate name, or '' for empty/placeholder values.
export function cleanName(name) {
  const n = (name || '').trim()
  return n && !NAME_PLACEHOLDER.test(n) ? n : ''
}
