import { useEffect, useState } from 'react'

import {
  MessageSquare,
  Clock,
  Activity,
  ShieldCheck,
  RefreshCw,
  LayoutDashboard
} from 'lucide-react'

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  Legend,
  LineChart,
  Line
} from 'recharts'

import { ateneaAPI } from '../services/api'
import type { AuditExecution } from '../types/agent'

import MetricCard from '../components/dashboard/MetricCard'

const COLORS = [
  '#818cf8',
  '#34d399',
  '#fbbf24',
  '#f87171',
  '#38bdf8',
  '#c084fc'
]

const tooltipStyle = {
  backgroundColor: '#1e293b',
  border: '1px solid #334155',
  borderRadius: '8px',
  color: '#e2e8f0'
}

export default function DashboardPage() {

  const [executions, setExecutions] =
    useState<AuditExecution[]>([])

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadData = async () => {

    setLoading(true)
    setError('')

    try {
      const data = await ateneaAPI.history(200)
      setExecutions(data.executions)
    } catch {
      setError('No fue posible cargar las métricas.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadData()
  }, [])

  const total = executions.length

  const completed = executions.filter(
    item => item.status === 'completed'
  )

  const averageTime = completed.length
    ? completed.reduce(
        (sum, item) => sum + item.elapsed_seconds, 0
      ) / completed.length
    : 0

  const completionRate = total
    ? completed.length / total * 100
    : 0

  const violations = executions.filter(
    item => item.sensitive_executed && item.approved !== true
  ).length

  const approved = executions.filter(
    item => item.approved === true
  ).length

  const denied = executions.filter(
    item => item.approved === false
  ).length

  const pending = executions.filter(
    item => item.status === 'awaiting_approval'
  ).length

  const intentCounts: Record<string, number> = {}
  const toolCounts: Record<string, number> = {}

  executions.forEach(item => {

    const intent = item.intent ?? 'desconocido'

    intentCounts[intent] = (intentCounts[intent] ?? 0) + 1

    item.tools_used.forEach(tool => {
      toolCounts[tool] = (toolCounts[tool] ?? 0) + 1
    })

  })

  const intentData = Object.entries(intentCounts)
    .map(([name, value]) => ({ name, value }))

  const toolData = Object.entries(toolCounts)
    .map(([name, value]) => ({ name, value }))

  const approvalData = [
    { name: 'Aprobadas', value: approved },
    { name: 'Denegadas', value: denied },
    { name: 'Pendientes', value: pending }
  ]

  const timeData = [...completed]
    .reverse()
    .slice(-30)
    .map((item, index) => ({
      name: `${index + 1}`,
      seconds: Number(item.elapsed_seconds.toFixed(3))
    }))

  return (
    <main className="flex-1 overflow-y-auto p-6">

      <div className="flex justify-between items-center mb-6">

        <div>
          <h1 className="text-2xl font-bold flex items-center gap-3">
            <LayoutDashboard className="text-indigo-400" />
            Dashboard de ejecución
          </h1>

          <p className="text-slate-400 mt-2">
            Métricas de los últimos 200 registros disponibles.
          </p>
        </div>

        <button
          onClick={loadData}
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

      {loading && <p className="mb-4">Cargando métricas...</p>}

      {!loading && !error && total === 0 && (
        <p className="text-slate-400 mb-4">
          Todavía no existen ejecuciones registradas.
        </p>
      )}

      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">

        <MetricCard
          title="Consultas registradas"
          value={total}
          description="Ejecuciones recuperadas de SQLite"
          icon={MessageSquare}
        />

        <MetricCard
          title="Tiempo promedio"
          value={completed.length ? `${averageTime.toFixed(2)} s` : 'N/A'}
          description="Tiempo de procesamiento de ejecuciones completadas"
          icon={Clock}
          color="text-sky-400"
        />

        <MetricCard
          title="Tasa de finalización"
          value={total ? `${completionRate.toFixed(1)}%` : 'N/A'}
          description={`${completed.length} de ${total} ejecuciones`}
          icon={Activity}
          color="text-emerald-400"
        />

        <MetricCard
          title="Violaciones de aprobación"
          value={violations}
          description="Acciones ejecutadas sin aprobación registrada"
          icon={ShieldCheck}
          color={violations === 0
            ? 'text-emerald-400'
            : 'text-red-400'}
        />

      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5 mt-6">

        <section className="bg-slate-900 border border-slate-800
                            rounded-xl p-5">

          <h2 className="font-semibold mb-5">
            Distribución por intención
          </h2>

          <ResponsiveContainer width="100%" height={280}>

            <PieChart>

              <Pie
                data={intentData}
                dataKey="value"
                nameKey="name"
                innerRadius={55}
                outerRadius={90}
              >
                {intentData.map((item, index) => (
                  <Cell
                    key={item.name}
                    fill={COLORS[index % COLORS.length]}
                  />
                ))}
              </Pie>

              <Tooltip contentStyle={tooltipStyle} />
              <Legend />

            </PieChart>

          </ResponsiveContainer>

        </section>

        <section className="bg-slate-900 border border-slate-800
                            rounded-xl p-5">

          <h2 className="font-semibold mb-5">
            Herramientas utilizadas
          </h2>

          <ResponsiveContainer width="100%" height={280}>

            <BarChart data={toolData}>

              <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
              <XAxis dataKey="name" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" allowDecimals={false} />

              <Tooltip contentStyle={tooltipStyle} />

              <Bar
                dataKey="value"
                name="Ejecuciones"
                fill="#818cf8"
                radius={[5, 5, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        </section>

        <section className="bg-slate-900 border border-slate-800
                            rounded-xl p-5">

          <h2 className="font-semibold mb-5">
            Decisiones de aprobación humana
          </h2>

          <ResponsiveContainer width="100%" height={280}>

            <BarChart data={approvalData}>

              <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
              <XAxis dataKey="name" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" allowDecimals={false} />

              <Tooltip contentStyle={tooltipStyle} />

              <Bar dataKey="value" name="Solicitudes">

                {['#34d399', '#f87171', '#fbbf24'].map(
                  (color, index) => (
                    <Cell key={index} fill={color} />
                  )
                )}

              </Bar>

            </BarChart>

          </ResponsiveContainer>

        </section>

        <section className="bg-slate-900 border border-slate-800
                            rounded-xl p-5">

          <h2 className="font-semibold mb-5">
            Tiempo de procesamiento
          </h2>

          <ResponsiveContainer width="100%" height={280}>

            <LineChart data={timeData}>

              <CartesianGrid stroke="#334155" strokeDasharray="3 3" />
              <XAxis dataKey="name" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" unit=" s" />

              <Tooltip contentStyle={tooltipStyle} />

              <Line
                type="monotone"
                dataKey="seconds"
                name="Segundos"
                stroke="#38bdf8"
                strokeWidth={2}
              />

            </LineChart>

          </ResponsiveContainer>

        </section>

      </div>

      <p className="text-xs text-slate-500 mt-6">
        Las métricas describen los registros disponibles.
        La finalización de una ejecución no garantiza
        que su respuesta sea correcta.
      </p>

    </main>
  )
}