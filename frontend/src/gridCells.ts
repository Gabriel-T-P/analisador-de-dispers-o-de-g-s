export type GridCellsData = {
  version: number
  grid_k: number
  frame_count: number
  rows: number
  cols: number
  descriptions?: {
    exposure?: string
    union_cell_fraction?: string
  }
  exposure: number[][]
  union_cell_fraction: number[][]
}

export type GridCellMetricMode = 'exposure' | 'union_cell_fraction'