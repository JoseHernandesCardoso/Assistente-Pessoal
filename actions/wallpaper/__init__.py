from config.settings import WALLPAPER_DIR
from models.action_models.action_result import ActionResult
from models.action_models.action_parameter import ActionParameter
from models.action_models.action import Action
from .windows import change_wallpaper

def set_wallpaper(file_name: str) -> ActionResult:
    '''
    Define um novo papel de parede no sistema.

    O arquivo deve estar presente na pasta de arquivos do programa (*usuario*/Assistant/wallpapers).
    
    :param file_name: Nome da imagem com extensão (ex: WindowsXP_Classic.jpg).
    :return: ActionResult com os status da operação.
    '''
    action_name = set_wallpaper.__name__

    image_path = WALLPAPER_DIR / file_name
    if not image_path.exists():
        return ActionResult(success=False,
                            message=f'Arquivo {file_name} não encontrado em {WALLPAPER_DIR}',
                            error="FileNotFoundError",
                            action=action_name)
    try:
        # Caminho absoluto para evitar possíveis erros
        image_path = image_path.resolve()
        status = change_wallpaper(str(image_path))
        
        if not status:
            result = ActionResult(success=False,
                                  message='Ocorreu um erro desconhecido ao mudar o plano de fundo',
                                  error="Unknown error with SystemParamtersInfoW",
                                  action=action_name)
        else:
            result = ActionResult(success=True,
                                  message='Papel de parede alterado com sucesso',
                                  action=action_name)
    except Exception as e:
        result = ActionResult(success=False,
                              message=f'Ocorreu um erro na troca do papel de parede: {str(e)}',
                              error=str(e),
                              action=action_name)
    
    return result

SET_WALLPAPER_PARAMETERS = [
    ActionParameter(name='file_name', type=str, required=True, description='Nome do arquivo com extensão.')
]

ACTIONS = [Action("set_wallpaper", set_wallpaper, SET_WALLPAPER_PARAMETERS, "Altera o plano de fundo do sistema para um que esteja na pasta de arquivos do programa.")]