from llm.parser import parse_llm_response
from core.controller import Controller
from models.llm_models.llm_response import LLMResponse, ToolCall
from models.action_models.action_result import ActionResult
from config.prompts import SYSTEM_PROMPT
from openai import OpenAI
from openai.types.chat import ChatCompletion
from typing import Any
import json

class LLMClient:
    '''
    Cliente responsável por intermediar a comunicação com o LLM
    '''
    _client: OpenAI
    _model: str
    _timeout: int
    _tool_choice: str
    _max_tokens: int
    _max_tool_calls: int
    _temperature: float
    _tools: list[dict]
    _system_prompt: dict
    _controller: Controller
    
    def __init__(self, controller: Controller, api_key: str, model: str, timeout: int, tool_choice: str,
                 max_tokens: int, max_tool_calls: int, temperature: float):
        # Configurações de interação com LLM
        self._client = OpenAI(api_key=api_key)
        self._model = model
        self._timeout = timeout
        self._tool_choice = tool_choice
        self._max_tokens = max_tokens
        self._max_tool_calls = max_tool_calls
        self._temperature = temperature
        self._system_prompt = {"role": "system", "content": SYSTEM_PROMPT}

        # Configurações do sistema
        self._controller = controller
        self._tools = controller.list_tool_schemas()

    def generate_response(self, user_input: str) -> LLMResponse:
        '''
        Recebe um input em linguagem natural e gera uma resposta do LLM.

        Segue o seguinte ciclo para gerar a resposta:

            input -> histórico -> chamada LLM -> histórico -> tem tool call -> executa -> histórico -> chamada LLM final -> histórico + output
                                                          \
                                                           -> não tem tool call -> output da chamada anterior

        A quantidade de actions que pode ser executada é limitada pelo atributo self._max_tool_calls.

        :param user_input: Entrada em linguagem natural.
        :return: Resposta parseada da última chamada do LLM.
        '''
        message_history: list[dict[str, Any]] = [self._system_prompt]
        
        # Envia mensagem da entrada e trata resposta
        user_message = {
            "role": "user",
            "content": user_input
        }
        message_history.append(user_message)
        
        llm_raw_response = self._call_llm(message_history)
        llm_parsed_response = parse_llm_response(llm_raw_response)
        llm_message_model_response = llm_parsed_response.to_llm_message()
        message_history.append(llm_message_model_response)
        
        # Executa actions
        tool_call_count = 0
        for call in llm_parsed_response.tool_calls:
            if tool_call_count == self._max_tool_calls:
                break

            tool_result = self._call_tool(call)
            result_message = self._to_tool_result_model(tool_result)
            message_history.append(result_message)
            tool_call_count += 1
        
        # Se houve tool call, gera nova resposta final baseado do resultado das tools
        if llm_parsed_response.tool_calls:
            final_llm_raw_response = self._call_llm(message_history)
            final_llm_parsed_response = parse_llm_response(final_llm_raw_response)
            message_history.append(final_llm_parsed_response.to_llm_message())
        
        # Se houve apenas mensagem, resposta final é a mesma do inicio
        else:
            final_llm_parsed_response = llm_parsed_response
     
        return final_llm_parsed_response
    
    def _call_llm(self, message_history: list[dict[str, Any]]) -> ChatCompletion:
        '''
        Faz uma chamada ao LLM.

        Os parâmetros de controle do LLM são os mesmos dos atributos da classe.

        :param message_history: Histórico de mensagens que o LLM se baseia para gerar a resposta.
        :return: Resposta do LLM crua.
        '''
        response = self._client.chat.completions.create(model=self._model,
                                                        messages=message_history,
                                                        tools=self._tools,
                                                        timeout=self._timeout,
                                                        tool_choice=self._tool_choice,
                                                        max_tokens=self._max_tokens,
                                                        temperature=self._temperature) #type: ignore
        return response

    def _call_tool(self, tool_call: ToolCall) -> ActionResult:
        '''
        Executa uma action solicitada pelo LLM.

        :param tool_call: Chamada de tool tratada no padrão do programa.
        :return: Resultado e status da execução da action.
        '''
        result = self._controller.execute_action(tool_call.id, tool_call.tool_name, **tool_call.arguments)
        return result

    def _to_tool_result_model(self, result: ActionResult) -> dict[str, Any]:
        '''
        Transforma uma ActionResult em um resultado de tool calling para o LLM.

        :param result: Resultado de entrada.
        :return: Tool result no padrão esperado pelo LLM.
        '''
        tool_result: dict[str, Any] = {
            "role": "tool",
            "tool_call_id": result.call_id,
            "content": json.dumps({"success": result.success, "message": result.message})
        }
        return tool_result