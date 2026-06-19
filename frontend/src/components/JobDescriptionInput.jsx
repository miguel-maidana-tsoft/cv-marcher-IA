import { useId, useRef, useState } from 'react'

// Job description input with two modes: upload a PDF or paste text.
export default function JobDescriptionInput({
  mode,
  setMode,
  jdFile,
  onSelectFile,
  jdText,
  setJdText,
}) {
  const inputRef = useRef(null)
  const [drag, setDrag] = useState(false)
  const textId = useId()

  function pick(selected) {
    if (!selected) return
    if (!selected.name.toLowerCase().endsWith('.pdf')) {
      alert('El job description debe ser un archivo PDF.')
      return
    }
    onSelectFile(selected)
  }

  function openPicker() {
    inputRef.current?.click()
  }

  return (
    <div>
      <div className="tabs" role="tablist" aria-label="Modo de descripción del puesto">
        <button
          className={mode === 'file' ? 'active' : ''}
          onClick={() => setMode('file')}
          type="button"
          role="tab"
          aria-selected={mode === 'file'}
        >
          Subir PDF
        </button>
        <button
          className={mode === 'text' ? 'active' : ''}
          onClick={() => setMode('text')}
          type="button"
          role="tab"
          aria-selected={mode === 'text'}
        >
          Pegar texto
        </button>
      </div>

      {mode === 'file' ? (
        <div
          className={`dropzone ${drag ? 'drag' : ''} ${jdFile ? 'has-file' : ''}`}
          role="button"
          tabIndex={0}
          aria-label={
            jdFile
              ? `Descripción seleccionada: ${jdFile.name}. Cambiar archivo.`
              : 'Subir la descripción del puesto en PDF'
          }
          onClick={openPicker}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault()
              openPicker()
            }
          }}
          onDragOver={(e) => {
            e.preventDefault()
            setDrag(true)
          }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => {
            e.preventDefault()
            setDrag(false)
            pick(e.dataTransfer.files?.[0])
          }}
        >
          <input
            ref={inputRef}
            type="file"
            accept="application/pdf,.pdf"
            aria-label="Archivo de descripción del puesto en PDF"
            hidden
            onChange={(e) => pick(e.target.files?.[0])}
          />
          {jdFile ? (
            <>
              <svg className="icon" width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <path d="M20 6L9 17l-5-5" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              <div className="filename">{jdFile.name}</div>
            </>
          ) : (
            <>
              <svg className="icon" width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <path d="M12 16V4m0 0L8 8m4-4l4 4M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              <div className="prompt">Arrastrá el job description o hacé clic</div>
              <div className="hint">Solo PDF · máx. 10&nbsp;MB</div>
            </>
          )}
        </div>
      ) : (
        <>
          <label htmlFor={textId} className="sr-only">
            Descripción del puesto
          </label>
          <textarea
            id={textId}
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            placeholder="Pegá la descripción del puesto…"
          />
          <div className="char-count">
            {jdText.trim().length} caracteres
            {jdText.trim().length < 50 && ' · mínimo 50'}
          </div>
        </>
      )}
    </div>
  )
}
