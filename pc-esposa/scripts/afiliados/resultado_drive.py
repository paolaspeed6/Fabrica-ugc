"""Filtro do PC -> Tinder (a dona, 25/11: "a parte da Central que escolhe os produtos não está sincronizada com o Tinder").
Lê afiliados\\conferidos.csv e grava a última decisão de cada produto em <Drive>\\Central Esposa\\filtro_resultado.json.
A rotina da nuvem (central_drive.py filtro) lê esse arquivo e atualiza o Tinder: "descarta" sai do Escolher,
"aprovado" sobe para o topo com selo (⭐ = prioridade). Chamado pelo conferir_afiliados.py depois de cada produto.
"""
import csv, json, os, time
from ponte_candidatos import DRIVE

PASTA = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(PASTA, 'conferidos.csv')
_ult = [0.0]


def _valida_desde():
    """Início da régua atual (regua_filtro.json valida_desde); antes disso a contagem de vídeos não era confiável."""
    try:
        return str(json.load(open(os.path.join(PASTA, 'regua_filtro.json'), encoding='utf-8')).get('valida_desde') or '2026-12-09 18:46')
    except Exception:
        return '2026-12-09 18:46'


DESLIGADO = True  # Kevin 10/12: "não uso mais o Tinder": a API vai direto para o filtro. Nada é enviado ao Tinder.


def exportar(forcar=False):
    if DESLIGADO:
        return
    if not forcar and time.time() - _ult[0] < 60:  # no máximo 1 vez por minuto
        return
    _ult[0] = time.time()
    if not os.path.isdir(DRIVE) or not os.path.exists(CSV):
        return
    r = {}
    desde = _valida_desde()
    for l in csv.DictReader(open(CSV, encoding='utf-8-sig'), delimiter=';'):
        d, i = (l.get('decisao') or ''), (l.get('itemId') or '').strip().split('.')[-1]  # "loja.item" = "item"
        if not (i and d in ('aprovado', 'descarta', 'revisar')):
            continue
        v, p = (l.get('videos') or '').strip(), l.get('prioridade') or ''
        if d == 'aprovado':
            # Kevin 10/12: o robô antigo parava de contar no 4º vídeo e gravava "4" (= 4 OU MAIS) e a régua
            # velha aprovava; também gravava 0 quando a seção de vídeos ficava fora da tela. Selo no Tinder
            # só para aprovação da régua atual (data >= valida_desde) com 0 a 3 vídeos contados.
            if not v.isdigit() or int(v) > 3:
                d, p = 'descarta', ''  # 4 contados = no mínimo 4 vídeos de concorrente
            elif (l.get('data') or '') < desde:
                r.pop(i, None)  # aprovação velha de 0-3 não é confiável: sem selo (fica de fora)
                continue
        r[i] = [d, p, v, l.get('vendas') or '', l.get('data') or '']
    dest = os.path.join(DRIVE, 'filtro_resultado.json')
    tmp = dest + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump({'quando': time.strftime('%Y-%m-%d %H:%M'), 'r': r}, f, ensure_ascii=False)
    os.replace(tmp, dest)


if __name__ == '__main__':
    exportar(True)
    print('filtro_resultado.json gravado em', DRIVE)
