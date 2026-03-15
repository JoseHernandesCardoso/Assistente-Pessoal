'''
Módulo responsável por parsear respostas cruas do LLM, ou seja,
transforma as respostas do LLM no padrão interno do programa.
'''

from models.llm_models.llm_response import LLMResponse, ToolCall
from openai.types.chat.chat_completion import ChatCompletion
import json
import logging

debug_logger = logging.getLogger(__name__)

def parse_llm_response(raw_response: ChatCompletion) -> LLMResponse:
    '''
    Transforma a resposta do agente de IA em um objeto LLMResponse.

    logga: 
        - e sobe SystemError se não houver nenhuma choice na entrada;
        - e ignora tool calls com schemas errados;
        - erros desconhecidos;
        - consumo de tokens.
    
    :param raw_response: resposta direta do modelo com estrutura JSON.
    :return: Objeto padronizado com as informações extraidas da entrada.
    '''
    choices = raw_response.choices
    if len(choices) == 0:
        error_message = 'LLM não retornou nenhuma choice'
        debug_logger.error(error_message)
        raise SystemError(error_message)

    finish_reason = choices[0].finish_reason
    message = choices[0].message
    content = message.content
    tool_calls = message.tool_calls

    tool_call_list: list[ToolCall] = []
    if tool_calls is not None:
        for call in tool_calls:
            if call.type != 'function': continue

            call_id = call.id
            func_name = call.function.name
            try:
                func_args = json.loads(call.function.arguments)
                tool_call_list.append(ToolCall(call_id, func_name, func_args))
            except json.JSONDecodeError:
                debug_logger.error('LLM gerou JSON inválido para "%s". Tool call IGNORADA', func_name)
                continue
            except Exception as e:
                debug_logger.error('Houve um erro desconhecido na extração dos argumentos de um tool call: %s', str(e))

    # Log de consumo de tokens
    usage = raw_response.usage
    if usage is not None:
        prompt_tokens = usage.prompt_tokens
        completion_tokens = usage.completion_tokens
        total_tokens = usage.total_tokens
        debug_logger.info('Interação com LLM consumiu %s tokens (prompt = %s; completion = %s)',
                          total_tokens, prompt_tokens, completion_tokens)
    else:
        debug_logger.warning('LLM não informou consumo de tokens da interação')

    response = LLMResponse()
    response.message = content
    response.tool_calls = tool_call_list
    response.finish_reason = finish_reason
    return response