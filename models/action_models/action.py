from models.action_models.action_result import ActionResult
from models.action_models.action_parameter import ActionParameter
from typing import Callable, Any
from dataclasses import dataclass
import logging


# TODO: ADICIONAR NOVO CAMPO EM ACTIONS dir: path | None QUE INDICA O DIRETÓRIO DOS RECURSOS QUE A ACTION USA
# DIRETÓRIOS ESPECÍFICOS DE CADA ACTION (OU CONJUNTO DE ACTIONS) FICARÃO COMO RESPOSNABILIDADE DELA PRÓPRIA


debug_logger = logging.getLogger(__name__)

@dataclass
class Action:
    '''Uma função que o assistente é capaz de disparar'''
    name: str
    handler: Callable # Função que a Action é capaz de executar
    parameters: list[ActionParameter] # Lista com os metadados de cada parametro da Action
    description: str
    
    def _validate_arguments(self, **kwargs) -> dict[str, Any | None] | ActionResult:
        '''
        Valida e devolve os argumentos de entrada da action de acordo com as especificaçoes de cada parâmetro.

        Exclui argumentos inesperados.

        Se os valores forem inválidos, retorna um ActionResult.

        :param kwargs: Argumentos de entrada para validação
        :return: dicionário dos argumentos validados ou ActionResult com erro de validação.
        '''
        valid_arguments = dict()

        parameters_dict = ActParm_list_to_dict(self.parameters)
        for key, param in parameters_dict.items():
            argument = kwargs.get(key)

            if argument is None:
                if param.required:
                    return ActionResult(success=False,
                                        message='Um parâmetro obrigatório não foi informado',
                                        error=f'Required parameter {param.name} was not informed',
                                        action=self.name)
                else:
                    valid_arguments[key] = param.default
                    continue

            if not isinstance(argument, param.type):
                try:
                    argument = param.convert_type(argument)
                except:
                    return ActionResult(success=False,
                                        message='Um parâmetro informado possui tipo inválido',
                                        error=f'{param.name} requires type {str(param.type)}, not {str(type(argument))}',
                                        action=self.name)
            
            valid_arguments[key] = argument
            
        return valid_arguments

    def execute(self, **kwargs) -> ActionResult:
        '''
        Executa a funçao da action.
        
        :param kwargs: Argumentos requisitados para a execução da action.
        :return: ActionResult com os status e informações da execução.
        '''

        validation = self._validate_arguments(**kwargs)
        if isinstance(validation, ActionResult):
            result = validation
        else:
            result = self.handler(**validation)

            if not isinstance(result, ActionResult):
                debug_logger.error('%s não retornou uma ActionResult', self.name)
                raise ValueError('Esperava uma ActionResult')

        return result
    
    def openai_schema(self) -> dict:
        '''
        Monta e retorna um JSON da action segundo o padrão de tool calling schema da API da OpenAI. 
        '''
        # Monta object dos parâmetros da action
        properties = dict()
        required_param = list()
        for param in self.parameters:
            if param.required:
                required_param.append(param.name)

            properties[param.name] = {
                'type': python_to_json_type(param.type),
                'description': param.description
            }
        
        parameters = {
            'type': 'object',
            'properties': properties,
        }
        if len(required_param) != 0:
            parameters['required'] = required_param

        # Monta e retorna o JSON schema final
        schema = {
            'type': 'function',
            'function': {
                'name': self.name,
                'description': self.description,
                'parameters': parameters
            }
        }
        
        return schema
    

# Funções auxiliares
def ActParm_list_to_dict(lst: list[ActionParameter]) -> dict[str, ActionParameter]:
    '''
    Transforma uma lista de ActionParameter em um dicionário onde a chave é o nome do
    parâmetro e o valor o próprpio ActionParameter
    '''
    dictionary = dict()
    for act_parm in lst:
        dictionary[act_parm.name] = act_parm
    return dictionary

def python_to_json_type(python_type: type) -> str:
    '''
    Converte um python type para um JSON type.

    :param python_type: Tipo do python que será convertido.
    :return: String do tipo do JSON equivalente ao tipo do Python da entrada.
    '''
    json_type_equivalent = {
        str: 'string',
        int: 'integer',
        float: 'number',
        bool: 'boolean',
        list: 'array',
        dict: 'object'
    }

    json_type = json_type_equivalent[python_type]

    if json_type is None:
        raise ValueError("Tipo incompatível para a conversão")
    
    return json_type