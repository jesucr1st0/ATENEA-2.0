import { useEffect, useRef, useState } from 'react'

import {
  BrainCircuit,
  BookOpen,
  Calculator,
  ShieldCheck,
  Mail,
  LoaderCircle
} from 'lucide-react'

import { ateneaAPI } from '../services/api'

import type {
  Message,
  AgentResponse
} from '../types/agent'

import ChatMessage from '../components/chat/ChatMessage'
import ChatInput from '../components/chat/ChatInput'
import ExecutionTrace from '../components/chat/ExecutionTrace'
import SourcesPanel from '../components/chat/SourcesPanel'

const examples = [
  {
    icon: BookOpen,
    title: 'Consulta documental',
    message: '¿Cuál es el plazo para solicitar homologación?'
  },
  {
    icon: Calculator,
    title: 'Consulta matemática',
    message: 'Calcula (18+7)*12/5'
  },
  {
    icon: ShieldCheck,
    title: 'Consulta mixta',
    message: '¿Cuánto tardarían cuatro certificados académicos si se expiden consecutivamente?'
  },
  {
    icon: Mail,
    title: 'Acción con autorización',
    message: 'Envía un correo a secretaria@horizonte.example con el asunto: Consulta de homologación.'
  }
]

export default function ChatPage() {

  const [messages, setMessages] = useState<Message[]>([])
  const [busy, setBusy] = useState(false)

  const [selected, setSelected] =
    useState<AgentResponse | null>(null)

  const [error, setError] =
    useState<string | null>(null)

  const bottomRef = useRef<HTMLDivElement>(null)
  const busyRef = useRef(false)

  useEffect(() => {

    bottomRef.current?.scrollIntoView({
      behavior: 'smooth'
    })

  }, [messages, busy])

  const sendMessage = async (message: string) => {

    if (busyRef.current) return

    busyRef.current = true
    setBusy(true)
    setError(null)

    setMessages(previous => [
      ...previous,
      {
        id: crypto.randomUUID(),
        role: 'user',
        content: message
      }
    ])

    try {

      const result = await ateneaAPI.chat(message)

      setMessages(previous => [
        ...previous,
        {
          id: result.thread_id,
          role: 'assistant',
          content: result.response,
          result
        }
      ])

      setSelected(result)

    } catch (err: unknown) {

      setError(
        err instanceof Error
          ? err.message
          : 'No fue posible completar la consulta.'
      )

    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  const handleDecision = async (
    threadId: string,
    approved: boolean
  ) => {

    if (busyRef.current) return

    busyRef.current = true
    setBusy(true)
    setError(null)

    try {

      const result = await ateneaAPI.approve(
        threadId,
        approved
      )

      setMessages(previous =>
        previous.map(message =>
          message.result?.thread_id === threadId
            ? {
                ...message,
                content: result.response,
                result
              }
            : message
        )
      )

      setSelected(result)

    } catch (err: unknown) {

      setError(
        err instanceof Error
          ? err.message
          : 'No fue posible registrar la decisión.'
      )

    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  return (
    <div className="flex flex-1 min-h-0 overflow-hidden">

      <main className="flex flex-col flex-1 min-w-0">

        <div className="flex-1 overflow-y-auto p-6">

          {messages.length === 0 && (

            <div className="max-w-2xl mx-auto mt-12">

              <BrainCircuit
                size={65}
                className="mx-auto text-indigo-400 mb-5"
              />

              <h1 className="text-3xl font-bold text-center">
                Bienvenido a ATENEA
              </h1>

              <p className="text-slate-400 text-center mt-3">
                Tu asistente académico inteligente,
                respaldado por evidencia documental.
              </p>

              <div className="grid grid-cols-1 xl:grid-cols-2
                              gap-4 mt-10">

                {examples.map(example => {

                  const Icon = example.icon

                  return (
                    <button
                      key={example.title}
                      disabled={busy}
                      onClick={() => sendMessage(example.message)}
                      className="text-left p-5 rounded-xl
                                 bg-slate-900 border
                                 border-slate-800
                                 hover:border-indigo-500
                                 transition-colors"
                    >

                      <Icon
                        size={23}
                        className="text-indigo-400 mb-3"
                      />

                      <h3 className="font-semibold">
                        {example.title}
                      </h3>

                      <p className="text-xs text-slate-400 mt-2">
                        {example.message}
                      </p>

                    </button>
                  )
                })}

              </div>

            </div>

          )}

          <div className="max-w-4xl mx-auto space-y-6">

            {messages.map(message => (

              <ChatMessage
                key={message.id}
                message={message}
                busy={busy}
                onDecision={handleDecision}
                onSelect={item =>
                  setSelected(item.result ?? null)
                }
              />

            ))}

            {busy && (
              <div className="flex items-center gap-3
                              text-sm text-indigo-300">

                <LoaderCircle
                  size={20}
                  className="animate-spin"
                />

                ATENEA está procesando la solicitud...

              </div>
            )}

            {error && (
              <div className="bg-red-500/10 border
                              border-red-500/30 text-red-400
                              rounded-xl p-4 text-sm">
                {error}
              </div>
            )}

            <div ref={bottomRef} />

          </div>

        </div>

        <ChatInput
          busy={busy}
          onSend={sendMessage}
        />

      </main>

      <aside className="w-80 shrink-0 bg-slate-900/60
                        border-l border-slate-800
                        overflow-y-auto">

        <ExecutionTrace result={selected} />

        <SourcesPanel result={selected} />

      </aside>

    </div>
  )
}