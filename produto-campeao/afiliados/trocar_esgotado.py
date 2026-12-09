"""Solução 1 dos esgotados (a dona, 09/12): o vídeo já está pronto; troca só o link para o MESMO produto de outra loja.
Grátis: API de afiliados (busca + link com Sub ID) e Gemini (compara a foto do vídeo com a foto do anúncio novo).

uso: python3 -I trocar_esgotado.py propor <pasta_docs_esgotados> <saida.json>
  <pasta_docs_esgotados> = out_dir do ArtifactData list da coleção `esgotados` da página Postagens.
Para cada esgotado: busca pelo nome; filtra (não é o mesmo item, não é do Kevin, 10+ vendas, comissão >= R$ 25,
ou R$ 10-25 com 10+ vendas); nome parecido; o Gemini confirma que é o mesmo produto (forma, cor e acabamento);
gera o link com Sub ID T<dia><NN><versão>. Só PROPÕE: aplicar na página é passo separado, com o Ok da dona.
"""
import base64, difflib, glob, json, os, re, sys, time, unicodedata, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'vendas'))
import varrer as V
from link_subid import link

BUSCA = """query($k:String,$p:Int){productOfferV2(keyword:$k,page:$p,limit:50){nodes{itemId shopId productName shopName
priceMin sales ratingStar commission productLink imageUrl}}}"""
GEMINI = 'https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent'
MODELOS = ['gemini-3-flash-preview', 'gemini-flash-latest', 'gemini-flash-lite-latest']
PASTA = Path(__file__).resolve().parent


def sem_acento(s):
    return unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()


def kevin_ids():
    d = json.load(open(PASTA / 'excluidos.json'))
    return {str(i) for k, v in d.items() if 'kevin' in k for i in (v.get('ids') if isinstance(v, dict) else v)}


