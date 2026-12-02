import { useEffect, useState } from 'react'
import { Moon, Sun, Languages, Clock3, BarChart3, Info, Trash2, Copy, Search, Menu, X } from 'lucide-react'
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts'
import {
  translateText,
  getHistory,
  deleteHistoryEntry,
  clearHistory,
  getAnalytics,
  getModels,
} from './services/api'

const LANG_NAMES = { en: 'English', hi: 'Hindi', bn: 'Bengali' }
const LANG_COLORS = { en: '#2563eb', hi: '#f97316', bn: '#16a34a', unknown: '#64748b', ambiguous: '#9333ea', other: '#94a3b8' }

function App() {
  const [page, setPage] = useState('translator')
  const [dark, setDark] = useState(() => localStorage.getItem('theme') === 'dark')
  const [menuOpen, setMenuOpen] = useState(false)

  useEffect(() => {
    document.documentElement.dataset.theme = dark ? 'dark' : 'light'
    localStorage.setItem('theme', dark ? 'dark' : 'light')
  }, [dark])

  const nav = [
    ['translator', 'Translator', Languages],
    ['history', 'History', Clock3],
    ['analytics', 'Analytics', BarChart3],
    ['about', 'About', Info],
  ]

  return (
    <div className="app-shell">
      <nav className="navbar">
        <button className="brand" onClick={() => setPage('translator')} aria-label="Go to translator">
          <span className="brand-mark"><Languages size={20} /></span>
          <span>CodeSwitch <b>AI</b></span>
        </button>
        <button className="menu-button" onClick={() => setMenuOpen((value) => !value)} aria-label="Toggle navigation">
          {menuOpen ? <X /> : <Menu />}
        </button>
        <div className={`nav-links ${menuOpen ? 'open' : ''}`}>
          {nav.map(([id, label, Icon]) => (
            <button key={id} className={page === id ? 'active' : ''} onClick={() => { setPage(id); setMenuOpen(false) }}>
              <Icon size={17} /> {label}
            </button>
          ))}
        </div>
        <button className="theme-button" onClick={() => setDark((value) => !value)} aria-label="Toggle color theme">
          {dark ? <Sun size={18} /> : <Moon size={18} />}
        </button>
      </nav>
      <main>
        {page === 'translator' && <Translator />}
        {page === 'history' && <HistoryPage />}
        {page === 'analytics' && <AnalyticsPage />}
        {page === 'about' && <AboutPage />}
      </main>
    </div>
  )
}

