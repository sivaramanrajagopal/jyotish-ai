/**
 * Saved birth details on this device for switching clients.
 */
export default function NativesList({ natives, onLoad, onForget }) {
  if (!natives?.length) return null
  return (
    <div className="natives-list" aria-label="Saved natives on this device">
      <p className="natives-list__title">Saved on this device</p>
      <ul className="natives-list__ul">
        {natives.map((row) => (
          <li key={row.id} className="natives-list__row">
            <button type="button" className="natives-list__load" onClick={() => onLoad(row)}>
              <span className="natives-list__name">{row.name || 'Unnamed'}</span>
              <span className="natives-list__meta">
                {row.dob} {row.tob ? `· ${row.tob}` : ''} · {row.place_of_birth}
              </span>
            </button>
            <button
              type="button"
              className="natives-list__forget"
              onClick={() => onForget(row.id)}
              aria-label={`Remove ${row.name || row.dob}`}
            >
              Remove
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
