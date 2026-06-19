// Optional lightweight preview of the structured candidate data, mirroring
// the Tsoft layout (dark identity column + light body). Shown above the
// download button when a candidate is eligible.
import { cleanName } from '../api'

export default function TsoftPreview({ candidate }) {
  if (!candidate) return null
  const name = cleanName(candidate.name)
  const skills = candidate.technical_skills || {}
  const groups = [
    ['languages', 'Lenguajes'],
    ['frameworks', 'Frameworks'],
    ['tools', 'Herramientas'],
    ['databases', 'Bases de datos'],
    ['cloud', 'Cloud'],
    ['other', 'Otros'],
  ]

  return (
    <div>
      <h3 className="card-title">Vista previa Tsoft</h3>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '38% 1fr',
          borderRadius: 10,
          overflow: 'hidden',
          border: '1px solid var(--line)',
          fontSize: 11,
        }}
      >
        <div style={{ background: '#0D1B3E', color: '#fff', padding: 12 }}>
          <div style={{ color: 'var(--red)', fontWeight: 700 }}>▶ TSOFT</div>
          {name && (
            <div style={{ fontWeight: 700, marginTop: 8 }}>{name}</div>
          )}
          <div style={{ color: '#c9ccd6' }}>{candidate.title || ''}</div>
          {groups.map(([k, label]) =>
            (skills[k] || []).length ? (
              <div key={k} style={{ marginTop: 8 }}>
                <div style={{ color: 'var(--red)', fontWeight: 700 }}>
                  {label}
                </div>
                <div>{skills[k].join(', ')}</div>
              </div>
            ) : null,
          )}
        </div>
        <div style={{ background: '#fff', padding: 12 }}>
          <div style={{ fontWeight: 700, color: 'var(--red)' }}>
            EXPERIENCIA
          </div>
          {(candidate.experience || []).map((e, i) => (
            <div key={i} style={{ marginTop: 6 }}>
              <strong>{e.company}</strong>{' '}
              <span style={{ color: 'var(--red)' }}>{e.period}</span>
              <div style={{ color: 'var(--grey)' }}>{e.role}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
