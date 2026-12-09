"""Trava de dinheiro (a dona, 09/12: "muitos produtos errados que vão ser produzidos à toa").
Antes de gastar 1 centavo num pedido "Iniciar produção" da Central, reconfere CADA produto na API de afiliados (grátis):

  - sumiu da API (esgotado, removido ou fora do programa)  -> fora
  - comissão < R$ 10                                         -> fora
  - vídeos não contados ou > 3                               -> fora (teto duro de 3)
  - comissão R$ 10-25: só com 0 vídeos e 10+ vendas          -> senão fora
  - produto do Kevin                                         -> fora
Vale a comissão e as vendas de AGORA (API), não as que o filtro do celular gravou.
Os vídeos vêm do filtro do celular (a API não tem esse número).

uso: python3 -I conferir_ordem.py [<id do pedido> | ultimo | arquivo.json]   (padrão: ultimo, lido da Central no Drive)
saída: tabela + listas/ordem_conferida_<id>.json {aprovados:[...], fora:[...]} — o lote usa SÓ os aprovados.
"""
import json, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import varrer as V

PASTA = Path(__file__).resolve().parent
Q = ('query{productOfferV2(itemId:%d,limit:1){nodes{itemId shopId productName sales commission '
     'commissionRate priceMin}}}')


def num(x):
    n = re.findall(r'\d+', str(x if x is not None else '').replace('.', ''))
    return int(n[0]) if n else None  # "10+" conta 10 (e cai fora por > 3)


def api(item):
    V.QUERY = Q % int(item)
    for _ in range(3):
        r = V.chamar({}, 2)
        if r.get('nodes'):
            return r['nodes'][0]
        time.sleep(3)
    return None


def kevin():
    try:
        d = json.load(open(PASTA / 'excluidos.json'))
        return {str(i) for k, v in d.items() if 'kevin' in k for i in (v.get('ids') if isinstance(v, dict) else v)}
    except Exception:
        return set()


def julgar(it, kv):
    k = str(it.get('itemId') or '').strip()
    if not k.isdigit():
        return None, 'sem itemId'
    if k in kv:
        return None, 'produto do Kevin'
    vid = num(it.get('videos'))
    if vid is None:
        return None, 'vídeos não contados'
    if vid > 3:
        return None, f'{vid} vídeos (> 3)'
    p = api(k)
    if not p:
        return None, 'sumiu da API (esgotado ou fora do programa)'
    com, vendas = float(p.get('commission') or 0), int(p.get('sales') or 0)
    if com < 10:
        return p, f'comissão R$ {com:.2f} (< 10)'
    if com < 25 and vid > 0:
        return p, f'comissão R$ {com:.2f} (< 25) com {vid} vídeo(s)'
    if com < 25 and vendas < 10:
        return p, f'comissão R$ {com:.2f} (< 25) com só {vendas} vendas'
    return p, ''


def main():
    alvo = sys.argv[1] if len(sys.argv) > 1 else 'ultimo'
    if alvo.endswith('.json'):
        d = json.load(open(alvo))
        pedidos = d.get('pedidos') or [d]
    else:
        import central_drive as C
        tk = C.d.token()
        c, _ = C.central(tk)
        pedidos = C.baixar(tk, 'ordem_producao.json', c, {}).get('pedidos') or []
    if not pedidos:
        sys.exit('nenhum pedido')
    ped = pedidos[-1] if alvo in ('ultimo',) or alvo.endswith('.json') else next(
        (p for p in pedidos if p.get('id') == alvo), None)
    if not ped:
        sys.exit(f'pedido {alvo} não achado')
    kv, ok, fora = kevin(), [], []
    for it in ped.get('itens') or []:
        p, motivo = julgar(it, kv)
        if p:
            it = {**it, 'comissao_api': float(p.get('commission') or 0), 'vendas_api': int(p.get('sales') or 0)}
        (fora if motivo else ok).append({**it, 'motivo_fora': motivo} if motivo else it)
        print(('FORA ' if motivo else 'OK   ') + (it.get('nome') or '')[:60], '|', motivo or
              f"R$ {it['comissao_api']:.2f}, {it['vendas_api']} vendas, {it.get('videos')} vídeos")
    saida = PASTA / 'listas' / f"ordem_conferida_{ped.get('id', 'x')}.json"
    saida.parent.mkdir(exist_ok=True)
    json.dump({'pedido': ped.get('id'), 'aprovados': ok, 'fora': fora}, open(saida, 'w'), ensure_ascii=False, indent=1)
    print(f'\n{len(ok)} aprovados, {len(fora)} fora -> {saida}')


if __name__ == '__main__':
    main()
