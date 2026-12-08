import { useEffect, useState } from 'react'
import { Workflow, Copy, RefreshCw } from 'lucide-react'
import mermaid from 'mermaid'

import { ateneaAPI } from '../services/api'

mermaid.initialize({
  startOnLoad: false,
  theme: 'dark',
  securityLevel: 'strict',
  flowchart: {
    useMaxWidth: true,
    htmlLabels: false
  }
})

export default function ArchitecturePage() {

  const [source, setSource] = useState('')
  const [svg, setSvg] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState(false)

  const loadGraph = async () => {

    setLoading(true)
    setError('')
    setCopied(false)

    try {

      const data = await ateneaAPI.graph()

      const graphSource = typeof data === 'string'
        ? data
        : data.mermaid ?? data.graph

      if (typeof graphSource !== 'string') {
        throw new Error('El backend no devolvió un grafo válido.')
      }

      setSource(graphSource)

      const result = await mermaid.render(
        `graph-${crypto.randomUUID()}`,
        graphSource
      )

      setSvg(result.svg)

    } catch (err: unknown) {

      setError(
        err instanceof Error
          ? err.message
          : 'No fue posible visualizar el grafo.'
      )

    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadGraph()
  }, [])

  const copySource = async () => {
    try {
      await navigator.clipboard.writeText(source)
      setCopied(true)
    } catch {
      setError('No fue posible copiar el código.')
    }
  }

  return (
    <main className="flex-1 overflow-y-auto p-6">

      <div className="flex justify-between items-center mb-6">

        <div>
          <h1 className="text-2xl font-bold flex items-center gap-3">
            <Workflow className="text-indigo-400" />
            Arquitectura del agente
          </h1>

          <p className="text-slate-400 mt-2">
            Grafo generado directamente por LangGraph.
          </p>
        </div>

        <button
          onClick={loadGraph}
          disabled={loading}
          className="bg-slate-800 rounded-lg px-4 py-3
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

      <div className="bg-slate-900 border border-slate-800
                      rounded-xl p-6 overflow-auto">

        {loading && <p>Generando visualización...</p>}

        {svg && (
          <img
            src={`data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`}
            alt="Grafo de ejecución de ATENEA"
            className="mx-auto w-full max-w-5xl"
          />
        )}

      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-4 mt-6">

        {[
          {
            title: 'Pipeline RAG',
            text: 'Recuperación BM25, validación documental y generación respaldada por evidencia.'
          },
          {
            title: 'Workflow híbrido',
            text: 'Enrutamiento mediante reglas y clasificación asistida por el modelo.'
          },
          {
            title: 'Control humano',
            text: 'Interrupción del grafo antes de ejecutar acciones sensibles.'
          }
        ].map(item => (

          <div
            key={item.title}
            className="bg-slate-900 border border-slate-800
                       rounded-xl p-5"
          >

            <h3 className="font-semibold text-indigo-300">
              {item.title}
            </h3>

            <p className="text-sm text-slate-400 mt-3">
              {item.text}
            </p>

          </div>

        ))}

      </div>

      <section className="bg-slate-900 border border-slate-800
                          rounded-xl p-5 mt-6">

        <div className="flex justify-between items-center mb-4">

          <h2 className="font-semibold">Código Mermaid</h2>

          <button
            onClick={copySource}
            disabled={!source}
            className="flex items-center gap-2 text-indigo-400"
          >
            <Copy size={16} />
            {copied ? 'Copiado' : 'Copiar'}
          </button>

        </div>

        <pre className="bg-slate-950 rounded-lg p-4
                        overflow-x-auto text-xs text-slate-300">
          {source}
        </pre>

      </section>

    </main>
  )
}