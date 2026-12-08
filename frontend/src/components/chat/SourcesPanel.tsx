import { BookOpen, FileText } from 'lucide-react'
import type { AgentResponse } from '../../types/agent'

interface Props {
  result: AgentResponse | null
}

export default function SourcesPanel({ result }: Props) {

  return (
    <section className="p-4 border-t border-slate-800">

      <h3 className="flex items-center gap-2
                     font-semibold mb-4">

        <BookOpen size={18} className="text-indigo-400" />
        Fuentes documentales

      </h3>

      {!result?.sources.length && (
        <p className="text-xs text-slate-500">
          No hay fuentes asociadas a esta ejecución.
        </p>
      )}

      <div className="space-y-3">

        {result?.sources.map(source => (

          <details
            key={source.id}
            className="rounded-lg border border-emerald-500/20
                       bg-emerald-500/5 p-3"
          >

            <summary className="cursor-pointer text-sm">

              <span className="text-emerald-400 font-semibold">
                {source.id}
              </span>

              <p className="mt-1 text-slate-300">
                {source.titulo}
              </p>

            </summary>

            <p className="mt-3 text-xs text-slate-400
                          leading-relaxed">

              {source.contenido}

            </p>

          </details>

        ))}

      </div>

      {!!result?.retrieval.some(item => !item.accepted) && (

        <div className="mt-5">

          <h4 className="text-xs text-slate-400 mb-3">
            Documentos descartados
          </h4>

          {result.retrieval
            .filter(item => !item.accepted)
            .map(item => (

              <div
                key={item.document.id}
                className="bg-red-500/5 border
                           border-red-500/20 rounded-lg
                           p-3 mb-2 text-xs"
              >

                <div className="flex gap-2 text-red-400">
                  <FileText size={14} />
                  {item.document.id}
                </div>

                <p className="mt-1">
                  {item.document.titulo}
                </p>

                <p className="mt-2 text-slate-500">
                  {item.reason}
                </p>

              </div>

            ))}

        </div>

      )}

    </section>
  )
}