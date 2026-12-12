"""Método atual da fábrica (Lista 24/10 A do Kevin): ficha do Fichador -> Nano Banana 2.1 Edit (cena) ->
Fiscal de imagem -> Seedance 1.5 Pro Fast i2v 5 s -> Fiscal de vídeo. Teto duro TETO_USD sobre gasto.json (preços medidos: NB 0,0396; Seedance 0,10).
Kevin 2026-10-23 11:18: sem zoom em letras pequenas (a câmera para em plano médio), mas vídeo UGC de verdade, não print parada.
Regra 12 (2026-10-23): a câmera só mostra o que a imagem de partida já mostra (nada de passar por cima, por trás ou do lado).
câmera parada na IA (Seedance avança demais): FIXA=1 TETO_USD=... gerar.py clipes ...; o montar.py move a câmera por código.
uso: TETO_USD=8.50 python3 -I gerar.py imagens|clipes pNN [cenas]   (pula o que já existe; refazer = apagar o arquivo e
     pôr "fix_img"/"fix_vid" na cena da ficha, que entra no fim do prompt)"""
import json, os, sys, base64
try:
    import fcntl
except ImportError:  # Windows: a trava entre processos fica só a do próprio processo
    fcntl = None
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
B = Path(__file__).resolve().parent
sys.path.insert(0, str(B)); from api import api, baixar
TETO = float(os.environ.get("TETO_USD", "0")); gf = B / "gasto.json"; trava = Lock()


def ref(f): return "data:image/jpeg;base64," + base64.b64encode((B / f).read_bytes()).decode()


def cobrar(nome, usd):
    with trava, open(B / "gasto.lock", "w") as lk:  # trava entre processos (2 processos corromperam o gasto.json em 2026-10-23)
        if fcntl: fcntl.flock(lk, fcntl.LOCK_EX)
        g = json.loads(gf.read_text()) if gf.exists() else {"usd": 0.0, "itens": []}
        if g["usd"] + usd > TETO + 1e-9: raise RuntimeError(f"TETO atingido antes de {nome}")
        g["usd"] = round(g["usd"] + usd, 4); g["itens"].append([nome, usd])
        tmp = gf.with_suffix(".tmp"); tmp.write_text(json.dumps(g, indent=1)); os.replace(tmp, gf)


FIM = (" Photorealistic full-frame vertical 9:16 photo taken by a person with a recent smartphone main camera, 26 mm lens, everything in natural focus. "
       # a dona, 31/10: as imagens dela tinham mais "vida" e "personalidade" (referencias/estilo_dona_3110): sol dourado entrando
       # pela janela com sombras de folhas, plantas grandes, tapete de juta, cerâmica fosca, madeira, paleta quente e terrosa.
       "Warm, lived-in and inviting modern home with personality, styled like a cozy interior-design post: golden-hour sunlight streams through a window "
       "and paints soft shadow patterns of leaves and window frames on the floor and walls; large green potted plants on the floor, a textured jute or wool rug, "
       "natural wood, linen curtains, warm earthy palette (beige, sand, terracotta, olive, walnut), depth (foreground, product, background). "
       "Warm sunny atmosphere, but the product's colors match image 1 exactly. Fine sensor grain. "
       "The whole product is in frame with clear space on every side, never touching the frame edges. "
       # Lista 25/10 A (a dona: "aprenda com os reprovados"): 40% das reprovações foram borda, costas, escala, fundo com objetos.
       "All items of the product together fill at most 60 percent of the frame width, with at least 12 percent empty space on the left and on the right; for wide, long or multi-item products the camera stands farther back. "
       "Every item faces the camera with the same side and orientation as in image 1, and each item stands in the same place relative to the others as in image 1 (on the floor if it is on the floor in image 1). "
       "The real size is kept: compare the product with the doors, counters, beds and other furniture of the room so it is neither bigger nor smaller than in real life. "
       "Every piece is counted exactly as in image 1: same number of legs, bars, crossbars, knobs, wheels, hose loops, accessories. "
       "Background surfaces carry at most two or three large, simple decor pieces that make sense in the room: wide matte ceramic bowls or a wide-mouthed stoneware vase with dry branches, wooden boards, a small potted plant, a framed abstract print with no text. "
       "Decor stays in the background, never touches, covers or sits on the product, and is not part of the product. "
       "Lettering on the product is copied letter by letter exactly as in image 1; if it cannot be copied exactly it is left small and unreadable. "
       "Colors are as saturated and bright as in image 1, not faded. "
       "Candid premium UGC photo, not a catalog shot, not a studio render. Ignore every advertising headline, badge, icon, arrow, measurement label and watermark printed on the reference images; they are not part of the product. "
       "No phone frame, no device bezel, no borders, no added text.")


