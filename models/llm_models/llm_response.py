'''
Módulo com os padrões internos das respostas geradas pelo LLM.
'''

from typing import Any
from dataclasses import dataclass
import json

@dataclass
class ToolCall:
    '''
    Uma chamada de função interna solicitada pelo LLM.
    '''
    id: str
    tool_name: str # nome 
    arguments: dict[str, Any]

class LLMResponse:
    '''
    Resposta parseada do LLM.
    '''
    message: str | None = None
    tool_calls: list[ToolCall] = []
    finish_reason: str

    def to_llm_message(self) -> dict[str, Any]:
        '''
        Retorna o LLMResponse no modelo de mensagens para histórico do LLM.
        '''
        history_model: dict[str, Any] = {
            "role": "assistant"
        }

        if self.message is not None:
            history_model["content"] = self.message

        if len(self.tool_calls) > 0:
            history_model["tool_calls"] = []
            
            for call in self.tool_calls:
                history_model["tool_calls"].append({
                    "id": call.id,
                    "type": "function",
                    "function": {"name": call.tool_name, "arguments": json.dumps(call.arguments, ensure_ascii=False)}
                })
        
        return history_model