export interface Source {
  id: string
  titulo: string
  contenido: string
}

export interface Document extends Source {
  categoria: string
  estado: string
  fecha: string
}

export interface RetrievalResult {
  document: Document
  score: number
  accepted: boolean
  reason: string
}

export interface TraceEvent {
  node: string
  detail: string
  timestamp?: number
}

export interface AgentMetrics {
  total_time?: number
  load_time?: number
  input_tokens?: number
  output_tokens?: number
  tokens_per_second?: number
}

export interface EmailArguments {
  recipient: string
  subject: string
  body: string
}

export interface ApprovalRequest {
  type: string
  action: string
  arguments: EmailArguments
  message: string
}

export interface AgentResponse {
  thread_id: string
  status: string
  response: string
  intent: string
  routing_method: string
  routing_reason: string
  sources: Source[]
  retrieval: RetrievalResult[]
  tools_used: string[]
  tool_result: Record<string, unknown> | null
  trace: TraceEvent[]
  metrics: AgentMetrics
  abstained: boolean | null
  approved: boolean | null
  sensitive_executed: boolean
  approval_request: ApprovalRequest | null
  elapsed_seconds: number
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  result?: AgentResponse
}

export interface AuditExecution {
  thread_id: string
  message: string
  response: string
  intent: string | null
  status: string
  routing_method: string | null
  sources: Source[]
  retrieval: RetrievalResult[]
  tools_used: string[]
  trace: TraceEvent[]
  metrics: AgentMetrics
  tool_result: Record<string, unknown> | null
  approved: boolean | null
  sensitive_executed: boolean
  abstained: boolean | null
  elapsed_seconds: number
  created_at: string
  updated_at: string
}

export interface HistoryResponse {
  total: number
  executions: AuditExecution[]
}

export interface DocumentsResponse {
  total: number
  documents: Document[]
}

export interface SearchResponse {
  query: string
  results: RetrievalResult[]
}