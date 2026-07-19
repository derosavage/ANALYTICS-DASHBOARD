import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export interface UploadResponse {
  session_id: string
  filename: string
  rows: number
  columns: string[]
  detected_columns: Record<string, string>
}

export interface AnalysisResponse {
  session_id: string
  metrics: Record<string, any>
  charts: Record<string, any>
}

export async function uploadFile(file: File): Promise<UploadResponse> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post<UploadResponse>('/upload', form)
  return data
}

export async function getColumns(sessionId: string) {
  const { data } = await api.get(`/upload/${sessionId}/columns`)
  return data
}

export async function mapColumns(sessionId: string, mapping: Record<string, string>) {
  const { data } = await api.post(`/upload/${sessionId}/map`, mapping)
  return data
}

export async function getAnalysis(sessionId: string, runMc: boolean = true, mcSimulations: number = 1000): Promise<AnalysisResponse> {
  const { data } = await api.get<AnalysisResponse>(`/analysis/${sessionId}`, {
    params: { run_mc: runMc, mc_simulations: mcSimulations },
  })
  return data
}

export async function getMonteCarlo(sessionId: string, simulations: number = 1000) {
  const { data } = await api.get(`/analysis/${sessionId}/montecarlo`, {
    params: { simulations },
  })
  return data
}

export async function getRiskAnalysis(sessionId: string) {
  const { data } = await api.get(`/analysis/${sessionId}/risk`)
  return data
}

export default api
