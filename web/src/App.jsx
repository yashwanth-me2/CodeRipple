import { useEffect, useState } from 'react'
import Ripple from './Ripple.jsx'

export default function App() {
  const [samples, setSamples] = useState([])
  const [diff, setDiff] = useState('')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('/api/samples')
      .then((response) => response.json())
      .then(setSamples)
      .catch(() => setError('Could not reach the server.'))
  }, [])

  // An old result must not stay next to different text.
  function change(text) {
    setDiff(text)
    setResult(null)
    setError('')
  }

  async function analyse() {
    setResult(null)
    setError('')
    try {
      const response = await fetch('/api/analyse', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ diff }),
      })
      const body = await response.json()
      if (response.ok) setResult(body)
      else setError(body.detail)
    } catch {
      setError('Could not reach the server.')
    }
  }

  return (
    <main>
      <h1>CodeRipple</h1>
      <p>See what a code change could break in a small Java shop app, and which tests to run.</p>

      <h2>1. Choose or paste a change</h2>
      <div className="samples">
        {samples.map((sample) => (
          <button key={sample.name} className={diff === sample.diff ? 'chosen' : ''}
            onClick={() => change(sample.diff)}>
            {sample.name}
          </button>
        ))}
      </div>
      <textarea value={diff} onChange={(event) => change(event.target.value)} rows="12"
        spellCheck="false" aria-label="Git diff" placeholder="Paste a Git diff here" />
      <button className="run" onClick={analyse} disabled={!diff.trim()}>Analyse</button>

      {error && <p className="message error" role="alert">{error}</p>}
      {result && <Result result={result} diff={diff} />}
    </main>
  )
}

function Result({ result, diff }) {
  const { not_checked, uncovered, changed, affected, tests, total_tests, ripple } = result
  return (
    <>
      {not_checked.length > 0 && (
        <p className="message warning">
          Not checked, because these files are not in the demo app: {not_checked.join(', ')}
        </p>
      )}
      {uncovered.length > 0 && (
        <p className="message warning">
          No test covers this change. Consider adding one. ({uncovered.join(', ')})
        </p>
      )}

      <Explanation diff={diff} />

      <h2>2. The ripple</h2>
      {ripple.methods.length + ripple.test_classes.length > 0
        ? <><Ripple ripple={ripple} /><ColourKey /></>
        : <p>Nothing to show.</p>}

      <h2>3. Affected code</h2>
      <h3>Changed</h3>
      <List items={changed} />
      <h3>Affected (who calls what)</h3>
      <List items={Object.values(affected).map((path) => path.join(' → '))} />

      <h2>4. Tests to run ({tests.length} of {total_tests})</h2>
      <List items={tests} />
    </>
  )
}

// The words matter too: colour alone does not work for everyone.
function ColourKey() {
  return (
    <ul className="key">
      <li className="changed">Red = changed</li>
      <li className="affected">Orange = affected</li>
      <li className="test">Green = tests to run</li>
    </ul>
  )
}

function Explanation({ diff }) {
  const [language, setLanguage] = useState('en')
  const [answer, setAnswer] = useState(null)
  const [busy, setBusy] = useState(false)
  const [failed, setFailed] = useState(false)

  async function explain() {
    setBusy(true)
    setFailed(false)
    try {
      const response = await fetch('/api/explain', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ diff, language }),
      })
      if (!response.ok) throw new Error()
      setAnswer({ ...(await response.json()), language })
    } catch {
      setFailed(true)
    }
    setBusy(false)
  }

  return (
    <section className="explanation">
      <select value={language} disabled={busy} aria-label="Language of the explanation"
        onChange={(event) => { setLanguage(event.target.value); setAnswer(null) }}>
        <option value="en">English</option>
        <option value="ja">日本語</option>
      </select>
      <button onClick={explain} disabled={busy}>{busy ? 'Explaining…' : 'Explain'}</button>
      {failed && <p className="message error" role="alert">Could not get an explanation.</p>}
      {answer && (
        <div className="message" aria-live="polite">
          <small>{answer.source === 'gemini' ? 'Written by Gemini' : 'Basic summary (no AI)'}</small>
          <p lang={answer.language}>{answer.text}</p>
        </div>
      )}
    </section>
  )
}

function List({ items }) {
  if (items.length === 0) return <p>None</p>
  return <ul>{items.map((item) => <li key={item}>{item}</li>)}</ul>
}
