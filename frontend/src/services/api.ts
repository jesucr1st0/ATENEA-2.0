import axios from 'axios'
import type {
  AgentResponse,
  AuditExecution,
  HistoryResponse,
  DocumentsResponse,
  SearchResponse
} from '../types/agent'


export interface HealthResponse {
  backend: string
  ollama: string
  model: string
  model_available: boolean
  status: string
}

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL
    || 'http://127.0.0.1:8000/api',

  timeout: 180000,

  headers: {
    'Content-Type': 'application/json'
  }
})

export const ateneaAPI = {

  health: async (): Promise<HealthResponse> => {
    const { data } = await api.get<HealthResponse>('/health')
    return data
  },

chat: async (message: string): Promise<AgentResponse> => {
  const { data } = await api.post<AgentResponse>(
    '/agent/chat',
    { message }
  )

  return data
},

approve: async (
  threadId: string,
  approved: boolean
): Promise<AgentResponse> => {

  const { data } = await api.post<AgentResponse>(
    '/agent/approve',
    {
      thread_id: threadId,
      approved
    }
  )

  return data
},

documents: async (): Promise<DocumentsResponse> => {
  const { data } = await api.get<DocumentsResponse>(
    '/knowledge/documents'
  )
  return data
},

searchDocuments: async (
  message: string
): Promise<SearchResponse> => {
  const { data } = await api.post<SearchResponse>(
    '/knowledge/search',
    { message }
  )
  return data
},

history: async (
  limit: number = 100
): Promise<HistoryResponse> => {
  const { data } = await api.get<HistoryResponse>(
    '/audit/history',
    { params: { limit } }
  )
  return data
},

execution: async (
  threadId: string
): Promise<AuditExecution> => {
  const { data } = await api.get<AuditExecution>(
    `/audit/execution/${threadId}`
  )
  return data
},

  graph: async () => {
    const { data } = await api.get('/agent/graph')
    return data
  },

  tools: async () => {
    const { data } = await api.get('/tools')
    return data
  }
}

export default api