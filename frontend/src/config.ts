export const API_BASE = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000'

export const FPS = 30

/** Presets de granularidade da grade (valor enviado à API = lado da célula em px). */
export const GRID_CELL_PRESETS = [
  { k: 8, label: 'Muito pequeno', hint: 'células finas — 8px' },
  { k: 16, label: 'Pequeno', hint: 'padrão recomendado — 16px' },
  { k: 32, label: 'Médio', hint: 'visão mais agregada — 32px' },
  { k: 42, label: 'Grande', hint: 'células largas — visão geral — 42px' },
] as const

export const DEFAULT_GRID_K = 16

export type DemoFrame = {
  src: string
  sequenceIndex: number
  caption: string
}

/** Instantess fixos para comparação visual (sequência do material da simulação). */
export const DEMO_FRAMES: DemoFrame[] = [
  {
    src: '/demo/instante-01.png',
    sequenceIndex: 0,
    caption: 'Início — sem pluma visível',
  },
  {
    src: '/demo/instante-02.png',
    sequenceIndex: 50,
    caption: 'Pluma em expansão',
  },
  {
    src: '/demo/instante-03.png',
    sequenceIndex: 70,
    caption: 'Pluma intermediária',
  },
  {
    src: '/demo/instante-04.png',
    sequenceIndex: 80,
    caption: 'Pluma avançada',
  },
  {
    src: '/demo/instante-05.png',
    sequenceIndex: 111,
    caption: 'Pluma no trecho final analisado',
  },
]

export function formatTime(seconds: number): string {
  return seconds.toFixed(1).replace('.', ',')
}

export type ResultArtifactKey =
  | 'union_mask'
  | 'grid_exposure'
  | 'grid_peak_occupancy'
  | 'grid_union'

export type ResultArtifactInfo = {
  title: string
  description: string
}

export const RESULT_ARTIFACTS: Record<ResultArtifactKey, ResultArtifactInfo> = {
  union_mask: {
    title: 'Mapa de área atingida (união no tempo)',
    description:
      'Região da sala/planta onde o gás foi detectado em qualquer instante da sequência. Área clara = atingida ao longo do tempo; escura = não atingida.',
  },
  grid_exposure: {
    title: 'Mapa de exposição temporal',
    description:
      'Em cada célula da grade K×K, quanto tempo (em proporção à simulação) houve presença de gás. Mais claro = célula exposta por mais frames.',
  },
  grid_peak_occupancy: {
    title: 'Mapa de intensidade máxima na célula',
    description:
      'Maior concentração relativa observada em cada célula (pico de ocupação no instante mais intenso). Indica onde a pluma foi mais “cheia”, não apenas se passou.',
  },
  grid_union: {
    title: 'Grade — células atingidas',
    description:
      'Visão em blocos K×K: célula destacada se houve gás em algum instante. Complementa o mapa contínuo e reflete o parâmetro K da análise.',
  },
}

export const RESULT_DISPLAY_ORDER: ResultArtifactKey[] = [
  'union_mask',
  'grid_exposure',
  'grid_peak_occupancy',
  'grid_union',
]