function Translator() {
  const [text, setText] = useState('')
  const [target, setTarget] = useState('en')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function submit() {
    if (!text.trim()) {
      setError('Enter text to translate.')
      return
    }
    setLoading(true)
    setError('')
    setResult(null)
    try {
      setResult(await translateText(text, target))
    } catch (err) {
      if (!err.response || err.code === 'ECONNABORTED') {
        setError('The backend may be waking after inactivity. Wait up to a minute and retry; if it continues, check the deployed API URL and CORS settings.')
      } else {
        setError(err.response?.data?.detail || 'The translation service could not complete this request.')
      }
    } finally {
      setLoading(false)
    }
  }

  const samples = [
    'Aaj ka meeting schedule bahut busy hai, let’s reschedule.',
    'Mujhe coding bahut pasand hai.',
    'Ami tomorrow college jabo.',
  ]
  const chartData = result ? Object.entries(result.language_distribution).map(([name, value]) => ({ name: LANG_NAMES[name] || name, value })) : []

  return (
    <section className="hero">
      <div className="hero-heading">
        <span className="eyebrow">AI-powered multilingual translation</span>
        <h1>Breaking Language Barriers Through<br /><span>Intelligent Translation</span></h1>
        <p>Understand code-switched sentences word by word, while preserving full-sentence context.</p>
      </div>

      <div className="translator-grid">
        <div className="card input-card">
          <div className="card-toolbar">
            <label htmlFor="source-text">Source text</label>
            <select value={target} onChange={(event) => setTarget(event.target.value)} aria-label="Target language">
              <option value="en">Translate to English</option>
              <option value="hi">Translate to Hindi</option>
              <option value="bn">Translate to Bengali</option>
            </select>
          </div>
          <textarea id="source-text" value={text} onChange={(event) => setText(event.target.value)} maxLength={5000}
            placeholder="Type or paste a code-switched sentence..." />
          <div className="input-footer">
            <span>{text.length} / 5000</span>
            <div>
              <button className="text-button" onClick={() => setText(samples[Math.floor(Math.random() * samples.length)])}>Use sample</button>
              <button className="text-button" onClick={() => { setText(''); setResult(null); setError('') }}>Clear</button>
            </div>
          </div>
          {error && <div className="alert" role="alert">{error}</div>}
          <button className="primary-button" onClick={submit} disabled={loading}>
            {loading ? <><span className="spinner" /> Translating...</> : <><Languages size={18} /> Translate</>}
          </button>
        </div>

        <div className="card output-card">
          <div className="card-toolbar"><label>Translation</label>{result && <span className="status">{result.processing_time_ms} ms</span>}</div>
          {loading ? (
            <div className="skeletons"><div /><div /><div /></div>
          ) : result ? (
            <>
              <div className="translation-output">{result.translated_text}</div>
              <button className="copy-button" onClick={() => navigator.clipboard.writeText(result.translated_text)}><Copy size={16} /> Copy</button>
            </>
          ) : <div className="empty-output"><Languages size={34} /><span>Your translation will appear here</span></div>}
        </div>
      </div>

      {result && (
        <div className="insights-grid">
          <div className="card analysis-card">
            <h3>Word-level language analysis</h3>
            <div className="tokens">
              {result.tokens.map((token, index) => (
                <span key={`${token.word}-${index}`} className={`token token-${token.language}`} title={`${LANG_NAMES[token.language] || token.language}: ${Math.round(token.confidence * 100)}%`}>
                  {token.word}
                </span>
              ))}
            </div>
            <div className="legend">
              {Object.entries(LANG_NAMES).map(([code, name]) => <span key={code}><i style={{ background: LANG_COLORS[code] }} />{name}</span>)}
            </div>
            <p className="model-note">Prediction source: <b>{result.prediction_source}</b></p>
          </div>
          <div className="card chart-card">
            <h3>Language distribution</h3>
            {chartData.length ? (
              <ResponsiveContainer width="100%" height={180}>
                <PieChart>
                  <Pie data={chartData} dataKey="value" nameKey="name" innerRadius={48} outerRadius={72} paddingAngle={3}>
                    {chartData.map((entry) => <Cell key={entry.name} fill={LANG_COLORS[result.detected_languages.find((code) => LANG_NAMES[code] === entry.name)] || '#64748b'} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : <p>Only non-language tokens detected.</p>}
          </div>
        </div>
      )}
    </section>
  )
}

function HistoryPage() {
  const [history, setHistory] = useState([])
  const [search, setSearch] = useState('')
  const [error, setError] = useState('')

  async function load() {
    try { setHistory(await getHistory()) } catch { setError('Could not load translation history.') }
  }
  useEffect(() => { load() }, [])

  const visible = history.filter((item) => `${item.original_text} ${item.translated_text}`.toLowerCase().includes(search.toLowerCase()))
  return (
    <section className="page">
      <div className="page-heading"><div><span className="eyebrow">Saved translations</span><h1>History</h1></div>
        {history.length > 0 && <button className="danger-button" onClick={async () => { if (window.confirm('Clear all translation history?')) { await clearHistory(); load() } }}><Trash2 size={16} /> Clear history</button>}
      </div>
      {error && <div className="alert">{error}</div>}
      <div className="search-box"><Search size={18} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search translations..." /></div>
      <div className="history-list">
        {visible.map((item) => (
          <article className="history-item" key={item.id}>
            <div><span className="history-language">{item.detected_languages.map((code) => LANG_NAMES[code] || code).join(' + ') || 'Other'} → {LANG_NAMES[item.target_language]}</span><p>{item.original_text}</p><strong>{item.translated_text}</strong></div>
            <div className="history-actions">
              <span>{new Date(item.created_at).toLocaleString()}</span>
              <button onClick={() => navigator.clipboard.writeText(item.translated_text)} aria-label="Copy translation"><Copy size={16} /></button>
              <button onClick={async () => { await deleteHistoryEntry(item.id); load() }} aria-label="Delete history entry"><Trash2 size={16} /></button>
            </div>
          </article>
        ))}
        {!visible.length && <div className="empty-state"><Clock3 /><h3>No translations found</h3><p>New translations you create will appear here.</p></div>}
      </div>
    </section>
  )
}

function AnalyticsPage() {
  const [analytics, setAnalytics] = useState(null)
  const [models, setModels] = useState(null)
  useEffect(() => {
    getAnalytics().then(setAnalytics).catch(() => setAnalytics({ status: 'not_evaluated' }))
    getModels().then(setModels).catch(() => setModels(null))
  }, [])
  const metrics = analytics?.language_identification
  return (
    <section className="page">
      <div className="page-heading"><div><span className="eyebrow">Measured system performance</span><h1>Analytics & Evaluation</h1></div></div>
      {metrics ? (
        <>
          <div className="metric-grid">
            {[['Accuracy', metrics.accuracy], ['Macro precision', metrics.macro_precision], ['Macro recall', metrics.macro_recall], ['Macro F1', metrics.macro_f1]].map(([label, value]) =>
              <div className="metric-card" key={label}><span>{label}</span><strong>{(value * 100).toFixed(1)}%</strong></div>)}
          </div>
          <div className="card"><h3>Per-language F1</h3>{Object.entries(metrics.per_language).map(([label, value]) => <div className="metric-row" key={label}><span>{LANG_NAMES[label] || label}</span><div><i style={{ width: `${value.f1 * 100}%` }} /></div><b>{(value.f1 * 100).toFixed(1)}%</b></div>)}</div>
          <p className="warning">{metrics.data_leakage_note}</p>
        </>
      ) : <div className="card empty-evaluation"><BarChart3 /><h3>Not evaluated yet</h3><p>Run the ML training and evaluation scripts to generate real metrics.</p></div>}
      {models && <div className="card model-status"><h3>Model status</h3><p>Language detector: <b>{models.language_detector.source}</b></p><p>Translation provider: <b>{models.translation.provider}</b> ({models.translation.configured ? 'configured' : 'API key missing'})</p></div>}
    </section>
  )
}

function AboutPage() {
  return (
    <section className="page about-page">
      <div className="page-heading"><div><span className="eyebrow">Academic AI project</span><h1>About CodeSwitch AI</h1></div></div>
      <div className="about-grid">
        <article className="card"><h2>Problem</h2><p>Basic translation systems often treat a mixed-language sentence as an unknown monolingual input. CodeSwitch AI analyzes individual words while still translating the complete sentence with contextual meaning.</p></article>
        <article className="card"><h2>Pipeline</h2><ol><li>Unicode normalization</li><li>Word and punctuation tokenization</li><li>Word-level language identification</li><li>Code-switch analysis</li><li>Context-aware translation</li><li>Validated API response</li></ol></article>
        <article className="card architecture"><h2>Architecture</h2><div><span>React UI</span><b>→</b><span>FastAPI</span><b>→</b><span>NLP pipeline</span><b>→</b><span>Gemini</span></div></article>
        <article className="card"><h2>Contribution</h2><p>The project combines an independently trained character n-gram language classifier with contextual provider translation. The identification metadata is supplied alongside the original sentence rather than translating words separately.</p></article>
        <article className="card"><h2>Privacy</h2><p>Translation text and language metadata are sent to Google Gemini to produce translations. In the hosted demo, history is saved only in this browser and is not shared with other visitors. Avoid submitting passwords, personal identifiers, or other sensitive information.</p></article>
      </div>
    </section>
  )
}

export default App
