import { API_BASE } from './config'

export type ArtifactUrls = {
  union_mask: string
  grid_union: string
  grid_exposure: string
  grid_peak_occupancy: string
  grid_exposure_cells?: string
  metrics: string
}

export type AnalyzeResponse = {
  job_id: string
  frame_count: number
  grid_k: number
  affected_area_fraction: number
  affected_cell_fraction: number
  artifacts: ArtifactUrls
}

/** Cold start do Render free pode passar de 30 s; aguardamos até 90 s. */
const HEALTH_TIMEOUT_MS = 90_000

export function artifactUrl(path: string): string {
  return `${API_BASE}${path}`
}

export async function checkHealth(): Promise<void> {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), HEALTH_TIMEOUT_MS)
  try {
    const response = await fetch(`${API_BASE}/health`, {
      signal: controller.signal,
    })
    if (!response.ok) {
      throw new Error(`Servidor respondeu com HTTP ${response.status}`)
    }
    const body = (await response.json()) as { status?: string }
    if (body.status !== 'ok') {
      throw new Error('Resposta de saúde inválida')
    }
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new Error(
        'Tempo esgotado ao aguardar o servidor (até ~90 s). Tente novamente.',
      )
    }
    throw err
  } finally {
    clearTimeout(timer)
  }
}

export async function analyze(k: number): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_BASE}/api/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ k }),
  })
  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || `Erro HTTP ${response.status}`)
  }
  return response.json() as Promise<AnalyzeResponse>
}