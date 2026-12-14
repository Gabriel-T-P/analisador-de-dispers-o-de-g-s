import { useCallback, useEffect, useRef, useState } from 'react'
import { checkHealth } from './api'

export type ServerStatus = 'checking' | 'ready' | 'error'

export function useServerStatus(options?: { checkOnMount?: boolean }) {
  const checkOnMount = options?.checkOnMount ?? true
  const [status, setStatus] = useState<ServerStatus>(
    checkOnMount ? 'checking' : 'error',
  )
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const attemptRef = useRef(0)

  const wakeServer = useCallback(async () => {
    const attempt = ++attemptRef.current
    setStatus('checking')
    setErrorMessage(null)
    try {
      await checkHealth()
      if (attempt === attemptRef.current) {
        setStatus('ready')
      }
    } catch (err) {
      if (attempt !== attemptRef.current) return
      setStatus('error')
      setErrorMessage(
        err instanceof Error
          ? err.message
          : 'Não foi possível contactar o servidor.',
      )
    }
  }, [])

  useEffect(() => {
    if (checkOnMount) {
      void wakeServer()
    }
  }, [checkOnMount, wakeServer])

  return { status, errorMessage, wakeServer, isReady: status === 'ready' }
}