import type { LucideIcon } from 'lucide-react'

interface Props {
  title: string
  value: string | number
  description: string
  icon: LucideIcon
  color?: string
}

export default function MetricCard({
  title,
  value,
  description,
  icon: Icon,
  color = 'text-indigo-400'
}: Props) {

  return (
    <div className="bg-slate-900 border border-slate-800
                    rounded-xl p-5">

      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-400">{title}</p>
        <Icon size={22} className={color} />
      </div>

      <p className={`text-3xl font-bold mt-4 ${color}`}>
        {value}
      </p>

      <p className="text-xs text-slate-500 mt-3">
        {description}
      </p>

    </div>
  )
}