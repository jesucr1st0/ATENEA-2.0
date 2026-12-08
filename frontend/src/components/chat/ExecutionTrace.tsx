import {
  Workflow,
  CheckCircle2,
  Clock,
  Wrench,
  Cpu
} from 'lucide-react'

import type { AgentResponse } from '../../types/agent'

interface Props {
  result: AgentResponse | null
}

const nodeNames: Record<string, string> = {
  classify: 'Clasificación',
  retrieval: 'Recuperación documental',
  validation: 'Validación de documentos',
  generation: 'Generación de respuesta',
  document_search: 'Búsqueda documental',
  extract_value: 'Extracción de información',
  calculator: 'Calculadora',
  prepare_email: 'Preparación del correo',
  approval: 'Decisión humana',
  email_draft: 'Generación del borrador',
  security: 'Control de seguridad',
  abstention: 'Abstención',
  finish: 'Finalización'
}

export default function ExecutionTrace({ result }: Props) {

  return (
    <section className="p-4">

      <h3 className="flex items-center gap-2
                     font-semibold mb-5">

        <Workflow size={19} className="text-indigo-400" />
        Traza de ejecución

      </h3>

      {!result && (
        <p className="text-sm text-slate-500">
          Realiza una consulta para visualizar su trayectoria.
        </p>
      )}

      {result && (
        <>
          <div className="rounded-xl bg-slate-800/60
                          p-3 mb-5 text-xs space-y-2">

            <div className="flex justify-between">
              <span className="text-slate-400">Intención</span>
              <span>{result.intent}</span>
            </div>

            <div className="flex justify-between">
              <span className="text-slate-400">Enrutamiento</span>
              <span>{result.routing_method}</span>
            </div>

            <div className="flex justify-between">
              <span className="text-slate-400">Estado</span>
              <span className="text-indigo-300">
                {result.status}
              </span>
            </div>

          </div>

          <div className="space-y-4">

            {result.trace.map((event, index) => (

              <div key={index} className="flex gap-3">

                <CheckCircle2
                  size={17}
                  className="text-emerald-400 shrink-0 mt-1"
                />

                <div>
                  <p className="text-sm font-medium">
                    {nodeNames[event.node] ?? event.node}
                  </p>

                  <p className="text-xs text-slate-400 mt-1">
                    {event.detail}
                  </p>
                </div>

              </div>

            ))}

          </div>

          {result.status === 'awaiting_approval' && (
            <div className="flex items-center gap-2
                            mt-4 text-amber-400 text-sm">
              <Clock size={17} />
              Esperando decisión humana
            </div>
          )}

          <div className="border-t border-slate-800 mt-6 pt-4">

            <h4 className="flex items-center gap-2
                           text-sm font-semibold mb-3">

              <Wrench size={16} />
              Herramientas utilizadas

            </h4>

            <div className="flex flex-wrap gap-2">

              {result.tools_used.map((tool, index) => (
                <span
                  key={index}
                  className="text-xs bg-indigo-500/10
                             text-indigo-300 px-2 py-1 rounded"
                >
                  {tool}
                </span>
              ))}

              {result.tools_used.length === 0 && (
                <span className="text-xs text-slate-500">
                  Ninguna
                </span>
              )}

            </div>

          </div>

          <div className="border-t border-slate-800 mt-5 pt-4">

            <h4 className="flex items-center gap-2
                           text-sm font-semibold mb-3">

              <Cpu size={16} />
              Métricas

            </h4>

            <div className="space-y-2 text-xs">

              <p>
                Tiempo: {result.elapsed_seconds.toFixed(2)} s
              </p>

              <p>
                Tokens de entrada:
                {' '}{result.metrics.input_tokens ?? 'N/A'}
              </p>

              <p>
                Tokens de salida:
                {' '}{result.metrics.output_tokens ?? 'N/A'}
              </p>

              <p>
                Velocidad:
                {' '}{result.metrics.tokens_per_second ?? 'N/A'} tok/s
              </p>

            </div>

          </div>

        </>
      )}

    </section>
  )
}