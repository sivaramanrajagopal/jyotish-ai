/**
 * Client sitting list: question, short answer, plain why.
 * House-line detail stays folded.
 */
export default function ClientQuestions({ sitting }) {
  const answers = sitting?.answers || []
  if (!answers.length) return null

  return (
    <article className="td-card">
      <h3 className="td-card__title">Client questions</h3>
      {sitting.limit && <p className="td-card__hint">{sitting.limit}</p>}
      <ul className="ch-sit">
        {answers.map((row) => {
          const plain = (row.plain || '').trim()
          const why = (row.why || '').trim()
          const showFold = why && why !== plain
          return (
            <li key={row.id} className="ch-sit__row">
              <p className="ch-sit__q">{row.question}</p>
              <p className="ch-sit__a">{row.answer}</p>
              {plain && plain !== row.answer && (
                <p className="ch-sit__plain">{plain}</p>
              )}
              {showFold && (
                <details className="ch-sit__tech">
                  <summary>For the astrologer</summary>
                  <p>{why}</p>
                </details>
              )}
            </li>
          )
        })}
      </ul>
    </article>
  )
}
