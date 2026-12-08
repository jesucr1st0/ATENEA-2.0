import {
  BrainCircuit,
  MessageSquare,
  Database,
  History,
  LayoutDashboard,
  Workflow
} from 'lucide-react'

import { NavLink } from 'react-router-dom'

const navigation = [
  { name: 'Asistente IA', path: '/', icon: MessageSquare },
  { name: 'Conocimiento', path: '/knowledge', icon: Database },
  { name: 'Historial', path: '/history', icon: History },
  { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { name: 'Arquitectura', path: '/architecture', icon: Workflow }
]

export default function Sidebar() {

  return (
    <aside className="w-64 shrink-0 bg-slate-900
                      border-r border-slate-800
                      flex flex-col h-screen">

      <div className="p-6 flex items-center gap-3">

        <div className="bg-indigo-600 p-3 rounded-xl">
          <BrainCircuit size={25} />
        </div>

        <div>
          <h1 className="font-bold text-xl">
            ATENEA 2.0
          </h1>

          <p className="text-xs text-slate-400">
            Academic Intelligence
          </p>
        </div>

      </div>

      <div className="px-4 mt-6">

        <p className="text-xs text-slate-500
                      uppercase tracking-widest mb-4 px-3">
          Plataforma
        </p>

        <nav className="space-y-2">

          {navigation.map(item => {

            const Icon = item.icon

            return (
              <NavLink
                key={item.path}
                to={item.path}
                end={item.path === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-3
                   rounded-xl transition-colors ${
                    isActive
                      ? 'bg-indigo-600/20 text-indigo-300'
                      : 'text-slate-400 hover:bg-slate-800'
                  }`
                }
              >
                <Icon size={19} />
                {item.name}
              </NavLink>
            )
          })}

        </nav>

      </div>

      <div className="mt-auto p-5 border-t border-slate-800">

        <div className="text-sm font-medium">
          Jesus David Milian Saza
        </div>

        <p className="text-xs text-slate-500 mt-1">
          Ingeniería de Sistemas
        </p>

        <p className="text-xs text-indigo-400 mt-3">
          ATENEA · Demo Day 2026
        </p>

      </div>

    </aside>
  )
}