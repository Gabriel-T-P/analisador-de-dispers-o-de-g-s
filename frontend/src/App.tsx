import { useState } from 'react'
import { analyze, artifactUrl, type AnalyzeResponse } from './api'
import {
  RESULT_ARTIFACTS,
  RESULT_DISPLAY_ORDER,
  type ResultArtifactKey,
} from './config'
import { FrameCarousel } from './FrameCarousel'
import { ServerStatusPanel } from './ServerStatusPanel'
import { ZoomableImage } from './ZoomableImage'
import { useServerStatus } from './useServerStatus'

const K_OPTIONS = [8, 9, 10, 11, 12, 13, 14, 15, 16] as const

const GRID_ARTIFACT_KEYS = new Set<ResultArtifactKey>([
  'grid_exposure',
  'grid_peak_occupancy',
  'grid_union',
])

function formatPercent(fraction: number): string {
  return `${(fraction * 100).toFixed(1).replace('.', ',')}%`
}

export function App() {
  const { status, errorMessage, wakeServer, isReady } = useServerStatus()
  const [k, setK] = useState<number>(16)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AnalyzeResponse | null>(null)
  const analyzeBlocked = !isReady || loading

  async function handleAnalyze() {
    setLoading(true)
    setError(null)
    try {
      const data = await analyze(k)
      setResult(data)
    } catch (err) {
      setResult(null)
      setError(
        err instanceof Error
          ? err.message
          : 'Falha na análise. Verifique se a API está em execução.',
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <header className="header">
        <h1>Quantificação de dispersão de gás</h1>
        <p className="lede">
          Demonstração sobre o vídeo de simulação (mapa de concentração). A análise
          processa a sequência completa; abaixo, alguns instantes do material para
          comparação com os mapas agregados no tempo.
        </p>
      </header>

      <section className="section">
        <h2 className="section-title">Simulação — instantes do vídeo</h2>
        <p className="section-hint">
          Navegue entre instantes representativos. O botão &quot;Analisar sequência&quot;
          processa todos os frames no servidor, não apenas o instante exibido.
        </p>
        <div className="card">
          <FrameCarousel />
        </div>
      </section>

      <section className="section">
        <h2 className="section-title">Parâmetros e execução</h2>
        <p className="section-hint">
          Grade K×K na sala recortada: célula conta como atingida se houver qualquer
          pixel de gás naquele instante (τ = 0 na fase atual).
        </p>
        <ServerStatusPanel
          status={status}
          errorMessage={errorMessage}
          onWake={() => void wakeServer()}
        />
        <div className="card controls">
          <div className="control">
            <label htmlFor="grid-k">Tamanho da célula (K)</label>
            <select
              id="grid-k"
              value={k}
              disabled={analyzeBlocked}
              onChange={(e) => setK(Number(e.target.value))}
            >
              {K_OPTIONS.map((value) => (
                <option key={value} value={value}>
                  {value} px
                </option>
              ))}
            </select>
          </div>
          <button
            type="button"
            className="btn-primary"
            disabled={analyzeBlocked}
            onClick={handleAnalyze}
            title={
              !isReady
                ? 'Aguarde o servidor ficar pronto ou use Acordar servidor'
                : undefined
            }
          >
            {loading ? 'Processando sequência…' : 'Analisar sequência'}
          </button>
        </div>
        {!isReady && status !== 'checking' && (
          <p className="section-hint analyze-gate-hint">
            A análise fica disponível quando o status mostrar &quot;Servidor
            pronto&quot;.
          </p>
        )}
        {error && <div className="error">{error}</div>}
      </section>

      <section className="section">
        <h2 className="section-title">Resultados agregados no tempo</h2>
        <p className="section-hint">
          União temporal e métricas na grade K×K sobre todo o trecho analisado. Clique
          em qualquer mapa para ampliar.
        </p>

        {!result && !loading && (
          <p className="empty-hint">
            Execute a análise para visualizar mapas e percentuais de área atingida.
          </p>
        )}

        {result && (
          <div className="card">
            <div className="metrics">
              <div className="metric">
                <div className="metric-value">
                  {formatPercent(result.affected_area_fraction)}
                </div>
                <div className="metric-label">Área atingida (pixels)</div>
                <div className="metric-hint">
                  Percentual da sala/planta (recorte) com gás em pelo menos um
                  instante.
                </div>
              </div>
              <div className="metric">
                <div className="metric-value">
                  {formatPercent(result.affected_cell_fraction)}
                </div>
                <div className="metric-label">Área atingida (grade)</div>
                <div className="metric-hint">
                  Percentual das células K×K marcadas na união temporal.
                </div>
              </div>
              <div className="metric">
                <div className="metric-value">{result.frame_count}</div>
                <div className="metric-label">Frames analisados</div>
                <div className="metric-hint">Imagens processadas na sequência.</div>
              </div>
              <div className="metric">
                <div className="metric-value">{result.grid_k}</div>
                <div className="metric-label">Célula K utilizada</div>
                <div className="metric-hint">Lado da grade em pixels (K×K).</div>
              </div>
            </div>

            <div className="result-grid">
              {RESULT_DISPLAY_ORDER.map((key: ResultArtifactKey) => {
                const info = RESULT_ARTIFACTS[key]
                const url = artifactUrl(result.artifacts[key])
                return (
                  <article key={key} className="result-item">
                    <h3>{info.title}</h3>
                    <p>{info.description}</p>
                    <ZoomableImage
                      src={url}
                      alt={info.title}
                      caption={info.title}
                      pixelated={GRID_ARTIFACT_KEYS.has(key)}
                    />
                  </article>
                )
              })}
            </div>
          </div>
        )}
      </section>
    </div>
  )
}