def gemini(partes):
    corpo = json.dumps({'contents': [{'parts': partes}],
                        'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}).encode()
    for i in range(4):
        for m in MODELOS:
            try:
                r = urllib.request.Request(GEMINI.format(m), data=corpo, headers={
                    'Content-Type': 'application/json', 'x-goog-api-key': os.environ['GOOGLEAISTUDIO_API_KEY']})
                d = json.load(urllib.request.urlopen(r, timeout=120))
                return json.loads(d['candidates'][0]['content']['parts'][0]['text'])
            except Exception:
                pass
        time.sleep(20 * (i + 1))
    return None


def baixar(url):
    return base64.b64encode(urllib.request.urlopen(url, timeout=60).read()).decode()


def mesmo_produto(poster_b64, url_img, nome_velho, nome_novo):
    p = [{'text': ('Imagem 1: quadro de um vídeo de "' + nome_velho + '". Imagem 2: foto do anúncio "' + nome_novo + '". '
                   'É EXATAMENTE o mesmo produto (mesmo modelo, forma, cor e acabamento; vendedor diferente não importa)? '
                   'Qualquer diferença visível de modelo, cor ou formato = false. '
                   'Responda JSON {"mesmo": true|false, "certeza": 0-10, "por_que": "curto"}')},
         {'inline_data': {'mime_type': 'image/jpeg', 'data': poster_b64}},
         {'inline_data': {'mime_type': 'image/jpeg', 'data': baixar(url_img)}}]
    return gemini(p) or {'mesmo': False, 'certeza': 0, 'por_que': 'Gemini não respondeu'}


def passa(n):
    com, vendas = float(n.get('commission') or 0), int(n.get('sales') or 0)
    return vendas >= 10 and com >= 10


VELHOS = {}  # doc -> [itemId antigo] (tsv opcional: doc<TAB>itemId)


def propor(pasta, saida):
    kev = kevin_ids()
    res = json.load(open(saida)) if os.path.exists(saida) else {}
    for f in sorted(glob.glob(os.path.join(pasta, '*.json'))):
        doc = Path(f).stem
        if doc in res:
            continue
        d = json.load(open(f)); d = d.get('data', d)
        nome = d.get('produto') or ''
        poster = (d.get('poster') or '').split(',', 1)[-1]
        velho = set(VELHOS.get(doc, []))
        nodes = []
        for pg in (1, 2):
            for tent in range(3):
                try:
                    nodes += V.chamar({'k': nome, 'p': pg}, ) ['nodes']  # noqa
                    break
                except Exception:
                    time.sleep(5)
        cand = []
        for n in nodes:
            i = str(n['itemId'])
            if i in kev or i in velho or not passa(n):
                continue
            sim = difflib.SequenceMatcher(None, sem_acento(nome), sem_acento(n['productName'])).ratio()
            pal = set(sem_acento(nome).split()) & set(sem_acento(n['productName']).split())
            if len(pal) >= max(2, len(nome.split()) // 2):
                cand.append((sim, float(n['commission']), n))
        cand.sort(key=lambda c: (-c[0], -c[1]))
        escolhido = None
        for sim, com, n in cand[:6]:
            if not poster:
                break
            g = mesmo_produto(poster, n['imageUrl'], nome, n['productName'])
            if g.get('mesmo') and int(g.get('certeza') or 0) >= 8:
                escolhido = dict(n, gemini=g)
                break
            time.sleep(2)
        res[doc] = {'produto': nome, 'achou': bool(escolhido), 'candidatos_olhados': min(6, len(cand))}
        if escolhido:
            res[doc]['novo'] = {k: escolhido[k] for k in ('itemId', 'shopId', 'productName', 'shopName', 'priceMin',
                                                         'sales', 'commission', 'productLink', 'imageUrl', 'gemini')}
        json.dump(res, open(saida, 'w'), ensure_ascii=False, indent=1)
        print(doc, '->', (escolhido or {}).get('productName', 'nada')[:60], (escolhido or {}).get('commission', ''), flush=True)
    return res


def links(saida, dia):
    """Gera o link com Sub ID (T<dia><NN><versão>) para cada troca achada."""
    res = json.load(open(saida))
    for nn, (doc, r) in enumerate(sorted(res.items()), 1):
        if not r.get('novo') or r.get('links'):
            continue
        url = f"https://shopee.com.br/product/{r['novo']['shopId']}/{r['novo']['itemId']}"
        r['links'] = {}
        for v in ('A', 'B', 'C', 'R'):
            sub, curto = link(url, f'T{dia}{nn:02d}', v, dia)
            r['links'][v] = {'sub': sub, 'link': curto}
        json.dump(res, open(saida, 'w'), ensure_ascii=False, indent=1)
        print(doc, r['links']['A']['link'])


def aplicar(saida, pasta_docs, ops_json):
    """Monta as operações da página Postagens: volta os vídeos para "Para postar"
    com o link do mesmo produto em outra loja e tira o produto dos esgotados.
    Vídeo descartado ou já postado não volta."""
    from datetime import datetime, timezone
    agora = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
    res = json.load(open(saida))
    ops = []
    for doc, r in sorted(res.items()):
        if not r.get('links'):
            continue
        d = json.load(open(os.path.join(pasta_docs, doc + '.json')))
        d = d.get('data', d)
        for x in d.get('posts') or []:
            if x.get('status') in ('descartado', 'postado'):
                continue
            v = (x.get('versao') or 'A')[0].upper()
            ln = (r['links'].get(v) or r['links']['A'])['link']
            pid = x.pop('_id')
            x.pop('descartado_em', None)
            x.update(produto=d['produto'], dia=d.get('lote') or x.get('dia'), poster=d.get('poster') or x.get('poster'),
                     link_produto=ln, status='pronto', liberado_em=agora,
                     trocado_de=x.get('link_produto') or d.get('link_produto'),
                     loja_nova=r['novo']['shopName'])
            ops.append({'op': 'set', 'collection': 'posts', 'doc_id': pid, 'data': x})
        ops.append({'op': 'delete', 'collection': 'esgotados', 'doc_id': doc})
    json.dump(ops, open(ops_json, 'w'), ensure_ascii=False)
    print(len(ops), 'operações ->', ops_json)


if __name__ == '__main__':
    V.QUERY = BUSCA
    if sys.argv[1] == 'propor':
        if len(sys.argv) > 4:
            for l in open(sys.argv[4]):
                c = l.rstrip('\n').split('\t')
                VELHOS.setdefault(c[0], []).append(c[1])
        propor(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'links':
        links(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'aplicar':
        aplicar(sys.argv[2], sys.argv[3], sys.argv[4])
