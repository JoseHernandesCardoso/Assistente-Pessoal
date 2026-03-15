'''
Camada de agrupamento e centralização das actions
'''

from models.action_models.action import Action
from actions import ACTIONS
from typing import Any
import logging

debug_logger = logging.getLogger(__name__)

class ActionRegistry:
    '''Interface de registro e acesso as actions do sistema.'''
    _actions: dict[str, Action] # Registro das actions no padrão {action_name: Action}

    def __init__(self):
        self._actions = {}
        for action in ACTIONS:
            self.register(action)
    
    def register(self, action: Action):
        '''
        Adiciona uma nova action no registro.

        Logga a nova action registrada no logger de debug.
        
        :param action: Nova action para ser registrada.
        '''
        self._actions[action.name] = action
        debug_logger.info('Action %s carregada com sucesso', action.name)


    def get(self, action_name: str) -> Action | None:
        '''
        Busca uma determinada action no registro.
        
        Se existir, retorna a própria action. Se não existir, retorna None.
        
        :param action_name: Nome da action buscada.
        :return: action desejada (existe) ou None (não existe).
        '''
        return self._actions.get(action_name)
    
    def list_schemas(self) -> list[dict[str, Any]]:
        '''
        Retorna uma lista dos schemas das actions baseados no padrão da API da OpenAI.
        
        :return: Lista dos schemas de todas as actions registradas.
        '''
        schemas = []
        for action in self._actions.values():
            schemas.append(action.openai_schema())
        return schemas