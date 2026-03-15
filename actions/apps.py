from config.settings import APPS_DIR
from models.action_models.action_result import ActionResult
from models.action_models.action_parameter import ActionParameter
from models.action_models.action import Action
import os

def run_app(app_name: str) -> ActionResult:
    '''
    Executa um aplicativo.

    O aplicativo (ou atalho) deve estar na pasta de arquivos do programa (*usuario*/Assistant/apps).
    
    :param app_name: Nome do aplicativo com extenção (ex: League of Legends.lnk).
    :return: ActionResult com os status da operação.
    '''
    action_name = run_app.__name__

    app_path = APPS_DIR / app_name
    if not app_path.exists():
        return ActionResult(success=False,
                            message=f'Arquivo {app_name} não encontrado em {APPS_DIR}',
                            error="FileNotFoundError",
                            action=action_name)

    try:
        os.startfile(str(app_path))
        result = ActionResult(success=True,
                              message=f'{app_name} executado com sucesso!',
                              action=action_name)
    except Exception as e:
        result = ActionResult(success=False,
                              message=f'Ocorreu um erro na execução de {app_name}: {str(e)}',
                              error=str(e),
                              action=action_name)
    
    return result


RUN_APP_PARAMETERS = [
    ActionParameter(name='app_name', type=str, required=True, description='Nome do aplicativo com extensão.')
    ]

ACTIONS = [Action("run_app", run_app, RUN_APP_PARAMETERS, "Executa um aplicativo na pasta de arquivos do programa")]