def ficha(p): return json.loads((B / f"{p}-ficha.json").read_text())
def j(v): return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


# K30 (a dona, 15/11: "sempre idêntico à imagem 1 do anúncio, mais rigoroso nos detalhes"): fidelidade vem PRIMEIRO no prompt.
FIEL = ("The product must be an exact copy of the product in the advertising photo (image 1 below shows it): identical shape and silhouette, "
        "identical proportions between parts, identical color hue and shade, identical material, texture and finish (matte or glossy, wood grain, "
        "fabric weave, boucle, metal), identical seams, tufting, piping and buttons, identical legs, base, feet, arms, handles, knobs, hinges and "
        "hardware (same shape, thickness, color and count), identical lettering and logos. Do not redesign, simplify, modernize, recolor or improve "
        "any detail; if a detail is unclear, copy it as it looks in image 1. If any other reference image disagrees with the advertising photo "
        "(another color, another leg or metal color, another fabric, another model), ignore it and follow the advertising photo. Only the room around the product is new. ")


def descr(f):
    return (f"The product: {j(f['nome_curto'])}. Variant: {j(f['variante'])}. Items: {j(f['itens'])}. Parts: {j(f['partes'])}. "
            f"Lettering exactly: {j(f['letras'])}. Real size: {j(f['tamanho_real'])}. Count: {j(f.get('contagem', ''))}. Never show: {j(f['proibidos'])}.")


def vdescr(f):
    """descrição curta para o VÍDEO: o Seedance desenha tudo o que o prompt cita, até na lista do que não pode aparecer
    (p03 ganhou vinho e taças, p05 e p06 ganharam os gráficos e textos do anúncio; Lista 24/10 A). Só o que existe no quadro."""
    partes = [x for x in f['partes'] if not any(w in x.lower() for w in ('not to be shown', 'never', 'not shown', 'hidden', 'nunca', 'não aparece', 'traseira', 'back ('))]  # p06: "LED da traseira (não mostrar)" virou LED na tela
    # Lista 24/10 A p03: itens "(a mesa, vaso, xícara... da foto 01 não são vendidos)" e partes "Layout in photo 01: ... side table"
    # fizeram vaso, xícara e livros surgirem. Tira parênteses, menções a foto e partes de layout/conferência.
    import re
    def limpa(s):
        s = re.sub(r'\s*\([^)]*\)', '', s)
        s = re.sub(r'[;,]?\s*(?:no chairs|no table is sold|not sold)[^.;]*', '', s, flags=re.I)
        s = re.sub(r'(?:,\s*)?\s*(?:as\s+)?(?:seen\s+|read\s+)?(?:in|from)\s+(?:the\s+)?photos?\s+\d+(?:\s*(?:,|and)\s*\d+)*', '', s, flags=re.I)
        s = re.sub(r'[;,]?\s*not visible in the photos', '', s, flags=re.I)
        return re.sub(r'\s{2,}', ' ', s).strip()
    partes = [limpa(x) for x in partes if not re.match(r'\s*(layout|orientation|positions checked|proportions)', x, re.I)]
    # Lista 25/10 A p34 (kit 4 cadeiras): a lista de peças de UMA cadeira, em detalhe, + a nota "Photo 01 is a collage" fez o
    # Seedance cortar para uma cadeira enorme no meio da tela nos 3 clipes (e já tinha feito no p01/p04 da 24/10 A). A imagem de
    # partida já mostra o produto: no vídeo vão só nome, itens e contagem, e a tomada aberta fica travada.
    itens = [limpa(x) for x in f['itens'] if not re.search(r'collage|photo\s*\d|montagem', x, re.I)]
    kit = len(itens) > 1 or any(re.match(r'\s*([2-9]|\d{2})\b', x) for x in itens)  # "4 aluminium armchairs" = kit; "50-litre oven" não
    trava = (" All the pieces stay together in the same wide framing for the whole clip; never a new shot, never a close-up of a single piece."
             if kit else " The whole product stays in the same wide framing for the whole clip; never a new shot.")
    return f"The product: {j(f['nome_curto'])}. Items: {j(itens)}.{trava}"


def cena(f, c): return next(x for x in f["cenarios"] if x["id"] == c)


