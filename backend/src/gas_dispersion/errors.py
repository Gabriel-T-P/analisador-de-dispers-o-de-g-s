class ConfigurationError(ValueError):
    """YAML inválido ou parâmetros fora do contrato."""


class InvalidRoiError(ValueError):
    """ROI incompatível com o frame."""


class InvalidGridError(ValueError):
    """Máscara incompatível com a grade ou K inválido."""


class InvalidTemporalError(ValueError):
    """Agregação temporal inválida (entrada vazia ou shapes incompatíveis)."""


class InvalidMetricsError(ValueError):
    """Entrada inválida para métricas de área."""


class VideoIOError(OSError):
    """Não foi possível abrir vídeo ou sequência de frames."""


class PipelineNotImplementedError(NotImplementedError):
    """Etapa do pipeline ainda não implementada."""