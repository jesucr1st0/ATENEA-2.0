import { useEffect, useState } from 'react'
import { Database, Search, FileText, LoaderCircle } from 'lucide-react'

import { ateneaAPI } from '../services/api'

import type {
  Document,
  RetrievalResult
} from '../types/agent'

const statusColors: Record<string, string> = {
  vigente: 'bg-emerald-500/10 text-emerald-400',
  historico: 'bg-amber-500/10 text-amber-400',
  no_verificado: 'bg-red-500/10 text-red-400',
  intervenido: 'bg-red-500/10 text-red-400'
}

export default function KnowledgePage() {

  const [documents, setDocuments] = useState<Document[]>([])
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('todos')
  const [query, setQuery] = useState('')

  const [results, setResults] =
    useState<RetrievalResult[]>([])

  const [searched, setSearched] = useState(false)
  const [loading, setLoading] = useState(true)
  const [searching, setSearching] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    ateneaAPI.documents()
      .then(data => setDocuments(data.documents))
      .catch(() => setError('No se pudieron cargar los documentos.'))
      .finally(() => setLoading(false))
  }, [])

  const filtered = documents.filter(doc => {

    const text = `${doc.id} ${doc.titulo} ${doc.contenido}`
      .toLowerCase()

    return text.includes(search.toLowerCase()) &&
      (status === 'todos' || doc.estado === status)
  })

  const stats = [
    {
      label: 'Documentos',
      value: documents.length,
      color: 'text-white'
    },
    {
      label: 'Vigentes',
      value: documents.filter(d => d.estado === 'vigente').length,
      color: 'text-emerald-400'
    },
    {
      label: 'Históricos',
      value: documents.filter(d => d.estado === 'historico').length,
      color: 'text-amber-400'
    },
    {
      label: 'Restringidos',
      value: documents.filter(d =>
        ['no_verificado', 'intervenido'].includes(d.estado)
      ).length,
      color: 'text-red-400'
    }
  ]

  const runSearch = async () => {

    if (!query.trim() || searching) return

    setSearching(true)
    setError('')
    setSearched(false)

    try {
      const data = await ateneaAPI.searchDocuments(query.trim())
      setResults(data.results)
      setSearched(true)
    } catch {
      setError('No fue posible ejecutar la búsqueda.')
    } finally {
      setSearching(false)
    }
  }

  return (
    <main className="flex-1 overflow-y-auto p-6">

      <div className="flex items-center gap-3 mb-2">
        <Database className="text-indigo-400" size={28} />
        <h1 className="text-2xl font-bold">
          Base de conocimiento
        </h1>
      </div>

      <p className="text-slate-400 mb-6">
        Repositorio documental del instituto ficticio Horizonte.
      </p>

      {error && (
        <p className="text-red-400 mb-4">{error}</p>
      )}

      {loading && <p>Cargando documentos...</p>}

      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">

        {stats.map(item => (
          <div
            key={item.label}
            className="bg-slate-900 border border-slate-800
                       rounded-xl p-5"
          >
            <p className="text-sm text-slate-400">
              {item.label}
            </p>
            <p className={`text-3xl font-bold mt-2 ${item.color}`}>
              {item.value}
            </p>
          </div>
        ))}

      </div>

      <section className="mt-6 bg-slate-900 border
                          border-slate-800 rounded-xl p-5">

        <h2 className="font-semibold mb-2">
          Laboratorio de recuperación BM25
        </h2>

        <p className="text-sm text-slate-400 mb-4">
          Comprueba qué documentos recupera el agente y cuáles descarta.
        </p>

        <div className="flex gap-3">

          <input
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Ejemplo: plazo de homologación"
            maxLength={2000}
            className="flex-1 min-w-0 bg-slate-800
                       rounded-lg px-4 py-3 outline-none"
            onKeyDown={e => {
              if (e.key === 'Enter') void runSearch()
            }}
          />

          <button
            onClick={runSearch}
            disabled={searching || !query.trim()}
            className="bg-indigo-600 rounded-lg px-5
                       flex items-center gap-2"
          >
            {searching
              ? <LoaderCircle className="animate-spin" size={18} />
              : <Search size={18} />
            }
            Buscar
          </button>

        </div>

        <div className="space-y-3 mt-4">

          {searched && results.length === 0 && (
            <p className="text-slate-400 text-sm">
              No se encontraron documentos relevantes.
            </p>
          )}

          {results.map(item => (
            <div
              key={item.document.id}
              className="bg-slate-800 rounded-lg p-4"
            >

              <div className="flex justify-between gap-3">
                <p className="font-medium">
                  {item.document.id} — {item.document.titulo}
                </p>

                <span className={
                  item.accepted
                    ? 'text-emerald-400'
                    : 'text-red-400'
                }>
                  {item.accepted ? 'Aceptado' : 'Descartado'}
                </span>
              </div>

              <p className="text-sm text-slate-400 mt-2">
                BM25: {item.score.toFixed(4)} · {item.reason}
              </p>

            </div>
          ))}

        </div>

      </section>

      <div className="flex gap-3 my-6">

        <input
          value={search}
          onChange={e => setSearch(e.target.value)}
          placeholder="Filtrar repositorio..."
          className="flex-1 min-w-0 bg-slate-900 border
                     border-slate-800 rounded-lg px-4 py-3"
        />

        <select
          value={status}
          onChange={e => setStatus(e.target.value)}
          className="bg-slate-900 border border-slate-800
                     rounded-lg px-4"
        >
          <option value="todos">Todos los estados</option>
          <option value="vigente">Vigentes</option>
          <option value="historico">Históricos</option>
          <option value="no_verificado">No verificados</option>
          <option value="intervenido">Intervenidos</option>
        </select>

      </div>

      <div className="space-y-3">

        {!loading && filtered.length === 0 && (
          <p className="text-slate-400">
            No hay documentos que coincidan con el filtro.
          </p>
        )}

        {filtered.map(doc => (

          <details
            key={doc.id}
            className="bg-slate-900 border border-slate-800
                       rounded-xl p-5"
          >

            <summary className="cursor-pointer">

              <div className="inline-flex items-center gap-3">
                <FileText size={20} className="text-indigo-400" />
                <span className="font-medium">
                  {doc.id} — {doc.titulo}
                </span>
              </div>

              <span className={`ml-3 text-xs px-2 py-1
                                rounded ${statusColors[doc.estado] ?? ''}`}>
                {doc.estado}
              </span>

            </summary>

            <p className="text-xs text-slate-500 mt-3">
              Categoría: {doc.categoria} · Fecha: {doc.fecha}
            </p>

            <p className="text-sm text-slate-300 mt-4 leading-relaxed">
              {doc.contenido}
            </p>

          </details>

        ))}

      </div>

    </main>
  )
}