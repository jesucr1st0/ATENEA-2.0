import { ShieldAlert, Check, X } from 'lucide-react'

import type { AgentResponse } from '../../types/agent'

interface Props {
  result: AgentResponse
  busy: boolean
  onDecision: (threadId: string, approved: boolean) => void
}

export default function ApprovalCard({
  result,
  busy,
  onDecision
}: Props) {

  const request = result.approval_request

  if (!request || result.status !== 'awaiting_approval') {
    return null
  }

  return (
    <div className="mt-4 rounded-xl border
                    border-amber-500/40 bg-amber-500/5 p-4">

      <div className="flex items-center gap-2
                      text-amber-400 font-semibold">

        <ShieldAlert size={21} />
        Autorización requerida

      </div>

      <p className="text-sm text-slate-300 mt-3">
        {request.message}
      </p>

      <div className="bg-slate-950/60 rounded-lg
                      p-4 mt-4 space-y-3 text-sm">

        <div>
          <span className="text-slate-500">
            Destinatario:
          </span>

          <p>{request.arguments.recipient}</p>
        </div>

        <div>
          <span className="text-slate-500">
            Asunto:
          </span>

          <p>{request.arguments.subject}</p>
        </div>

        <div>
          <span className="text-slate-500">
            Borrador:
          </span>

          <p className="whitespace-pre-wrap mt-1">
            {request.arguments.body}
          </p>
        </div>

      </div>

      <div className="flex gap-3 mt-4">

        <button
          disabled={busy}
          onClick={() => onDecision(result.thread_id, true)}
          className="flex-1 flex justify-center items-center
                     gap-2 bg-emerald-700 hover:bg-emerald-600
                     rounded-lg py-2.5"
        >
          <Check size={17} />
          Aprobar
        </button>

        <button
          disabled={busy}
          onClick={() => onDecision(result.thread_id, false)}
          className="flex-1 flex justify-center items-center
                     gap-2 bg-red-800 hover:bg-red-700
                     rounded-lg py-2.5"
        >
          <X size={17} />
          Denegar
        </button>

      </div>

      <p className="text-xs text-slate-500 mt-3">
        Acción simulada. No se enviará ningún correo real.
      </p>

    </div>
  )
}