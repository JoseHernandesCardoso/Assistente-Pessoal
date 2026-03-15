'''
Módulo centralizador das configurações do sistema e consultor da .env
'''

from dotenv import load_dotenv
from pathlib import Path
import os

def get_required_env(var_name: str) -> str:
    '''
    Retorna o valor da variavel de ambiente solicitada.
    Se ela não existe, dispara um RuntimeError.
    
    :param var_name: Nome da variável de ambiente
    :return: Valor da variável de ambiente em forma de string
    '''
    value = os.getenv(var_name)
    if value is None:
        raise RuntimeError(f"{var_name} não está definida")
    
    return value

load_dotenv()

# Configs das dos diretórios do programa
ASSISTANT_DIR_NAME = get_required_env("ASSISTANT_DIR_NAME")
ASSISTANT_DIR = Path.home() / ASSISTANT_DIR_NAME
MEDIA_DIR = ASSISTANT_DIR / 'media'
WALLPAPER_DIR = ASSISTANT_DIR / 'wallpapers'
APPS_DIR = ASSISTANT_DIR / 'apps'
LOGS_DIR = Path('logs')

# Configs da API da OpenAI
OPENAI_API_KEY = get_required_env("OPENAI_API_KEY")
DEFAULT_LLM_MODEL = "gpt-4o-mini"
LLM_TEMPERATURE = 0.2
LLM_TIMEOUT = 30
LLM_MAX_TOKENS = 400
LLM_TOOL_CHOICE = "auto"
LLM_MAX_TOOL_CALLS = 5
