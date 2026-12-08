import { Bot, UserRound, Clock } from 'lucide-react'
import ReactMarkdown from 'react-markdown'

import type { Message } from '../../types/agent'
import ApprovalCard from './ApprovalCard'

interface Props {
  message: Message
  busy: boolean
  onDecision: (threadId: string, approved: boolean) => void
  onSelect: (message: Message) => void
}

export default function ChatMessage({
  message,
  busy,
  onDecision,
  onSelect
}: Props) {

  const isUser = message.role === 'user'

  return (
    <div className={`flex gap-3 ${
      isUser ? 'justify-end' : 'justify-start'
    }`}>

      {!isUser && (
        <div className="w-10 h-10 shrink-0 rounded-xl
                        bg-indigo-600 flex items-center
                        justify-center">
          <Bot size={21} />
        </div>
      )}

      <div className={`max-w-[85%] rounded-2xl p-4 ${
        isUser
          ? 'bg-indigo-600/25 text-indigo-100'
          : 'bg-slate-800 border border-slate-700'
      }`}>

        <div className="text-sm leading-relaxed
                        whitespace-pre-wrap break-words">

          <ReactMarkdown>
            {message.content}
          </ReactMarkdown>

        </div>

        {message.result && (
          <>
            <div className="flex flex-wrap gap-2 mt-4
                            text-xs text-slate-400">

              <span className="flex items-center gap-1">
                <Clock size={13} />
                {message.result.elapsed_seconds.toFixed(2)} s
              </span>

              <span>·</span>

              <span>{message.result.intent}</span>

              <button
                onClick={() => onSelect(message)}
                className="text-indigo-400 hover:underline"
              >
                Ver ejecución
              </button>

            </div>

            <ApprovalCard
              result={message.result}
              busy={busy}
              onDecision={onDecision}
            />

          </>
        )}

      </div>

      {isUser && (
        <div className="w-10 h-10 shrink-0 rounded-xl
                        bg-slate-700 flex items-center
                        justify-center">

          <UserRound size={20} />

        </div>
      )}

    </div>
  )
}