def eh_largo(f):
    """produto largo/kit (selo do Tinder): a dona, 01/11 (berço com cômoda): "é só criar a imagem na mesma posição que a
    referência e mudar o fundo". Sem guia, o Nano Banana enche o quadro vertical e corta as pontas (motivo nº 1 de refação)."""
    if "largo" in f: return bool(f["largo"])
    try:
        sys.path.insert(0, str(B.parents[2] / "produto-campeao" / "afiliados")); from largo import largo
        return largo(f.get("nome_curto", "") + " " + " ".join(map(str, f.get("itens", []))))
    except Exception: return False


def foto_boa(p, f):
    """A guia só usa a foto 01 se ela é boa: o Fichador marca "foto01_boa" (produto inteiro, foto real ou render realista, sem
    colagem, sem texto/selo grande, sem pessoa) e a foto tem pelo menos 700 px no lado menor. Senão, a cena é criada do zero."""
    if f.get("foto01_boa") is False: return False
    try:
        from PIL import Image
        x = f["fotos_ref"][0]; im = Image.open(B / (f"{p}-fotos/{x}" if "/" not in x else x)); return min(im.size) >= 700
    except Exception: return False


def guia(p, f):
    """Tela 9:16 com a foto 01 do anúncio inteira, no enquadramento dela, a 75% da largura (o produto fica com ~60% e folga dos
    lados), um pouco abaixo do meio. O Nano Banana repinta o cômodo e completa a tela em volta, sem mexer no produto (mesmo preço:
    é a mesma chamada de edição). Recorte (rembg) não serve: no berço branco com papel de parede ele recortou a parede."""
    g = B / f"{p}-cenas" / "guia.jpg"
    if g.exists(): return g
    from PIL import Image
    fo = B / (f"{p}-fotos/{f['fotos_ref'][0]}" if "/" not in f["fotos_ref"][0] else f["fotos_ref"][0])
    im = Image.open(fo).convert("RGB"); W, H = 1080, 1920; w = int(W * 0.75); h = int(im.height * w / im.width)
    if h > H * 0.6: h = int(H * 0.6); w = int(im.width * h / im.height)
    tela = Image.new("RGB", (W, H), (236, 233, 228)); tela.paste(im.resize((w, h)), ((W - w) // 2, int(H * 0.58) - h // 2))
    tela.save(g, quality=92); return g


def imagem(p, c):
    d = B / f"{p}-cenas"; d.mkdir(exist_ok=True); out = d / f"{c}.jpg"
    if out.exists(): return f"{p} {c}.jpg já existe"
    f = ficha(p); s = cena(f, c)
    if s.get("estado") == "falhou": return f"{p} {c} falhou 2x: não refaz (regra: só 1 refação)"
    cobrar(f"img {p}{c}", 0.0396)
    fotos = [ref(f"{p}-fotos/{x}" if "/" not in x else x) for x in f["fotos_ref"]]
    refaz_borda = str(s.get("fix_img", "")).startswith("The whole product (all items together) fills at most 60 percent")
    # 12/12: refação por borda saía do zero e reprovava de novo na borda (9 de 49 reprovações): agora usa a guia (posição da foto 01)
    if foto_boa(p, f) and ((eh_largo(f) and not s.get("fix_img")) or refaz_borda):  # K24: produto largo fica onde a guia mostra; só o cômodo muda
        # (a dona, 01/11: foto do anúncio ruim = cria do zero; e a refação de uma cena com guia também sai do zero)
        g = guia(p, f); fotos = [ref(str(g.relative_to(B)))] + fotos
        txt = (FIEL.replace("image 1 below shows it", "the 2nd image shows it; image 1 is a layout guide with the same photo") + descr(f) + " Image 1 is a layout guide: the advertising photo placed inside a tall frame. The product stays exactly where it is in image 1, "
               "with the same size, angle, framing and proportions. Repaint everything around the product as a new room that fills the whole tall frame "
               "(new walls, floor continuing under the product, soft natural shadows); nothing of the old room, no plain borders. "
               "The other images show the exact product details and color. "
               f"Setting: {s['texto']}" + FIM + (" " + s["fix_img"] if s.get("fix_img") and not refaz_borda else ""))
    else:
        txt = FIEL + descr(f) + f" Image 1 is the exact product and color. Setting: {s['texto']} {s['scale']} {s['camera']}" + FIM + (" " + s["fix_img"] if s.get("fix_img") else "")
    u = api("google/nano-banana-2.1/edit", {"prompt": txt, "images": fotos,
                                             "aspect_ratio": "9:16", "resolution": "1k", "output_format": "jpeg"})
    baixar(u, out); (d / f"{c}.img.txt").write_text(txt); return f"{p} {c}.jpg ok"


FIXA = os.environ.get("FIXA") == "1"  # Seedance avança mesmo pedindo "sem avanço" -> camera_fixed; montar.py põe a câmera por código


def clipe_fixo(p, c):
    """câmera parada na IA (camera_fixed): cenário vivo, produto parado; nunca cita objeto que não existe (regra 1)."""
    d = B / f"{p}-cenas"; out = d / f"{c}_fixa.mp4"
    if out.exists(): return f"{p} {c}_fixa.mp4 já existe"
    f = ficha(p); cobrar(f"clipe fixo {p}{c}", 0.10)
    t = (f"Locked-off tripod shot of the exact scene in the image: the framing stays identical for the whole clip. "
         f"The {f['nome_curto']} stays perfectly still and unchanged, with exactly the same shape, colors, logo and lettering as in the first frame. "
         "The room, the objects and the light stay exactly as they are in the image; only a very faint, natural shimmer of light and air keeps it alive, "
         "like a real video of a quiet room. Photorealistic, true-to-life colors.")
    u = api("bytedance/seedance-v1.5-pro/image-to-video-fast", {"prompt": t, "image": ref(f"{p}-cenas/{c}.jpg"), "resolution": "720p", "duration": 5,
                                                                 "generate_audio": False, "aspect_ratio": "9:16", "camera_fixed": True})
    baixar(u, out); (d / f"{c}_fixa.prompt.txt").write_text(t); return f"{p} {c}_fixa.mp4 ok"


def clipe(p, c):
    if FIXA: return clipe_fixo(p, c)  # antes havia 2 "def clipe" e o 2º apagava este: FIXA=1 era ignorado (27/10)
    d = B / f"{p}-cenas"; out = d / f"{c}.mp4"
    if out.exists(): return f"{p} {c}.mp4 já existe"
    f = ficha(p); s = cena(f, c); cobrar(f"clipe {p}{c}", 0.10)
    t = (f"Handheld smartphone UGC video, one continuous shot with no cuts, filmed by a real person. {s['movimento']} Gentle natural hand sway, slow and steady speed. "
         f"The camera only reveals what is already visible in the first frame: it never rises above the top of the product, never goes behind or around it, "
         f"and stops at a medium shot where the whole product is still in frame; no close-up on small lettering. "
         f"{vdescr(f)} {s['scale']} The product stays perfectly still, rigid and solid, exactly as in the first frame: same shape, size, count, colors, logo and lettering; "
         f"no part of it rotates, tilts, opens or slides; only the camera moves. "
         "Plain real camera footage of only what is in the first frame; every surface keeps exactly what it shows in the first frame. Stable textures, solid objects keep their exact shape. The light stays constant."
         + (" " + s["fix_vid"] if s.get("fix_vid") else ""))
    u = api("bytedance/seedance-v1.5-pro/image-to-video-fast", {"prompt": t, "image": ref(f"{p}-cenas/{c}.jpg"), "resolution": "720p", "duration": 5,
                                                                 "generate_audio": False, "aspect_ratio": "9:16"})
    baixar(u, out); (d / f"{c}.prompt.txt").write_text(t); return f"{p} {c}.mp4 ok"


if __name__ == "__main__":
    fn = imagem if sys.argv[1] == "imagens" else clipe
    ps = sys.argv[2].replace(" ", ",").split(","); cenas = sys.argv[3] if len(sys.argv) > 3 else "ABC"
    tarefas = [(p[:3], p[3]) if len(p) == 4 else None for p in ps if p]  # "p01A,p02B" ou "p01,p02" + cenas
    tarefas = [t for t in tarefas if t] or [(p, c) for p in ps for c in cenas]
    tarefas = [t for t in tarefas if t[1]] if all(len(p) == 4 for p in ps if p) else [(p, c) for p in ps for c in cenas]

    # 25/11 (a dona): produto do Kevin nunca vira vídeo dela. Confere o link do anúncio de cada pNN contra excluidos.json.
    sys.path.insert(0, str(B.parents[2] / "produto-campeao" / "afiliados")); import trava_kevin
    kev = trava_kevin.kevin_ids(); proibidos = set()
    for p in {t[0] for t in tarefas}:
        a = B / f"{p}-fotos" / "anuncio.json"
        if a.exists() and trava_kevin.item_de_link(json.loads(a.read_text()).get("link")) in kev: proibidos.add(p)
    if proibidos: print("PULADO (produto do Kevin):", sorted(proibidos), flush=True)
    tarefas = [t for t in tarefas if t[0] not in proibidos]

    def run(pc):
        try: return fn(*pc)
        except Exception as e: return f"{pc} ERRO {e}"
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(run, tarefas): print(r, flush=True)
    print("gasto", json.loads(gf.read_text())["usd"] if gf.exists() else 0)
