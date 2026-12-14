import { useState } from 'react'
import { Lightbox } from './Lightbox'

type ZoomableImageProps = {
  src: string
  alt: string
  caption?: string
  className?: string
  pixelated?: boolean
}

export function ZoomableImage({
  src,
  alt,
  caption,
  className = '',
  pixelated = false,
}: ZoomableImageProps) {
  const [open, setOpen] = useState(false)
  const classes = ['zoomable-image', pixelated && 'zoomable-image--pixelated', className]
    .filter(Boolean)
    .join(' ')

  return (
    <>
      <button
        type="button"
        className="zoomable-image-button"
        onClick={() => setOpen(true)}
        aria-label={`Ampliar: ${alt}`}
      >
        <img className={classes} src={src} alt={alt} loading="lazy" />
        <span className="zoomable-image-hint">Clique para ampliar</span>
      </button>
      {open && (
        <Lightbox
          src={src}
          alt={alt}
          caption={caption}
          onClose={() => setOpen(false)}
        />
      )}
    </>
  )
}