r"""Guardião do filtro do celular1 (Poco azul). Paola 16/12: "não deixa desligar sozinho sem eu querer".

Motivo: em 16/12 16:48 o PC desligou sem aviso (Kernel-Power 41) e, ao voltar, ninguém religou o filtro.

A cada 2 min religa o filtro (ligar_aparelho.cmd celular1, o mesmo do botão Ligar da Central) quando:
- não há rodar_candidatos/conferir vivo no celular1;
- NÃO existe afiliados\PARAR nem afiliados\PARAR_celular1 (= a Paola mandou parar: respeita);
- o assistir do Kevin não está usando o celular1; a fila de postagem não está nele;
- o celular1 aparece no adb;
- a última parada NÃO foi captcha/login nem META (captcha é com a Paola; nunca burlar);
  "lista acabou" só religa se chegaram candidatos novos.
Parada vazia = o processo morreu (PC desligou, travou): religa.
Nunca mata nada.
"""
import datetime, os, subprocess, sys, time

BASE = r'C:\horst\tablet'
PASTA = os.path.join(BASE, 'afiliados')
ID = 'celular1'
LOG = os.path.join(PASTA, 'guardiao_filtro.log')
ADB = os.path.join(BASE, 'platform-tools', 'adb.exe')
SEM_JANELA = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
sys.path.insert(0, BASE)
sys.path.insert(0, PASTA)


def log(m):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(f'{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {m}\n')


def vivo(arq):
    if not os.path.exists(arq):
        return False
    try:  # pergunta ao Windows (sem tasklist: o texto em português quebrava a leitura)
        import ctypes
        pid = int(open(arq).read().strip())
        k = ctypes.windll.kernel32
        k.OpenProcess.restype = ctypes.c_void_p
        k.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
        k.CloseHandle.argtypes = [ctypes.c_void_p]
        h = k.OpenProcess(0x1000, False, pid)
        if not h:
            return False
        try:
            c = ctypes.c_ulong()
            if not (k.GetExitCodeProcess(h, ctypes.byref(c)) and c.value == 259):
                return False
        finally:
            k.CloseHandle(h)
        try:  # pid reaproveitado por outro programa = morto
            s = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, timeout=15,
                               creationflags=SEM_JANELA).stdout.decode('cp850', 'ignore').lower()
            return 'python' in s
        except Exception:
            return True
    except Exception:
        return False


def serial():
    """USB se estiver no adb; senão o Wi-Fi do aparelhos.json (tenta adb connect)."""
    import json
    try:
        c = json.load(open(os.path.join(BASE, 'aparelhos.json'), encoding='utf-8-sig')).get(ID, {})
    except Exception:
        c = {}
    try:
        lista = subprocess.run([ADB, 'devices'], capture_output=True, text=True, timeout=20, creationflags=SEM_JANELA).stdout
    except Exception:
        return None
    online = {l.split()[0] for l in lista.splitlines()[1:] if l.strip().endswith('device')}
    if c.get('usb') in online:
        return c['usb']
    w = c.get('wifi')
    if w and ':' in w and '<' not in w:
        subprocess.run([ADB, 'connect', w], capture_output=True, timeout=20, creationflags=SEM_JANELA)
        lista = subprocess.run([ADB, 'devices'], capture_output=True, text=True, timeout=20, creationflags=SEM_JANELA).stdout
        if any(l.startswith(w) and l.strip().endswith('device') for l in lista.splitlines()):
            return w
    return None


def parada():
    try:
        return open(os.path.join(PASTA, f'parada_{ID}.txt'), encoding='utf-8').read().strip()
    except OSError:
        return ''


def erro_de_tela():
    """A última parada foi 'PAROU: N produtos seguidos com erro' sem captcha/login/PIN nas últimas linhas do log?"""
    try:
        with open(os.path.join(PASTA, 'conferir_afiliados.log'), 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 6000))
            fim = f.read().decode('utf-8', 'ignore').lower()
    except OSError:
        return False
    i = fim.rfind('parou:')
    if i < 0 or 'produtos seguidos com erro' not in fim[i:i + 120]:
        return False
    antes = '\n'.join([l for l in fim[:i].splitlines() if '[candidatos]' not in l][-15:])  # as 3 tentativas antes do PAROU
    return not any(k in antes for k in ('captcha', 'login', ' pin', 'bloque', 'verifica'))


RELIGAS_TELA = []  # horários em que religuei depois de erro de tela


def tem_novos():
    try:
        import vigia_candidatos as v
        v.COMISSAO_MIN = 0
        return bool(v.novos())
    except Exception:
        return True


def checar():
    if os.path.exists(os.path.join(PASTA, 'PARAR')) or os.path.exists(os.path.join(PASTA, f'PARAR_{ID}')):
        return 'PARAR (a Paola mandou parar)'
    if vivo(os.path.join(PASTA, f'candidatos_{ID}.lock')) or vivo(os.path.join(PASTA, f'conferir_{ID}.lock')):
        return None  # rodando
    for lk in (os.path.join(BASE, f'rodar_fila_{ID}.lock'), os.path.join(BASE, 'rodar_fila.lock')):
        if vivo(lk):
            return 'fila de postagem no celular1'
    try:
        import assistir_uso
        if assistir_uso.assistir_usa(ID):
            return 'assistir do Kevin no celular1'
    except Exception:
        pass
    p = parada()
    if p.startswith('captcha') and erro_de_tela():
        # Paola 17/12: "não deixe parar de novo". Parou por 3 produtos seguidos com erro de tela (ex.: celular
        # ficou no Instagram, página não abriu) e NÃO por captcha/login: espera 3 min e religa.
        # 17/12 08:19: a Shopee parou de carregar as páginas (tela cinza) depois de ~380 produtos na madrugada.
        # Se o erro se repete, religar a cada 3 min só insiste: espera cada vez mais (3, 15, 30, 60 min).
        agora = time.time()
        RELIGAS_TELA[:] = [t for t in RELIGAS_TELA if agora - t < 3 * 3600]
        espera = (180, 900, 1800, 3600)[min(len(RELIGAS_TELA), 3)]
        if agora - os.path.getmtime(os.path.join(PASTA, f'parada_{ID}.txt')) < espera:
            return f'erro de tela: esperando {espera // 60} min para religar'
        RELIGAS_TELA.append(agora)
        p = ''
    if p.startswith('captcha') or 'META' in p:
        return f'parada "{p}" (precisa da Paola)'
    if p == 'normal: lista acabou' and not tem_novos():
        return 'lista acabou, sem candidatos novos'
    s = serial()
    if not s:
        return 'celular1 não conectado no adb'
    env = dict(os.environ, HORST_ADB_SERIAL=s, PYTHONIOENCODING='utf-8')
    subprocess.Popen(['cmd', '/c', os.path.join(PASTA, 'ligar_aparelho.cmd'), ID], cwd=BASE, env=env,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=SEM_JANELA)
    log(f'filtro estava desligado (parada="{p or "processo morreu"}") — religado no {s}')
    time.sleep(180)
    return None


def main():
    trava = os.path.join(PASTA, 'guardiao_filtro.lock')
    if vivo(trava):
        return
    open(trava, 'w').write(str(os.getpid()))
    log('guardião iniciado')
    ultimo = None
    while True:
        try:
            motivo = checar()
            if motivo and motivo != ultimo:
                log(f'não religo: {motivo}')
            ultimo = motivo
        except Exception as e:
            log(f'erro: {e!r}')
        time.sleep(120)


if __name__ == '__main__':
    main()
