/**
 * House-first glance plus planet goals. Collapsed by default; tables
 * stack on a phone. Sthana from lagna only.
 */
import { useMemo } from 'react'
import { buildHouseMatrix, buildPlanetMatrix } from '../lib/houseMatrix'

function HousesIcon() {
  return (
    <svg className="hm-sheet__icon" viewBox="0 0 24 24" aria-hidden="true">
      <rect x="3" y="3" width="7" height="7" rx="1" fill="none" stroke="currentColor" strokeWidth="1.75" />
      <rect x="14" y="3" width="7" height="7" rx="1" fill="none" stroke="currentColor" strokeWidth="1.75" />
      <rect x="3" y="14" width="7" height="7" rx="1" fill="none" stroke="currentColor" strokeWidth="1.75" />
      <rect x="14" y="14" width="7" height="7" rx="1" fill="none" stroke="currentColor" strokeWidth="1.75" />
    </svg>
  )
}

function PlanetsIcon() {
  return (
    <svg className="hm-sheet__icon" viewBox="0 0 24 24" aria-hidden="true">
      <circle cx="12" cy="12" r="3.2" fill="none" stroke="currentColor" strokeWidth="1.75" />
      <circle cx="12" cy="12" r="8" fill="none" stroke="currentColor" strokeWidth="1.5" strokeDasharray="2.2 2.4" />
    </svg>
  )
}

export default function HouseMatrix({ chart }) {
  const rows = useMemo(() => buildHouseMatrix(chart), [chart])
  const planets = useMemo(() => buildPlanetMatrix(chart), [chart])
  if (!rows.length) return null

  return (
    <section className="hm-sheet" aria-label="Twelve house matrix">
      <details className="hm-sheet__fold">
        <summary className="hm-sheet__summary">
          <HousesIcon />
          <span className="hm-sheet__name">
            12 houses from lagna
            <span className="hm-sheet__h-ta">லக்னத்திலிருந்து 12 வீடுகள்</span>
          </span>
        </summary>
        <div className="hm-sheet__scroll">
          <table className="hm-sheet__table">
            <thead>
              <tr>
                <th>House<span className="hm-sheet__sub">வீடு</span></th>
                <th>Sign<span className="hm-sheet__sub">ராசி</span></th>
                <th>Sthana<span className="hm-sheet__sub">ஸ்தானம்</span></th>
                <th>Occupants<span className="hm-sheet__sub">யார் இங்கு</span></th>
                <th>Lord<span className="hm-sheet__sub">அதிபதி</span></th>
                <th>Lord sits in<span className="hm-sheet__sub">அதிபதி வீடு</span></th>
                <th>Carry<span className="hm-sheet__sub">சுமை</span></th>
                <th>Drop<span className="hm-sheet__sub">இறக்கம்</span></th>
                <th>Permission<span className="hm-sheet__sub">அனுமதி</span></th>
                <th>Remarks<span className="hm-sheet__sub">குறிப்பு</span></th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.house}>
                  <th scope="row">{row.house}</th>
                  <td data-label="Sign">
                    {row.sign}
                    <span className="hm-sheet__sub">{row.signTa}</span>
                  </td>
                  <td data-label="Sthana">
                    {row.kind.labels.length ? row.kind.en : '—'}
                    <span className="hm-sheet__sub">{row.kind.labels.length ? row.kind.ta : '—'}</span>
                  </td>
                  <td data-label="Occupants">
                    {row.whoCellEn}
                    <span className="hm-sheet__sub">{row.whoCellTa}</span>
                  </td>
                  <td data-label="Lord">
                    {row.lord}
                    <span className="hm-sheet__sub">{row.lordTaName}</span>
                  </td>
                  <td data-label="Lord sits in">{row.lordHouse ?? '—'}</td>
                  <td className="hm-sheet__formula" data-label="Carry">
                    {row.carryEn}
                    <span className="hm-sheet__sub">{row.carryTa}</span>
                  </td>
                  <td className="hm-sheet__formula" data-label="Drop">
                    {row.dropEn}
                    <span className="hm-sheet__sub">{row.dropTa}</span>
                  </td>
                  <td className="hm-sheet__formula" data-label="Permission">
                    {row.permitEn}
                    <span className="hm-sheet__sub">{row.permitTa}</span>
                  </td>
                  <td className="hm-sheet__remark" data-label="Remarks">
                    {row.remarkEn}
                    <span className="hm-sheet__sub">{row.remarkTa}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>

      {planets.length > 0 && (
        <details className="hm-sheet__fold hm-sheet__fold--planets">
          <summary className="hm-sheet__summary">
            <PlanetsIcon />
            <span className="hm-sheet__name hm-sheet__name--sub">
              9 planets · goal at the seat
              <span className="hm-sheet__h-ta">9 கிரகங்கள் · அமர்ந்த வீட்டின் குறிக்கோள்</span>
            </span>
          </summary>
          <div className="hm-sheet__scroll">
            <table className="hm-sheet__table hm-sheet__table--planets">
              <thead>
                <tr>
                  <th>Planet<span className="hm-sheet__sub">கிரகம்</span></th>
                  <th>Seat<span className="hm-sheet__sub">அமர்வு</span></th>
                  <th>Owns<span className="hm-sheet__sub">அதிபதி</span></th>
                  <th>Goal<span className="hm-sheet__sub">குறிக்கோள்</span></th>
                  <th>Dispositor<span className="hm-sheet__sub">ராசியதிபதி</span></th>
                  <th>Drishti<span className="hm-sheet__sub">திரிஷ்டி</span></th>
                </tr>
              </thead>
              <tbody>
                {planets.map((row) => (
                  <tr key={row.planet}>
                    <th scope="row">
                      {row.planet}
                      <span className="hm-sheet__sub">{row.planetTa}</span>
                    </th>
                    <td data-label="Seat">
                      {row.house ?? '—'} {row.sign || ''}
                      <span className="hm-sheet__sub">{row.signTa}</span>
                    </td>
                    <td data-label="Owns">{row.ownsEn}</td>
                    <td className="hm-sheet__formula" data-label="Goal">
                      {row.goalEn}
                      <span className="hm-sheet__sub">{row.goalTa}</span>
                    </td>
                    <td className="hm-sheet__formula" data-label="Dispositor">
                      {row.dispEn}
                      <span className="hm-sheet__sub">{row.dispTa}</span>
                    </td>
                    <td data-label="Drishti">
                      {row.gazeEn}
                      <span className="hm-sheet__sub">{row.gazeStepsEn}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      )}
    </section>
  )
}
