import { useState } from 'react'
import { API_URL } from './api'
import UploadCV from './components/UploadCV'
import JobDescriptionInput from './components/JobDescriptionInput'
import MatchResult from './components/MatchResult'

// App states: idle (input) → loading → result | error (back to idle)
export default function App() {
  const [cvFile, setCvFile] = useState(null)
  const [jdMode, setJdMode] = useState('file') // 'file' | 'text'
  const [jdFile, setJdFile] = useState(null)
  const [jdText, setJdText] = useState('')

  const [status, setStatus] = useState('idle') // idle | loading | result
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const jdReady = jdMode === 'file' ? !!jdFile : jdText.trim().length >= 50
  const canSubmit = !!cvFile && jdReady && status !== 'loading'

  async function analyze() {
    setStatus('loading')
    setError(null)
    setResult(null)

    const form = new FormData()
    form.append('cv_file', cvFile)
    if (jdMode === 'file') {
      form.append('jd_file', jdFile)
    } else {
      form.append('jd_text', jdText.trim())
    }

    try {
      const res = await fetch(`${API_URL}/api/analyze`, {
        method: 'POST',
        body: form,
      })
      if (!res.ok) {
        let detail = `Error ${res.status}`
        try {
          detail = (await res.json()).detail || detail
        } catch {
          /* ignore */
        }
        throw new Error(detail)
      }
      const data = await res.json()
      setResult(data)
      setStatus('result')
    } catch (e) {
      setError(
        e.message === 'Failed to fetch'
          ? 'No se pudo conectar con el servidor. Verificá que el backend esté corriendo.'
          : e.message,
      )
      setStatus('idle')
    }
  }

  function reset() {
    setCvFile(null)
    setJdFile(null)
    setJdText('')
    setJdMode('file')
    setResult(null)
    setError(null)
    setStatus('idle')
  }

  return (
    <div className="app">
      <header className="app-header">
        <span className="play" aria-hidden="true">▶</span>
        <h1>
          DocAI <span className="dim">· CV Matcher</span>
        </h1>
        <span className="sub">Tsoft</span>
      </header>

      <main className="main">
        {/* ---- Input screen ---- */}
        {status !== 'result' && (
          <section className="input-screen" aria-busy={status === 'loading'}>
            <div className="input-card">
              <div className="intro">
                <h2 className="intro-title">Evaluá un candidato</h2>
                <p className="intro-sub">
                  Subí el CV y la descripción del puesto para medir la
                  compatibilidad.
                </p>
              </div>

              <div className="field">
                <div className="field-head">
                  <span className="step-num" aria-hidden="true">01</span>
                  <span className="field-label">CV del candidato</span>
                </div>
                <UploadCV file={cvFile} onSelect={setCvFile} />
              </div>

              <div className="field">
                <div className="field-head">
                  <span className="step-num" aria-hidden="true">02</span>
                  <span className="field-label">Descripción del puesto</span>
                </div>
                <JobDescriptionInput
                  mode={jdMode}
                  setMode={setJdMode}
                  jdFile={jdFile}
                  onSelectFile={setJdFile}
                  jdText={jdText}
                  setJdText={setJdText}
                />
              </div>

              <button
                className="btn-primary"
                onClick={analyze}
                disabled={!canSubmit}
              >
                {status === 'loading'
                  ? 'Analizando…'
                  : 'Analizar compatibilidad'}
              </button>

              {error && (
                <div className="error-box" role="alert" aria-live="polite">
                  {error}
                </div>
              )}
            </div>

            {status === 'loading' && (
              <div className="loading-overlay" aria-live="polite">
                <div className="spinner" aria-hidden="true" />
                <div className="loading-text">Analizando compatibilidad…</div>
                <div className="loading-hint">
                  Leyendo el CV y comparándolo con el puesto. Puede tardar unos
                  segundos.
                </div>
              </div>
            )}
          </section>
        )}

        {/* ---- Report screen ---- */}
        {status === 'result' && result && (
          <MatchResult result={result} onReset={reset} />
        )}
      </main>
    </div>
  )
}
