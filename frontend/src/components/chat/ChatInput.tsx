import { useState } from 'react'
import { Send, LoaderCircle } from 'lucide-react'

interface Props {
  busy: boolean
  onSend: (message: string) => void
}

export default function ChatInput({ busy, onSend }: Props) {

  const [message, setMessage] = useState('')

  const submit = () => {

    if (!message.trim() || busy) return

    onSend(message.trim())
    setMessage('')
  }

  return (
    <div className="p-4 border-t border-slate-800">

      <div className="flex items-end gap-3
                      bg-slate-800 border border-slate-700
                      rounded-xl p-3">

        <textarea
          value={message}
          onChange={event => setMessage(event.target.value)}
          placeholder="Escribe tu consulta académica..."
          rows={2}
          maxLength={2000}
          disabled={busy}
          className="flex-1 bg-transparent resize-none
                     outline-none text-sm p-2
                     placeholder:text-slate-500"
          onKeyDown={event => {

            if (event.key === 'Enter' && !event.shiftKey) {
              event.preventDefault()
              submit()
            }

          }}
        />

        <button
          disabled={busy || !message.trim()}
          onClick={submit}
          className="bg-indigo-600 hover:bg-indigo-500
                     rounded-lg p-3"
        >

          {busy
            ? <LoaderCircle size={20} className="animate-spin" />
            : <Send size={20} />
          }

        </button>

      </div>

      <p className="text-center text-xs text-slate-500 mt-3">
        ATENEA puede cometer errores. Verifica las fuentes institucionales.
      </p>

    </div>
  )
}