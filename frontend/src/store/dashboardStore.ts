import { create } from 'zustand'
import type { AnalysisResponse, UploadResponse } from '../api/client'

interface DashboardState {
  sessionId: string | null
  uploadData: UploadResponse | null
  analysisData: AnalysisResponse | null
  loading: boolean
  error: string | null
  activeTab: string

  setSessionId: (id: string) => void
  setUploadData: (data: UploadResponse) => void
  setAnalysisData: (data: AnalysisResponse) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  setActiveTab: (tab: string) => void
  reset: () => void
}

export const useDashboardStore = create<DashboardState>((set) => ({
  sessionId: null,
  uploadData: null,
  analysisData: null,
  loading: false,
  error: null,
  activeTab: 'overview',

  setSessionId: (id) => set({ sessionId: id }),
  setUploadData: (data) => set({ uploadData: data, sessionId: data.session_id }),
  setAnalysisData: (data) => set({ analysisData: data }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
  setActiveTab: (tab) => set({ activeTab: tab }),
  reset: () => set({
    sessionId: null,
    uploadData: null,
    analysisData: null,
    loading: false,
    error: null,
    activeTab: 'overview',
  }),
}))
