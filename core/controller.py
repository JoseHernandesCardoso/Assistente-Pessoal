'''
Camada de intermédio entre LLM e actions
'''

from models.action_models.action_result import ActionResult
from core.action_registry import ActionRegistry
from typing import Any
import logging

debug_logger = logging.getLogger(__name__)
audit_logger = logging.getLogger('audit')

class Controller:
    '''Orquestra e interfaceia o acesso as actions em determidado ActionRegistry.'''
    _registry: ActionRegistry

    def __init__(self, registry: ActionRegistry):
        self._registry = registry
    
    def execute_action(self, action_name: str, call_id: str = 'none', **kwargs) -> ActionResult:
        '''
        Executa uma action no registro.

        A action também ganha um id de chamada.

        Logga em audit o inicio e o resultado da execução.
        Logga em debug os detalhes da execução.
        
        :param name: nome da action (ex: 'run_app').
        :param call_id: id de chamada da Action. Default = 'none'.
        :param kwargs: argumentos da action (ex: name='chrome.exe').
        :return: ActionResult com os resultados da chamada.
        '''
        action = self._registry.get(action_name)

        audit_logger.info('Iniciando execução da action', extra={'action': action_name})

        if action is None:
            result = ActionResult(success=False,
                                  message=f'A ação "{action_name}" não existe',
                                  error='ActionDoNotExist',
                                  action=action_name)
            
            debug_logger.warning('Tentativa de execução de action desconhecida (%s)', result.action)

        else:
            try:
                debug_logger.info('Executando action "%s" com argumentos %s', action_name, str(kwargs))
                result = action.execute(**kwargs)

                if result.success:
                    debug_logger.info('"%s" executada com sucesso', result.action)
                else:
                    debug_logger.warning('Action "%s" falhou: %s', result.action, result.error)


            except Exception as e:
                result = ActionResult(success=False,
                                      message='Houve um erro desconhecido',
                                      error=str(e),
                                      action=action_name)
                
                debug_logger.warning('Action "%s" falhou com um erro desconhecido: %s', result.action, result.error)

        audit_logger.info('Action finzalizada', extra={'action': result.action, 'succes': result.success, 'error': result.error})
        result.call_id = call_id
        return result
    
    def list_tool_schemas(self) -> list[dict[str, Any]]:
        '''
        Retorna a lista de tool schemas das actions no padrão da API da OpenAI
        '''
        return self._registry.list_schemas()