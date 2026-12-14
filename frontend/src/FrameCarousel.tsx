import { useState } from 'react'
import { DEMO_FRAMES, FPS, formatTime, type DemoFrame } from './config'
import { Lightbox } from './Lightbox'

export function FrameCarousel() {
  const [index, setIndex] = useState(0)
  const [lightboxOpen, setLightboxOpen] = useState(false)
  const frame = DEMO_FRAMES[index]
  const total = DEMO_FRAMES.length

  function go(delta: number) {
    setIndex((current) => (current + delta + total) % total)
  }

  const caption = frameCaption(frame)

  return (
    <div className="carousel">
      <div className="carousel-main">
        <button
          type="button"
          className="carousel-nav carousel-nav--prev"
          onClick={() => go(-1)}
          aria-label="Instante anterior"
        >
          ‹
        </button>
        <button
          type="button"
          className="carousel-stage"
          onClick={() => setLightboxOpen(true)}
          aria-label="Ampliar instante"
        >
          <img src={frame.src} alt={frame.caption} className="carousel-image" />
          <span className="carousel-zoom-hint">Clique para ampliar</span>
        </button>
        <button
          type="button"
          className="carousel-nav carousel-nav--next"
          onClick={() => go(1)}
          aria-label="Próximo instante"
        >
          ›
        </button>
      </div>

      <div className="carousel-meta">
        <div className="carousel-title">{frame.caption}</div>
        <div className="carousel-subtitle">{caption}</div>
        <div className="carousel-counter">
          {index + 1} de {total}
        </div>
      </div>

      <div className="carousel-thumbs" role="tablist" aria-label="Instantes do vídeo">
        {DEMO_FRAMES.map((item, thumbIndex) => (
          <button
            key={item.src}
            type="button"
            role="tab"
            aria-selected={thumbIndex === index}
            className={
              thumbIndex === index ? 'carousel-thumb carousel-thumb--active' : 'carousel-thumb'
            }
            onClick={() => setIndex(thumbIndex)}
          >
            <img src={item.src} alt="" />
            <span className="carousel-thumb-label">{item.sequenceIndex}</span>
          </button>
        ))}
      </div>

      {lightboxOpen && (
        <Lightbox
          src={frame.src}
          alt={frame.caption}
          caption={caption}
          onClose={() => setLightboxOpen(false)}
        />
      )}
    </div>
  )
}

function frameCaption(frame: DemoFrame): string {
  return `Frame ${frame.sequenceIndex} na sequência · t ≈ ${formatTime(frame.sequenceIndex / FPS)} s`
}