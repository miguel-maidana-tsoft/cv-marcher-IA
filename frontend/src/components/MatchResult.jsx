import { useState } from 'react'
import { API_URL, cleanName } from '../api'
import TsoftPreview from './TsoftPreview'

function scoreColor(score) {
  if (score >= 80) return 'var(--ok)'
  if (score >= 60) return 'var(--warn)'
  return 'var(--brand)'
}

function verdictText(score) {
  if (score >= 90) return 'Match excelente'
  if (score >= 80) return 'Buen match'
  if (score >= 60) return 'Match parcial'
  return 'Match bajo'
}

// Below the eligibility threshold but close enough to still offer a download.
const BORDERLINE_SCORE = 70

function DownloadIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path d="M12 3v12m0 0l-4-4m4 4l4-4M5 21h14" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

export default function MatchResult({ result, onReset }) {
  const { score, eligible, candidate, match_analysis } = result
  const [downloading, setDownloading] = useState(false)
  const [error, setError] = useState(null)

  async function downloadTsoft() {
    setDownloading(true)
    setError(null)
    try {
      const res = await fetch(`${API_URL}/api/generate-tsoft`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(candidate),
      })
      if (!res.ok) {
        let detail = 'No se pudo generar el PDF.'
        try {
          detail = (await res.json()).detail || detail
        } catch {
          /* ignore */
        }
        throw new Error(detail)
      }
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      const name = cleanName(candidate?.name)
      const safe = name.replace(/[^a-z0-9_-]/gi, '_').replace(/_+/g, '_')
      a.download = safe ? `CV_Tsoft_${safe}.pdf` : 'CV_Tsoft.pdf'
      document.body.appendChild(a)
      a.click()
      a.remove()
      URL.revokeObjectURL(url)
    } catch (e) {
      setError(
        e.message === 'Failed to fetch'
          ? 'No se pudo conectar con el servidor.'
          : e.message,
      )
    } finally {
      setDownloading(false)
    }
  }

  const color = scoreColor(score)

  return (
    <div className="report">
      <div className="report-topbar">
        <button className="btn-back" onClick={onReset} type="button">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M15 18l-6-6 6-6" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          Analizar otro candidato
        </button>
        <span
          className={`pill ${eligible ? 'pill-ok' : 'pill-no'}`}
        >
          {eligible ? 'Elegible' : 'No elegible'}
        </span>
      </div>

      {/* Hero: score is the headline */}
      <div className="report-hero">
        <div
          className="score-ring"
          style={{ '--pct': score, '--ring': color }}
          role="img"
          aria-label={`Compatibilidad ${score} por ciento`}
        >
          <span className="num">
            {score}
            <span className="sign">%</span>
          </span>
        </div>
        <div className="hero-meta">
          <div className="label">Compatibilidad</div>
          <div className="verdict" style={{ color }}>
            {verdictText(score)}
          </div>
          {(cleanName(candidate?.name) || candidate?.title) && (
            <div className="hero-candidate">
              {[cleanName(candidate?.name), candidate?.title]
                .filter(Boolean)
                .join(' · ')}
            </div>
          )}
          <div className="progress">
            <span style={{ width: `${score}%`, background: color }} />
          </div>
        </div>
      </div>

      {/* Strengths + gaps side by side on desktop, stacked on mobile */}
      <div className="report-grid">
        {match_analysis?.strengths?.length > 0 && (
          <div className="card">
            <h3 className="card-title">
              <span className="mark ok" aria-hidden="true">✓</span> Fortalezas
            </h3>
            <ul className="findings">
              {match_analysis.strengths.map((s, i) => (
                <li key={i}>
                  <span className="dot ok" aria-hidden="true" />
                  <span>{s}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {match_analysis?.gaps?.length > 0 && (
          <div className="card">
            <h3 className="card-title">
              <span className="mark warn" aria-hidden="true">!</span> Brechas
            </h3>
            <ul className="findings">
              {match_analysis.gaps.map((g, i) => (
                <li key={i}>
                  <span className="dot warn" aria-hidden="true" />
                  <span>{g}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {match_analysis?.summary && (
        <div className="card">
          <h3 className="card-title">Resumen del match</h3>
          <p className="summary">{match_analysis.summary}</p>
        </div>
      )}

      {eligible && (
        <div className="card">
          <TsoftPreview candidate={candidate} />
        </div>
      )}

      {/* Action footer */}
      <div className="report-actions">
        {eligible ? (
          <button
            className="btn-primary"
            onClick={downloadTsoft}
            disabled={downloading}
          >
            {downloading ? (
              'Generando PDF…'
            ) : (
              <>
                <DownloadIcon />
                Descargar en formato Tsoft
              </>
            )}
          </button>
        ) : (
          <>
            <div className="not-eligible">
              El candidato no supera el umbral mínimo de compatibilidad (80%).
            </div>
            {score >= BORDERLINE_SCORE && (
              <button
                className="btn-secondary"
                onClick={downloadTsoft}
                disabled={downloading}
              >
                {downloading ? (
                  'Generando PDF…'
                ) : (
                  <>
                    <DownloadIcon />
                    Descargar de todos modos
                  </>
                )}
              </button>
            )}
          </>
        )}

        {error && (
          <div className="error-box" role="alert" aria-live="polite">
            {error}
          </div>
        )}
      </div>
    </div>
  )
}
