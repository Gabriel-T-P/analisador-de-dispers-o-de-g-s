import type { ServerStatus } from './useServerStatus'
import { API_BASE } from './config'

type ServerStatusPanelProps = {
  status: ServerStatus
  errorMessage: string | null
  onWake: () => void
}

export function ServerStatusPanel({
  status,
  errorMessage,
  onWake,
}: ServerStatusPanelProps) {
  const { label, detail, tone } = statusCopy(status, errorMessage)

  return (
    <div className={`server-status server-status--${tone}`}>
      <div className="server-status-row">
        <span className="server-status-dot" aria-hidden />
        <div className="server-status-text">
          <div className="server-status-label">{label}</div>
          <div className="server-status-detail">{detail}</div>
          <div className="server-status-api">
            API: <code>{API_BASE}</code>
          </div>
        </div>
      </div>
      <button
        type="button"
        className="btn-secondary"
        disabled={status === 'checking' || status === 'ready'}
        onClick={onWake}
      >
        {status === 'checking'
          ? 'Conectando…'
          : status === 'ready'
            ? 'Servidor ativo'
            : 'Acordar servidor'}
      </button>
    </div>
  )
}

function statusCopy(
  status: ServerStatus,
  errorMessage: string | null,
): { label: string; detail: string; tone: 'ok' | 'wait' | 'bad' } {
  switch (status) {
    case 'ready':
      return {
        label: 'Servidor pronto',
        detail:
          'O backend está ativo. Você pode executar a análise da sequência.',
        tone: 'ok',
      }
    case 'checking':
      return {
        label: 'Servidor iniciando',
        detail:
          'Aguardando resposta do backend. No plano gratuito (Render), isso pode levar até cerca de 1 minuto após inatividade.',
        tone: 'wait',
      }
    case 'error':
      return {
        label: 'Servidor indisponível',
        detail:
          errorMessage ??
          'Não foi possível alcançar o backend. Use “Acordar servidor” antes da demonstração.',
        tone: 'bad',
      }
  }
}