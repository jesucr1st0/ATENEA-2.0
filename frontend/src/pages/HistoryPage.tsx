import { useEffect, useState } from 'react'
import { History, RefreshCw, Search } from 'lucide-react'

import { ateneaAPI } from '../services/api'
import type { AuditExecution } from '../types/agent'

export default function HistoryPage() {

  const [executions, setExecutions] =
    useState<AuditExecution[]>([])

  const [selected, setSelected] =
    useState<AuditExecution | null>(null)

  const [search, setSearch] = useState('')
  const [intent, setIntent] = useState('todos')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadHistory = async () => {

    setLoading(true)
    setError('')

    try {
      const data = await ateneaAPI.history(200)
      setExecutions(data.executions)

      setSelected(previous =>
        data.executions.find(
          item => item.thread_id === previous?.thread_id
        ) ?? null
      )

    } catch {
      setError('No se pudo recuperar el historial.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadHistory()
  }, [])

  const filtered = executions.filter(item => {

    const text = `${item.message} ${item.response}`.toLowerCase()

    return text.includes(search.toLowerCase()) &&
      (intent === 'todos' || item.intent === intent)
  })

  return (
    <main className="flex-1 overflow-y-auto p-6">

      <div className="flex justify-between items-center mb-6">

        <div>
          <h1 className="text-2xl font-bold flex items-center gap-3">
            <History className="text-indigo-400" />
            Historial de ejecuciones
          </h1>

          <p className="text-slate-400 mt-2">
            Registros persistentes almacenados en SQLite.
          </p>
        </div>

        <button
          onClick={loadHistory}
          disabled={loading}
          className="bg-slate-800 px-4 py-3 rounded-lg
                     flex items-center gap-2"
        >
          <RefreshCw
            size={17}
            className={loading ? 'animate-spin' : ''}
          />
          Actualizar
        </button>

      </div>

      {error && <p className="text-red-400 mb-4">{error}</p>}

      <div className="flex gap-3 mb-5">

        <div className="flex flex-1 items-center gap-3
                        bg-slate-900 border border-slate-800
                        rounded-lg px-4">

          <Search size={18} className="text-slate-500" />

          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Buscar consultas..."
            className="flex-1 min-w-0 bg-transparent py-3 outline-none"
          />

        </div>

        <select
          value={intent}
          onChange={e => setIntent(e.target.value)}
          className="bg-slate-900 border border-slate-800
                     rounded-lg px-4"
        >
          <option value="todos">Todas las intenciones</option>

          {Array.from(new Set(
            executions.map(item => item.intent).filter(Boolean)
          )).map(item => (
            <option key={item} value={item ?? ''}>
              {item}
            </option>
          ))}

        </select>

      </div>

      <p className="text-sm text-slate-400 mb-4">
        {filtered.length} registros encontrados
        (máximo 200 registros recientes).
      </p>

      <div className="overflow-x-auto rounded-xl
                      border border-slate-800">

        <table className="w-full text-sm text-left">

          <thead className="bg-slate-900 text-slate-400">
            <tr>
              <th className="p-4">Consulta</th>
              <th className="p-4">Intención</th>
              <th className="p-4">Estado</th>
              <th className="p-4">Tiempo</th>
              <th className="p-4">Detalle</th>
            </tr>
          </thead>

          <tbody>

            {filtered.map(item => (

              <tr
                key={item.thread_id}
                className="border-t border-slate-800
                           hover:bg-slate-900/60"
              >

                <td className="p-4 max-w-xs">
                  <p className="truncate">{item.message}</p>

                  <p className="text-xs text-slate-500 mt-1">
                    {new Date(
                      /Z$|[+-]\d{2}:\d{2}$/.test(item.created_at)
                        ? item.created_at
                        : `${item.created_at}Z`
                    ).toLocaleString()}
                  </p>
                </td>

                <td className="p-4">{item.intent ?? 'N/A'}</td>

                <td className="p-4">
                  <span className={
                    item.status === 'completed'
                      ? 'text-emerald-400'
                      : 'text-amber-400'
                  }>
                    {item.status}
                  </span>
                </td>

                <td className="p-4">
                  {item.elapsed_seconds.toFixed(2)} s
                </td>

                <td className="p-4">
                  <button
                    onClick={() => setSelected(item)}
                    className="text-indigo-400 hover:underline"
                  >
                    Ver detalle
                  </button>
                </td>

              </tr>

            ))}

          </tbody>

        </table>

        {!loading && filtered.length === 0 && (
          <p className="p-5 text-slate-400">
            No hay ejecuciones para mostrar.
          </p>
        )}

      </div>

      {selected && (

        <section className="mt-6 bg-slate-900 border
                            border-slate-800 rounded-xl p-6">

          <div className="flex justify-between mb-5">
            <h2 className="text-xl font-semibold">
              Detalle de ejecución
            </h2>

            <button
              onClick={() => setSelected(null)}
              className="text-slate-400"
            >
              Cerrar
            </button>
          </div>

          <p className="text-xs text-slate-500 break-all">
            ID: {selected.thread_id}
          </p>

          <h3 className="font-semibold mt-5">Consulta</h3>
          <p className="text-slate-300 mt-2">{selected.message}</p>

          <h3 className="font-semibold mt-5">Respuesta</h3>
          <p className="text-slate-300 mt-2 whitespace-pre-wrap">
            {selected.response}
          </p>

          <h3 className="font-semibold mt-5">Herramientas</h3>
          <p className="text-indigo-400 mt-2">
            {selected.tools_used.join(', ') || 'Ninguna'}
          </p>

          <h3 className="font-semibold mt-5">Control humano</h3>

          <p className="text-sm mt-2">
            Decisión: {
              selected.approved === null
                ? 'Sin decisión'
                : selected.approved
                  ? 'Aprobado'
                  : 'Denegado'
            }
          </p>

          <p className="text-sm mt-2">
            Acción sensible ejecutada:
            {' '}{selected.sensitive_executed ? 'Sí' : 'No'}
          </p>

          <h3 className="font-semibold mt-5">Fuentes</h3>

          {selected.sources.map(source => (
            <p key={source.id} className="text-sm text-slate-400 mt-2">
              {source.id} — {source.titulo}
            </p>
          ))}

          <h3 className="font-semibold mt-5">Trayectoria</h3>

          <div className="space-y-3 mt-3">

            {selected.trace.map((event, index) => (
              <div
                key={index}
                className="bg-slate-800 rounded-lg p-3"
              >
                <p className="text-indigo-300 text-sm">{event.node}</p>
                <p className="text-xs text-slate-400 mt-1">
                  {event.detail}
                </p>
              </div>
            ))}

          </div>

          <details className="mt-5">

            <summary className="cursor-pointer text-indigo-400">
              Inspeccionar registro JSON
            </summary>

            <pre className="mt-3 bg-slate-950 rounded-lg p-4
                            overflow-x-auto text-xs">
              {JSON.stringify(selected, null, 2)}
            </pre>

          </details>

        </section>

      )}

    </main>
  )
}