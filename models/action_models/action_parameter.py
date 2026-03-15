from typing import Any
from dataclasses import dataclass

@dataclass
class ActionParameter:
    '''Metadados de um parametro de uma action'''
    name: str
    type: type
    required: bool
    description: str
    default: Any | None = None # Valor padrão

    def convert_type(self, value: Any) -> Any:
        '''
        Converte um valor para o tipo do parâmetro.

        Levanta TypeError se não conseguir fazer a conversão.
        
        :param value: Valor a ser convertido
        :return: Retorna o valor convertido.
        '''
        if isinstance(value, str) and self.type is bool:
            bool_string = value.strip().lower()
            if bool_string == 'true':
                return True
            elif bool_string == 'false':
                return False
            else:
                raise TypeError
        
        else:
            return self.type(value)
    
