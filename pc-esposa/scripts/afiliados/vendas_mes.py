"""Vendas do último mês de cada produto (a dona 11/12: "pelo menos vendas no último mês, como sempre fizemos").

Fonte: as fotos da varredura da nuvem (produto-campeao/afiliados/snapshots/*.json no clone do Fabrica-ugc,
{itemId: [vendidos, preço, comissão]}, uma a cada poucas horas desde 10/11). Grátis, sem API.
Grava Central Esposa/vendas_recentes.json (o formato que o conferir_afiliados.vendas_recentes() lê):
  {"gerado": ..., "itens": {itemId: [total, v7, v3, primeira_vez, v30, dias_cobertos]}}
v30 = vendidos na foto mais nova - vendidos na foto mais antiga dos últimos 30 dias (None se o produto só
aparece em 1 foto). dias_cobertos = distância entre essas duas fotos.
Antes de ler, traz as fotos novas do GitHub (git fetch + checkout só da pasta snapshots); sem git, usa as que tem.
"""
import datetime, glob, json, os, subprocess, sys

DIAS = 30
REPOS = [os.environ.get('FABRICA_UGC') or '',
         os.path.expandvars(r'%USERPROFILE%\Desktop\CENTRAL Aguiiar-lar\Fabrica-ugc'),
         os.path.expandvars(r'%USERPROFILE%\Desktop\Fabrica-ugc'), r'C:\horst\Fabrica-ugc']
SNAP_REL = os.path.join('produto-campeao', 'afiliados', 'snapshots')
DRIVE = next((f'{l}:\\{r}\\Central Esposa' for l in 'GHIJKLMNOPQRSTUVWXYZDEF' for r in ('Meu Drive', 'My Drive')
              if os.path.isdir(f'{l}:\\{r}\\Central Esposa')), r'G:\Meu Drive\Central Esposa')
SAIDA = os.path.join(DRIVE, 'vendas_recentes.json')
LOCAL = r'C:\horst\tablet\afiliados\vendas_recentes.json'  # cópia local (o Drive pode estar sincronizando)


def log(m):
    print(f'{datetime.datetime.now():%Y-%m-%d %H:%M:%S} [vendas_mes] {m}', flush=True)


def repo():
    return next((r for r in REPOS if r and os.path.isdir(os.path.join(r, SNAP_REL))), None)


def atualizar_fotos(r):
    git = 'git'
    for g in (r'C:\Program Files\Git\cmd\git.exe', r'C:\Program Files (x86)\Git\cmd\git.exe'):
        if os.path.exists(g):
            git = g
    kw = dict(cwd=r, capture_output=True, text=True, timeout=180, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    try:
        subprocess.run([git, 'fetch', 'origin', 'main'], **kw)
        subprocess.run([git, 'checkout', 'origin/main', '--', SNAP_REL.replace('\\', '/')], **kw)
    except Exception as e:
        log(f'(git não trouxe fotos novas: {e!r}; uso as que tenho)')


def gerar(puxar=True):
    r = repo()
    if not r:
        log('clone do Fabrica-ugc não achado: vendas_recentes.json não gerado')
        return None
    if puxar:
        atualizar_fotos(r)
    fotos = sorted(glob.glob(os.path.join(r, SNAP_REL, '*.json')))
    agora = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    def quando(f):
        return datetime.datetime.strptime(os.path.basename(f)[:15], '%Y%m%dT%H%M%S')
    primeira = {}  # itemId -> data da 1ª foto em que aparece (qualquer idade)
    serie = {}     # itemId -> [(t, vendidos)] das fotos dos últimos DIAS
    for f in fotos:
        t = quando(f)
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        recente = (agora - t).days < DIAS + 1
        for k, v in d.items():
            primeira.setdefault(k, t)
            if recente:
                try:
                    serie.setdefault(k, []).append((t, int(v[0] or 0)))
                except Exception:
                    pass
    itens = {}
    for k, s in serie.items():
        t1, n1 = s[-1]
        def ganho(dias):
            ini = [x for x in s if (t1 - x[0]).total_seconds() <= dias * 86400]
            return n1 - ini[0][1] if len(ini) > 1 and ini[0][0] < t1 else None
        t0 = s[0][0]
        itens[k] = [n1, ganho(7), ganho(3), f'{primeira[k]:%Y-%m-%d}', ganho(DIAS),
                    round((t1 - t0).total_seconds() / 86400, 1)]
    dados = {'gerado': f'{datetime.datetime.now():%Y-%m-%d %H:%M}', 'fotos': len(fotos),
             'janela_dias': DIAS, 'itens': itens}
    for destino in (LOCAL, SAIDA):
        try:
            tmp = destino + '.tmp'
            json.dump(dados, open(tmp, 'w', encoding='utf-8'), separators=(',', ':'))
            os.replace(tmp, destino)
        except Exception as e:
            log(f'(não gravei {destino}: {e!r})')
    vendeu = sum(1 for v in itens.values() if (v[4] or 0) > 0)
    log(f'{len(itens)} produtos com histórico ({len(fotos)} fotos); {vendeu} venderam no último mês')
    return dados


if __name__ == '__main__':
    gerar(puxar='--sem-git' not in sys.argv)
