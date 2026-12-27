r"""PID de robô de verdade? (PC Paola 17/12: este arquivo faltava aqui.)

Sem ele, depois de reiniciar o PC um lock velho (ex.: rodar_fila.lock de 23/11, pid 9864) apontava para um
programa do Windows que ganhou o mesmo número (CrossDeviceResume.exe). A Central mostrava o POCO "Postando"
sem ninguém postar e o filtro achava que o celular estava ocupado.

e_robo(pid): o processo existe, está ativo e é python/pythonw.
lock_vivo(arq): o pid do lock é um robô E o processo nasceu antes do lock ser gravado (pid reaproveitado = morto).
"""
import ctypes
import os
from ctypes import wintypes

_k = ctypes.windll.kernel32
_k.OpenProcess.restype = wintypes.HANDLE
_k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
_k.CloseHandle.argtypes = [wintypes.HANDLE]
_k.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
_k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
_k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4


def _info(pid):
    """(ativo, nome_exe, criado_epoch) ou None."""
    try:
        pid = int(str(pid).strip())
    except Exception:
        return None
    if pid <= 0:
        return None
    h = _k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        code = wintypes.DWORD()
        ativo = bool(_k.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259
        buf = ctypes.create_unicode_buffer(1024)
        n = wintypes.DWORD(1024)
        nome = buf.value if _k.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(n)) else ''
        c, e, kk, u = (wintypes.FILETIME() for _ in range(4))
        criado = None
        if _k.GetProcessTimes(h, ctypes.byref(c), ctypes.byref(e), ctypes.byref(kk), ctypes.byref(u)):
            ft = (c.dwHighDateTime << 32) | c.dwLowDateTime
            criado = ft / 1e7 - 11644473600
        return ativo, os.path.basename(nome).lower(), criado
    finally:
        _k.CloseHandle(h)


def e_robo(pid):
    i = _info(pid)
    return bool(i and i[0] and 'python' in i[1])


def lock_vivo(arq, remover=True):
    """remover=True: apaga o lock morto (robôs); a Central chama com remover=False (só lê)."""
    try:
        pid = int(open(arq).read().strip())
        mtime = os.path.getmtime(arq)
    except Exception:
        return False
    i = _info(pid)
    vivo = bool(i and i[0] and 'python' in i[1]) and (i[2] is None or i[2] <= mtime + 5)
    if not vivo and remover:
        try:
            os.remove(arq)
        except OSError:
            pass
    return vivo
