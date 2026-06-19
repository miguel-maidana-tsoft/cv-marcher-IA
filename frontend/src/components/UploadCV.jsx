import { useRef, useState } from 'react'

// Drag-and-drop / click uploader for the candidate CV. Accepts PDF only.
export default function UploadCV({ file, onSelect }) {
  const inputRef = useRef(null)
  const [drag, setDrag] = useState(false)

  function pick(selected) {
    if (!selected) return
    if (!selected.name.toLowerCase().endsWith('.pdf')) {
      alert('El CV debe ser un archivo PDF.')
      return
    }
    onSelect(selected)
  }

  function openPicker() {
    inputRef.current?.click()
  }

  function onDrop(e) {
    e.preventDefault()
    setDrag(false)
    pick(e.dataTransfer.files?.[0])
  }

  return (
    <div
      className={`dropzone ${drag ? 'drag' : ''} ${file ? 'has-file' : ''}`}
      role="button"
      tabIndex={0}
      aria-label={
        file ? `CV seleccionado: ${file.name}. Cambiar archivo.` : 'Subir el CV en PDF'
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
      onDrop={onDrop}
    >
      <input
        ref={inputRef}
        type="file"
        accept="application/pdf,.pdf"
        aria-label="Archivo de CV en PDF"
        hidden
        onChange={(e) => pick(e.target.files?.[0])}
      />
      {file ? (
        <>
          <svg className="icon" width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M20 6L9 17l-5-5" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          <div className="filename">{file.name}</div>
        </>
      ) : (
        <>
          <svg className="icon" width="26" height="26" viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <path d="M12 16V4m0 0L8 8m4-4l4 4M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          <div className="prompt">Arrastrá el CV o hacé clic para elegir</div>
          <div className="hint">Solo PDF · máx. 10&nbsp;MB</div>
        </>
      )}
    </div>
  )
}
