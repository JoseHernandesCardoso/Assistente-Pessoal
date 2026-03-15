'''
Camada principal responsável por centralizar as funcionalidades que o LLM pode disparar a pedido do usuário.

Todas as funções desse módulo que o LLM pode chamar são chamadas de actions e são disponibilizadas ao sistema
por meio de um tipo de mesmo nome (consulte o módulo models) que contém os metadados de cada action.

Para encontrar os contratos e padrões internos da camada, consulte models/action_models 

Todas os arquivos contendo actions devem possuir uma lista chamada ACTIONS com todas as actios já no formato
da classe para que o sistema possa encontra-las.
'''

from .apps import ACTIONS as APPS_ACTIONS
from .media import ACTIONS as MEDIA_ACTIONS
from .wallpaper import ACTIONS as WALLPAPER_ACTIONS

ACTIONS = [
    *APPS_ACTIONS,
    *MEDIA_ACTIONS,
    *WALLPAPER_ACTIONS
]