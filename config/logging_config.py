'''
Módulo principal de configuração do sistema de logging

Existem dois loggers principais:
    - Debug: Focado em debugging e configurado no logger raiz. Sua configuração
             se propaga para os loggers de cada arquivo. Saída no arquivo debug.log.

    - Audit: Registro de auditoria das actions e isolado dos outros loggers. Sua
             saída é em formato JSON tanto no arquivo audit.log quanto no terminal.
'''

from config.settings import LOGS_DIR
import json
import logging
from logging.handlers import RotatingFileHandler

DEBUG_LOG_DIR = LOGS_DIR / 'debug'
DEBUG_LOG_FILE = DEBUG_LOG_DIR / 'debug.log'

AUDIT_LOG_DIR = LOGS_DIR / 'audit'
AUDIT_LOG_FILE = AUDIT_LOG_DIR / 'audit.log'

MAX_LOG_FILE_SIZE = 5*(10**6) # 5MB
BACKUP_LOGS_COUNT = 3
CHAR_ENCONDER = 'UTF-8'

STANDARD_LOG_RECORD = logging.LogRecord('', 0, '', 0, '', None, None)
class JsonAuditFormatter(logging.Formatter):
    '''Formater em padrão JSON para o sistema de log de auditoria'''

    def format(self, record: logging.LogRecord):
        log_dict = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }
        # Campos extars
        for key, value, in record.__dict__.items():
            if key not in STANDARD_LOG_RECORD.__dict__.keys():
                log_dict[key] = value
        
        return json.dumps(log_dict, ensure_ascii=False)


def setup_logging():
    '''
    Prepara e configura o ambiente para o sistema de logs
    '''
    # Criando pasta dos logs
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    DEBUG_LOG_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_LOG_DIR.mkdir(parents=True, exist_ok=True)

    # Configurando logger raiz para debug
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    root_handler = RotatingFileHandler(DEBUG_LOG_FILE, maxBytes=MAX_LOG_FILE_SIZE, backupCount=BACKUP_LOGS_COUNT, encoding=CHAR_ENCONDER)
    root_handler.setLevel(logging.DEBUG)
    debug_formatter = logging.Formatter("%(asctime)s | [%(name)s] %(levelname)s: %(message)s", datefmt='%d/%m/%Y %H:%M:%S', )
    root_handler.setFormatter(debug_formatter)

    if root_logger.hasHandlers():
        root_logger.handlers.clear()
    root_logger.addHandler(root_handler)


    # Configurando logger de auditoria isolado
    audit_logger = logging.getLogger('audit')
    audit_logger.setLevel(logging.INFO)

    audit_file_handler = RotatingFileHandler(AUDIT_LOG_FILE, maxBytes=MAX_LOG_FILE_SIZE, backupCount=BACKUP_LOGS_COUNT, encoding=CHAR_ENCONDER)
    audit_file_handler.setLevel(logging.INFO)
    audit_formatter = JsonAuditFormatter()
    audit_file_handler.setFormatter(audit_formatter)

    audit_console_handler = logging.StreamHandler()
    audit_console_handler.setLevel(logging.INFO)
    audit_console_handler.setFormatter(audit_formatter)

    if audit_logger.hasHandlers():
        audit_logger.handlers.clear()
    audit_logger.addHandler(audit_file_handler)
    audit_logger.addHandler(audit_console_handler)
    audit_logger.propagate = False
    