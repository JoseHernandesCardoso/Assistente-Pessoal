'''
Implementação de troca de papel de parede exclusiva para Windows.
'''

import ctypes

# Carregando DLL
user32 = ctypes.windll.user32

# Deifinido tipo do retorno e dos argumentos da função
user32.SystemParametersInfoW.restype = ctypes.c_bool
user32.SystemParametersInfoW.argtypes = [
        ctypes.c_uint,
        ctypes.c_uint,
        ctypes.c_void_p,
        ctypes.c_uint
]

SPI_SETDESKTOPWALLPAPER = 0x0014
SPIF_UPDATEINFILE = 0x01
SPIF_SENDCHANGE = 0x02

def change_wallpaper(path: str) -> bool:
    '''
    Altera o papel de parede do sistema
    
    :param path: caminho absoluto da imagem
    :return: True, se tudo está certo. False, se houve um erro
    '''
    status = user32.SystemParametersInfoW(
        SPI_SETDESKTOPWALLPAPER,
        0,
        ctypes.c_wchar_p(path),
        SPIF_UPDATEINFILE | SPIF_SENDCHANGE
    )

    return status
