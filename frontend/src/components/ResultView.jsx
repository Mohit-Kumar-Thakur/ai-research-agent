import Markdown from 'react-markdown'

export default function ResultView({ query, result, sources }) {
  return (
    <article className="card result-card">
      <h2 className="result-query">{query}</h2>
      <div className="markdown">
        <Markdown>{result}</Markdown>
      </div>

      {sources?.length > 0 && (
        <footer className="sources">
          <h3>Sources</h3>
          <ol>
            {sources.map((url) => (
              <li key={url}>
                <a href={url} target="_blank" rel="noreferrer">
                  {url}
                </a>
              </li>
            ))}
          </ol>
        </footer>
      )}
    </article>
  )
}
