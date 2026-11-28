/**
 * Expandable, bookmarkable method for the Children (D7) tab.
 * Link: ?tab=d7#how-d7
 */
import { useEffect, useState } from 'react'

const LINK_HASH = 'how-d7'

function methodUrl() {
  const url = new URL(window.location.href)
  url.searchParams.set('tab', 'd7')
  url.hash = LINK_HASH
  return url.toString()
}

function Step({ n, title, children, defaultOpen = false }) {
  return (
    <details className="ch-method__step" defaultOpen={defaultOpen}>
      <summary className="ch-method__step-sum">
        <span className="ch-method__n">{n}</span>
        {title}
      </summary>
      <div className="ch-method__step-body">{children}</div>
    </details>
  )
}

export default function ChildrenMethodGuide({ data }) {
  const s = data?.summary || {}
  const years = s.window || {}
  const kids = (data?.children || []).slice(0, 5)
  const [open, setOpen] = useState(() => {
    try {
      return window.location.hash.replace('#', '') === LINK_HASH
    } catch {
      return false
    }
  })
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    const onHash = () => {
      if (window.location.hash.replace('#', '') === LINK_HASH) setOpen(true)
    }
    window.addEventListener('hashchange', onHash)
    onHash()
    return () => window.removeEventListener('hashchange', onHash)
  }, [])

  const copyLink = async (e) => {
    e.preventDefault()
    e.stopPropagation()
    try {
      await navigator.clipboard.writeText(methodUrl())
      setCopied(true)
      window.setTimeout(() => setCopied(false), 2000)
    } catch {
      setCopied(false)
    }
  }

  return (
    <details
      id={LINK_HASH}
      className="ch-method"
      open={open}
      onToggle={(e) => setOpen(e.currentTarget.open)}
    >
      <summary className="ch-method__sum">
        <span className="ch-method__icon" aria-hidden>📐</span>
        <span>How this is calculated</span>
        <button
          type="button"
          className="ch-method__link"
          onClick={copyLink}
        >
          {copied ? 'Copied link' : 'Copy link'}
        </button>
      </summary>

      <div className="ch-method__body">
        <p>
          Bookmark <code>?tab=d7#how-d7</code> to return here. Sidereal Lahiri, whole-sign houses.
          Not medical advice. D7 7th is the 2nd child, never marriage.
        </p>

        <Step n="1" title="Build D7 (Saptamsa) from D1 degrees" defaultOpen>
          <p>Each 30° sign is cut into 7 parts of 30°/7 (about 4° 17′ 8.57″):</p>
          <ol className="ch-method__parts">
            <li>0° – 4° 17′ 08.57″</li>
            <li>4° 17′ 08.57″ – 8° 34′ 17.14″</li>
            <li>8° 34′ 17.14″ – 12° 51′ 25.71″</li>
            <li>12° 51′ 25.71″ – 17° 08′ 34.28″</li>
            <li>17° 08′ 34.28″ – 21° 25′ 42.85″</li>
            <li>21° 25′ 42.85″ – 25° 42′ 51.42″</li>
            <li>25° 42′ 51.42″ – 30°</li>
          </ol>
          <p>
            <strong>Odd D1 sign</strong> (Aries, Gemini, Leo, Libra, Sagittarius, Aquarius): count that many signs
            forward from the same sign. Example: 10° Gemini is the 3rd part → Gemini, Cancer, Leo.
          </p>
          <p>
            <strong>Even D1 sign</strong> (Taurus, Cancer, Virgo, Scorpio, Capricorn, Pisces): start from the 7th sign,
            then count. Taurus starts at Scorpio; 6° Taurus is the 2nd part → Scorpio, Sagittarius.
          </p>
          <p>The same rule is applied to the D1 Lagna degree to get D7 Lagna, then to every planet.</p>
        </Step>

        <Step n="2" title="On this chart — D7 lagna and child houses">
          <p>
            This D7 Lagna is <strong>{s.d7_lagna || '—'}</strong> ({s.d7_odd ? 'odd' : 'even'}),
            so we count <strong>{s.count || '—'}</strong>.
          </p>
          <div className="ch-method__table-wrap">
          <table className="ch-method__table">
            <thead>
              <tr>
                <th>Child</th>
                <th>D1 house</th>
                <th>D7 house</th>
              </tr>
            </thead>
            <tbody>
              {kids.map((c) => (
                <tr key={c.n}>
                  <td>{c.label}</td>
                  <td>{c.d1_house}</td>
                  <td>{c.d7_house}</td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
          <p>
            D1 always jumps 3rd from the 5th: 5, 7, 9, 11, 1. D7 odd uses the same 5-7-9.
            D7 even reverses: 9, 7, 5, 3, 1. The 2nd child is the D7 7th on both counts.
          </p>
        </Step>

        <Step n="3" title="Four layers for each child">
          <ol>
            <li>
              <strong>D1.</strong> Occupants and aspects on that house, lord strength (dusthana, combustion in the natal
              chart, dignity), Jupiter to the house or lord, Papa Kartari.
            </li>
            <li>
              <strong>D7.</strong> The matching D7 house only. Planets named here are D7 placements, not D1.
            </li>
            <li>
              <strong>D1 lord in D7.</strong> If that lord sits in a D7 kendra (1, 4, 7, 10) or trikona (1, 5, 9), the
              child is strongly promised.
            </li>
            <li>
              <strong>Sphuta.</strong> Male Beeja = Sun + Venus + Jupiter. Female Kshetra = Moon + Mars + Jupiter.
              Strong Beeja: odd sign and odd Navamsa. Strong Kshetra: even sign and even Navamsa.
            </li>
          </ol>
        </Step>

        <Step n="4" title="What the badges mean">
          <ul>
            <li><strong>Supported</strong> — D1 or D7 backs the house, or the D1 lord sits well in D7.</li>
            <li><strong>Some support</strong> — a helpful link, with a weaker layer still in view.</li>
            <li><strong>Ordinary</strong> — neither strongly backed nor clearly blocked.</li>
            <li><strong>Extra care</strong> — delay or extra effort. Not a medical no.</li>
            <li><strong>Weaker promise</strong> — both layers afflicted without a D7 kendra/trikona rescue.</li>
            <li><strong>Mixed season</strong> — dasha pair has Rahu/Ketu, or it lights more than one child house. Timing of effort; natal fruit does not move.</li>
            <li><strong>Mixed sky</strong> — transiting Jupiter and Saturn both touch that child house or its lord.</li>
          </ul>
        </Step>

        <Step n="5" title="When it can show — dasha years">
          <p>{years.line || 'Dasha years in a classical reproductive span, not a medical fertility test.'}</p>
          <p>
            Female charts use about age 16–48; male about 18–55; other 16–55. A house that is promised still needs a
            dasha linked to that house, its lord, or Jupiter in D1 or D7, inside that span. Gochara is Jupiter and
            Saturn together on the same house.
          </p>
        </Step>
      </div>
    </details>
  )
}
