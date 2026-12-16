import { useEffect, useState } from 'react'
import { analyze, artifactUrl, type AnalyzeResponse } from './api'
import { GridCellExplorer } from './GridCellExplorer'
import type { GridCellsData } from './gridCells'
import {
  DEFAULT_GRID_K,
  GRID_CELL_PRESETS,
  RESULT_ARTIFACTS,
  RESULT_DISPLAY_ORDER,
  type ResultArtifactKey,
} from './config'
import { FrameCarousel } from './FrameCarousel'
import { ServerStatusPanel } from './ServerStatusPanel'
import { ZoomableImage } from './ZoomableImage'
import { useServerStatus } from './useServerStatus'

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
  const [k, setK] = useState<number>(DEFAULT_GRID_K)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AnalyzeResponse | null>(null)
  const [gridCells, setGridCells] = useState<GridCellsData | null>(null)
  const [gridCellsError, setGridCellsError] = useState<string | null>(null)
  const analyzeBlocked = !isReady || loading

  useEffect(() => {
    const path = result?.artifacts.grid_cells
    if (!path) {
      setGridCells(null)
      setGridCellsError(null)
      return
    }
    let cancelled = false
    setGridCells(null)
    setGridCellsError(null)
    void fetch(artifactUrl(path))
      .then(async (res) => {
        if (!res.ok) {
          throw new Error(`HTTP ${res.status}`)
        }
        return res.json() as Promise<GridCellsData>
      })
      .then((data) => {
        if (!cancelled) {
          setGridCells(data)
        }
      })
      .catch(() => {
        if (!cancelled) {
          setGridCellsError('Não foi possível carregar os valores por célula.')
        }
      })
    return () => {
      cancelled = true
    }
  }, [result?.artifacts.grid_cells])

  async function handleAnalyze() {
    setLoading(true)
    setError(null)
    setGridCells(null)
    setGridCellsError(null)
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
        <h2 className="section-title">Exemplos do material original</h2>
        <div className="card">
          <FrameCarousel />
        </div>
      </section>

      <section className="section">
        <h2 className="section-title">Parâmetros e execução</h2>
        <p className="section-hint">
          Granularidade da grade na sala recortada: cada célula é um bloco K×K em
          pixels. Célula atingida se houver qualquer pixel de gás (τ = 0 nesta
          fase).
        </p>
        <ServerStatusPanel
          status={status}
          errorMessage={errorMessage}
          onWake={() => void wakeServer()}
        />
        <div className="card controls">
          <div className="controls__row">
            <div className="control control--grid-preset">
              <label htmlFor="grid-k">Tamanho da célula da grade</label>
              <select
                id="grid-k"
                value={k}
                disabled={analyzeBlocked}
                onChange={(e) => setK(Number(e.target.value))}
              >
                {GRID_CELL_PRESETS.map((preset) => (
                  <option key={preset.k} value={preset.k}>
                    {preset.label}
                  </option>
                ))}
              </select>
            </div>
            <div className="control control--action">
              <span className="control-label-spacer" aria-hidden="true">
                &nbsp;
              </span>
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
          </div>
          <p className="control-sublabel">
            {
              GRID_CELL_PRESETS.find((preset) => preset.k === k)?.hint ??
              `blocos de ${k}×${k} pixels`
            }
          </p>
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
                <div className="metric-label">Tamanho da célula (K)</div>
                <div className="metric-hint">
                  Lado do bloco K×K em pixels (
                  {GRID_CELL_PRESETS.find((p) => p.k === result.grid_k)?.label ??
                    `${result.grid_k} px`}
                  ).
                </div>
              </div>
            </div>

            {result.artifacts.grid_cells && gridCellsError && (
              <div className="error">{gridCellsError}</div>
            )}

            {result.artifacts.grid_cells && gridCells && (
              <>
                <article className="result-item result-item--interactive">
                  <h3>Exposição por célula</h3>
                  <p>
                    Malha K×K sobre o mapa de área atingida no tempo. Ao passar o
                    mouse, a fração da sequência em que houve gás detectado na
                    célula.
                  </p>
                  <GridCellExplorer
                    mode="exposure"
                    unionMaskPath={result.artifacts.union_mask}
                    cells={gridCells}
                    gridK={result.grid_k}
                    frameCount={result.frame_count}
                    hint={
                      <>
                        Passe o mouse ou toque em uma célula para ver a{' '}
                        <strong>exposição temporal</strong>: percentual dos{' '}
                        {result.frame_count} frames com gás naquela célula.
                      </>
                    }
                    maskAlt="Mapa de área atingida com grade de exposição"
                    overlayAriaLabel="Grade interativa de exposição por célula"
                  />
                </article>

                <article className="result-item result-item--interactive">
                  <h3>Área atingida por célula (união no tempo)</h3>
                  <p>
                    Mesma base e mesma malha: percentual dos pixels da célula
                    marcados no mapa binário agregado (não é por frame).
                  </p>
                  <GridCellExplorer
                    mode="union_cell_fraction"
                    unionMaskPath={result.artifacts.union_mask}
                    cells={gridCells}
                    gridK={result.grid_k}
                    frameCount={result.frame_count}
                    hint={
                      <>
                        Passe o mouse ou toque em uma célula para ver a{' '}
                        <strong>fração da área da célula</strong> coberta pelo mapa
                        de união temporal (pixels brancos naquele bloco K×K).
                      </>
                    }
                    maskAlt="Mapa de área atingida com grade de ocupação na união"
                    overlayAriaLabel="Grade interativa de área atingida por célula"
                  />
                </article>
              </>
            )}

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
