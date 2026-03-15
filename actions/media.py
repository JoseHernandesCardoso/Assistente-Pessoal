from config.settings import MEDIA_DIR
from models.action_models.action_result import ActionResult
from models.action_models.action_parameter import ActionParameter
from models.action_models.action import Action
import os

def open_media(name: str) -> ActionResult:
    '''
    Abre um arquivo de mídia, seja ele foto, vídeo, música, etc.

    O arqivo deve estar na pasta de arquivos do programa (*usuario*/Assistant/media_path).
    
    :param name: Nome do arquivo com extensão (ex: minha_música.mp3).
    :return: ActionResult com o status da operação.
    '''
    action_name = open_media.__name__

    media_path = MEDIA_DIR / name
    if not media_path.exists():
        return ActionResult(success=False,
                            message=f'Arquivo {name} não encontrado em {MEDIA_DIR}',
                            error="FileNotFoundError",
                            action=action_name)
    try:
        os.startfile(str(media_path))
        return ActionResult(success=True,
                            message=f'{name} aberto com sucesso!',
                            action=action_name)
    except Exception as e:
        return ActionResult(success=False,
                            message=f'Ocorreu um erro ao abrir {name}: {str(e)}',
                            error=str(e),
                            action=action_name)

PLAY_MEDIA_PARAMETERS = [
    ActionParameter(name='name', type=str, required=True, description='Nome do arquivo com extensão. Deve estar na pasta de arquivos do programa')
]

ACTIONS = [Action("open_media", open_media, PLAY_MEDIA_PARAMETERS, "Abre um arquivo de mídia (foto, vídeo, música, etc.) no reprodutor padrão do dispositivo")]