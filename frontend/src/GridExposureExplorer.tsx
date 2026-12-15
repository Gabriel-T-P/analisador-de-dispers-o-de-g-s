import { useCallback, useEffect, useId, useRef, useState } from 'react'
import { artifactUrl } from './api'

export type GridExposureCells = {
  grid_k: number
  frame_count: number
  rows: number
  cols: number
  metric: 'exposure'
  description: string
  exposure: number[][]
}

type GridExposureExplorerProps = {
  unionMaskPath: string
  cellsPath: string
  gridK: number
  frameCount: number
}

type PointerState = {
  row: number
  col: number
  clientX: number
  clientY: number
}

function formatExposurePercent(fraction: number): string {
  return `${(fraction * 100).toFixed(1).replace('.', ',')}%`
}

function imagePointFromEvent(
  event: React.PointerEvent<SVGElement>,
  svg: SVGSVGElement,
  width: number,
  height: number,
): { x: number; y: number } | null {
  const rect = svg.getBoundingClientRect()
  if (rect.width === 0 || rect.height === 0) {
    return null
  }
  const x = ((event.clientX - rect.left) / rect.width) * width
  const y = ((event.clientY - rect.top) / rect.height) * height
  if (x < 0 || y < 0 || x >= width || y >= height) {
    return null
  }
  return { x, y }
}

export function GridExposureExplorer({
  unionMaskPath,
  cellsPath,
  gridK,
  frameCount,
}: GridExposureExplorerProps) {
  const clipId = useId()
  const svgRef = useRef<SVGSVGElement>(null)
  const [cells, setCells] = useState<GridExposureCells | null>(null)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [imageSize, setImageSize] = useState<{ w: number; h: number } | null>(null)
  const [pointer, setPointer] = useState<PointerState | null>(null)

  const maskUrl = artifactUrl(unionMaskPath)
  const cellsUrl = artifactUrl(cellsPath)

  useEffect(() => {
    let cancelled = false
    setCells(null)
    setLoadError(null)
    void fetch(cellsUrl)
      .then(async (res) => {
        if (!res.ok) {
          throw new Error(`HTTP ${res.status}`)
        }
        return res.json() as Promise<GridExposureCells>
      })
      .then((data) => {
        if (!cancelled) {
          setCells(data)
        }
      })
      .catch(() => {
        if (!cancelled) {
          setLoadError('Não foi possível carregar os valores por célula.')
        }
      })
    return () => {
      cancelled = true
    }
  }, [cellsUrl])

  const onImageLoad = useCallback((img: HTMLImageElement) => {
    setImageSize({ w: img.naturalWidth, h: img.naturalHeight })
  }, [])

  const handlePointer = useCallback(
    (event: React.PointerEvent<SVGElement>) => {
      if (!cells || !imageSize) {
        return
      }
      const pt = imagePointFromEvent(event, svgRef.current!, imageSize.w, imageSize.h)
      if (!pt) {
        setPointer(null)
        return
      }
      const col = Math.min(Math.floor(pt.x / gridK), cells.cols - 1)
      const row = Math.min(Math.floor(pt.y / gridK), cells.rows - 1)
      setPointer({ row, col, clientX: event.clientX, clientY: event.clientY })
    },
    [cells, imageSize, gridK],
  )

  const exposureValue =
    cells && pointer
      ? (cells.exposure[pointer.row]?.[pointer.col] ?? 0)
      : null

  const verticalLines =
    imageSize && cells
      ? Array.from({ length: cells.cols + 1 }, (_, i) => i * gridK)
      : []
  const horizontalLines =
    imageSize && cells
      ? Array.from({ length: cells.rows + 1 }, (_, i) => i * gridK)
      : []

  const highlight =
    pointer && imageSize
      ? {
          x: pointer.col * gridK,
          y: pointer.row * gridK,
          w: Math.min(gridK, imageSize.w - pointer.col * gridK),
          h: Math.min(gridK, imageSize.h - pointer.row * gridK),
        }
      : null

  return (
    <div className="grid-exposure-explorer">
      <p className="grid-exposure-explorer__hint">
        Mapa binário de área atingida no tempo, com a grade K×K. Passe o mouse ou toque
        em uma célula para ver a <strong>exposição temporal</strong>: percentual dos{' '}
        {frameCount} frames em que aquela célula teve gás detectado.
      </p>

      {loadError && <div className="error">{loadError}</div>}

      <div className="grid-exposure-explorer__stage">
        <img
          className="grid-exposure-explorer__mask zoomable-image zoomable-image--pixelated"
          src={maskUrl}
          alt="Mapa de área atingida com grade de exposição"
          onLoad={(e) => onImageLoad(e.currentTarget)}
        />
        {imageSize && cells && (
          <svg
            ref={svgRef}
            className="grid-exposure-explorer__overlay"
            viewBox={`0 0 ${imageSize.w} ${imageSize.h}`}
            preserveAspectRatio="xMidYMid meet"
            onPointerMove={handlePointer}
            onPointerLeave={() => setPointer(null)}
            aria-hidden={false}
            role="img"
            aria-label="Grade interativa de exposição por célula"
          >
            <defs>
              <clipPath id={clipId}>
                <rect width={imageSize.w} height={imageSize.h} />
              </clipPath>
            </defs>
            <g clipPath={`url(#${clipId})`} stroke="#f59e0b" strokeWidth={1} opacity={0.85}>
              {verticalLines.map((x) => (
                <line key={`v-${x}`} x1={x} y1={0} x2={x} y2={imageSize.h} />
              ))}
              {horizontalLines.map((y) => (
                <line key={`h-${y}`} x1={0} y1={y} x2={imageSize.w} y2={y} />
              ))}
            </g>
            {highlight && (
              <rect
                x={highlight.x}
                y={highlight.y}
                width={highlight.w}
                height={highlight.h}
                fill="rgba(245, 158, 11, 0.25)"
                stroke="#d97706"
                strokeWidth={2}
                pointerEvents="none"
              />
            )}
          </svg>
        )}
      </div>

      {pointer && exposureValue !== null && (
        <div
          className="grid-exposure-explorer__tooltip"
          style={{
            left: pointer.clientX + 12,
            top: pointer.clientY + 12,
          }}
          role="status"
        >
          <div className="grid-exposure-explorer__tooltip-title">
            Célula ({pointer.row + 1}, {pointer.col + 1})
          </div>
          <div className="grid-exposure-explorer__tooltip-value">
            Exposição: {formatExposurePercent(exposureValue)}
          </div>
          <div className="grid-exposure-explorer__tooltip-detail">
            {Math.round(exposureValue * frameCount)} de {frameCount} frames com gás
          </div>
        </div>
      )}
    </div>
  )
}