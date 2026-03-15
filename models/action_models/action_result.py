from dataclasses import dataclass

@dataclass
class ActionResult:
    '''Status e informações da execução de uma action'''
    success: bool
    message: str
    action: str
    call_id: str | None = None
    error: str | None = None
    data: dict | None = None
