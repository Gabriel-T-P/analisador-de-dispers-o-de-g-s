import { useCallback, useId, useRef, useState, type ReactNode } from 'react'
import { artifactUrl } from './api'
import type { GridCellMetricMode, GridCellsData } from './gridCells'

type GridCellExplorerProps = {
  mode: GridCellMetricMode
  unionMaskPath: string
  cells: GridCellsData
  gridK: number
  frameCount: number
  hint: ReactNode
  maskAlt: string
  overlayAriaLabel: string
}

type PointerState = {
  row: number
  col: number
  clientX: number
  clientY: number
}

function formatPercent(fraction: number): string {
  return `${(fraction * 100).toFixed(1).replace('.', ',')}%`
}

function cellValue(cells: GridCellsData, mode: GridCellMetricMode, row: number, col: number): number {
  const matrix = mode === 'exposure' ? cells.exposure : cells.union_cell_fraction
  return matrix[row]?.[col] ?? 0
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

export function GridCellExplorer({
  mode,
  unionMaskPath,
  cells,
  gridK,
  frameCount,
  hint,
  maskAlt,
  overlayAriaLabel,
}: GridCellExplorerProps) {
  const clipId = useId()
  const svgRef = useRef<SVGSVGElement>(null)
  const [imageSize, setImageSize] = useState<{ w: number; h: number } | null>(null)
  const [pointer, setPointer] = useState<PointerState | null>(null)

  const maskUrl = artifactUrl(unionMaskPath)

  const onImageLoad = useCallback((img: HTMLImageElement) => {
    setImageSize({ w: img.naturalWidth, h: img.naturalHeight })
  }, [])

  const handlePointer = useCallback(
    (event: React.PointerEvent<SVGElement>) => {
      if (!imageSize) {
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
    [cells.cols, cells.rows, imageSize, gridK],
  )

  const value =
    pointer !== null ? cellValue(cells, mode, pointer.row, pointer.col) : null

  const verticalLines = imageSize
    ? Array.from({ length: cells.cols + 1 }, (_, i) => i * gridK)
    : []
  const horizontalLines = imageSize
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
    <div className="grid-cell-explorer">
      <p className="grid-cell-explorer__hint">{hint}</p>

      <div className="grid-cell-explorer__stage">
        <img
          className="grid-cell-explorer__mask zoomable-image zoomable-image--pixelated"
          src={maskUrl}
          alt={maskAlt}
          onLoad={(e) => onImageLoad(e.currentTarget)}
        />
        {imageSize && (
          <svg
            ref={svgRef}
            className="grid-cell-explorer__overlay"
            viewBox={`0 0 ${imageSize.w} ${imageSize.h}`}
            preserveAspectRatio="xMidYMid meet"
            onPointerMove={handlePointer}
            onPointerLeave={() => setPointer(null)}
            role="img"
            aria-label={overlayAriaLabel}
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

      {pointer && value !== null && (
        <div
          className="grid-cell-explorer__tooltip"
          style={{
            left: pointer.clientX + 12,
            top: pointer.clientY + 12,
          }}
          role="status"
        >
          <div className="grid-cell-explorer__tooltip-title">
            Célula ({pointer.row + 1}, {pointer.col + 1})
          </div>
          <div className="grid-cell-explorer__tooltip-value">
            {mode === 'exposure' ? (
              <>Exposição: {formatPercent(value)}</>
            ) : (
              <>Área atingida na célula: {formatPercent(value)}</>
            )}
          </div>
          {mode === 'exposure' && (
            <div className="grid-cell-explorer__tooltip-detail">
              {Math.round(value * frameCount)} de {frameCount} frames com gás
            </div>
          )}
        </div>
      )}
    </div>
  )
}