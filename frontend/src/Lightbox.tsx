import { useEffect } from 'react'

type LightboxProps = {
  src: string
  alt: string
  caption?: string
  onClose: () => void
}

export function Lightbox({ src, alt, caption, onClose }: LightboxProps) {
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', onKey)
    const prevOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.removeEventListener('keydown', onKey)
      document.body.style.overflow = prevOverflow
    }
  }, [onClose])

  return (
    <div
      className="lightbox-backdrop"
      role="dialog"
      aria-modal="true"
      aria-label={alt}
      onClick={onClose}
    >
      <button
        type="button"
        className="lightbox-close"
        onClick={onClose}
        aria-label="Fechar ampliação"
      >
        ×
      </button>
      <figure
        className="lightbox-figure"
        onClick={(event) => event.stopPropagation()}
      >
        <img className="lightbox-image" src={src} alt={alt} />
        {caption && <figcaption className="lightbox-caption">{caption}</figcaption>}
      </figure>
    </div>
  )
}