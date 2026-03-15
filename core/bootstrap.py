'''
Módulo de inicialização do sistema.
'''

import config.settings as settings
from config.logging_config import setup_logging
from pathlib import Path
import logging

debug_logger = logging.getLogger(__name__)

def create_dir(path: Path):
    '''
    Cria um diretório caso ele não exista.

    Logga em debug o resultado da operação.
    
    :param path: Caminho do diretório.
    '''
    try:
        path.mkdir(parents=True, exist_ok=True)
        debug_logger.info('Diretório %s criado/verificado com sucesso', path)
    except Exception as e:
        debug_logger.error('O diretório %s do sistema não pode ser criado ou verificado: %s', path, str(e))


def bootstrap():
    '''
    Inicializa e prepara o ambiente para o sistema.

    Logga em debug o resultado de todas as estapas da inicialização.
    '''
    # Incializa sistema de logs
    setup_logging()
    debug_logger.info('Sistema de log inicializado')

    # Inicializa pastas de arquivos do usuário
    create_dir(settings.ASSISTANT_DIR)
    create_dir(settings.MEDIA_DIR)
    create_dir(settings.WALLPAPER_DIR)
    create_dir(settings.APPS_DIR)