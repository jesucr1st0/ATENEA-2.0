import { useEffect, useState } from 'react'
import { Cpu, Activity } from 'lucide-react'

import { ateneaAPI } from '../../services/api'
import type { HealthResponse } from '../../services/api'

export default function Header() {

  const [health, setHealth] =
    useState<HealthResponse | null>(null)

  useEffect(() => {

    const checkHealth = async () => {
      try {
        setHealth(await ateneaAPI.health())
      } catch {
        setHealth(null)
      }
    }

    void checkHealth()

    const interval = setInterval(checkHealth, 30000)

    return () => clearInterval(interval)

  }, [])

  const healthy = health?.status === 'healthy'

  return (
    <header className="h-20 shrink-0 px-6
                       border-b border-slate-800
                       flex items-center justify-between
                       bg-slate-900/50">

      <div>
        <h2 className="text-xl font-semibold">
          Plataforma de inteligencia académica
        </h2>

        <p className="text-sm text-slate-400">
          RAG · LangGraph · Control humano
        </p>
      </div>

      <div className="flex items-center gap-3">

        <div className="flex items-center gap-2
                        rounded-lg bg-slate-800 px-3 py-2
                        text-sm">

          <Cpu size={16} className="text-indigo-400" />

          {health?.model ?? 'Modelo no disponible'}

        </div>

        <div className={`flex items-center gap-2
                         px-3 py-2 rounded-lg text-sm ${
          healthy
            ? 'bg-emerald-500/10 text-emerald-400'
            : 'bg-red-500/10 text-red-400'
        }`}>

          <Activity size={16} />

          {healthy ? 'Sistema operativo' : 'Sin conexión completa'}

        </div>

      </div>

    </header>
  )
}