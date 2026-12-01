"""Sandália (conta nova da dona, 01/12): copia o vídeo modelo dela trocando só o sapato. Teto US$ 1,00."""
import sys, json, base64
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
L = Lock()
sys.path.insert(0, '/home/user/fabrica-ugc/video-teste/lote/modelo'); from api import api, baixar
B = Path(__file__).resolve().parent; G = B / 'gasto.json'; TETO = 1.00
def ref(f): return "data:image/jpeg;base64," + base64.b64encode((B / f).read_bytes()).decode()
def cobrar(n, v):
  with L:
    g = json.loads(G.read_text()) if G.exists() else {"usd": 0, "itens": []}
    if g["usd"] + v > TETO + 1e-9: raise SystemExit(f"teto antes de {n}")
    g["usd"] = round(g["usd"] + v, 4); g["itens"].append([n, v]); G.write_text(json.dumps(g, indent=1))
SAND = ("a women's wedge sandal: open square toe, one thin leather strap across the toes with a toe ring loop topped by a round polished gold bead, "
        "a high back counter with an ankle strap closed by a small gold buckle, medium wedge heel covered in python snake-print leather, black insole")
COR = {"preta": ("all black leather with black snake-print wedge", "ref/03.jpg"),
       "cafe": ("dark chocolate-brown leather with brown snake-print wedge", "ref/01.jpg"),
       "caramelo": ("caramel-tan leather with brown snake-print wedge", "ref/02.jpg")}
KEEP = ("Image 1 is a frame of a video: keep EVERYTHING in it identical - same framing, camera angle, background, furniture, objects, light, colors, skin, hand, fingers, sleeve and legs. "
        "Change ONLY the shoes: replace every shoe in image 1 with the exact sandal shown in the other images ({sand}; color: {cor}), "
        "with the same shape, strap count, gold toe bead and gold buckle as the product photos, natural size for a woman's foot, sitting naturally in the same place and pose as the old shoes. "
        "Remove all overlay text, captions, emojis and stickers. Photorealistic smartphone photo, vertical 9:16.")
CENAS = {
 "A": ("ref/f0.1.jpg", "preta", " The hand holds one sandal by the heel and the other sandal of the pair lies on the bed."),
 "B": ("ref/f2.0.jpg", "cafe", " The hand holds one sandal and the other sandal of the pair lies on the bed."),
 "C": ("ref/f4.0.jpg", "preta", " The woman's feet wear the pair of sandals. Remove any brand name or logo lettering from the car interior; keep the bag plain with no logo."),
 "D": ("ref/f5.5.jpg", "cafe", " The woman's two feet wear the pair of sandals, shown from the side, ankle strap buckled."),
 "E": ("ref/f9.0.jpg", "caramelo", " The hand holds one sandal close to the camera showing the gold toe bead, and the other sandal of the pair lies on the bed."),
}
MOV = {"A": "The hand gently turns the sandal a little to show it, slow natural handheld movement.",
       "B": "The hand slowly lifts the sandal a little toward the camera, natural handheld movement.",
       "C": "The woman slowly moves her feet a little on the car floor, relaxed, natural.",
       "D": "The woman slowly shifts her weight and crosses one foot in front of the other, elegant, natural.",
       "E": "The hand slowly tilts the sandal to show the gold detail, natural handheld movement."}
def img(c):
    out = B / f"cenas/{c}.jpg"
    if out.exists(): return f"{c} já existe"
    f, cor, extra = CENAS[c]; cobrar(f"img {c}", 0.0396)
    p = KEEP.format(sand=SAND, cor=COR[cor][0]) + extra
    u = api("google/nano-banana-2.1/edit", {"prompt": p, "images": [ref(f), ref(COR[cor][1]), ref("ref/04.jpg")], "aspect_ratio": "9:16", "resolution": "1k", "output_format": "jpeg"})
    baixar(u, out); return f"{c} ok"
def clip(c):
    out = B / f"cenas/{c}.mp4"
    if out.exists(): return f"{c} já existe"
    cobrar(f"clipe {c}", 0.10)
    t = ("Handheld smartphone UGC video, one continuous shot, no cuts. " + MOV[c] + " The sandals keep exactly the same shape, straps, gold toe bead, buckle and colors as in the first frame. "
         "The background stays exactly as in the first frame. Photorealistic, true-to-life colors, constant light.")
    u = api("bytedance/seedance-v1.5-pro/image-to-video-fast", {"prompt": t, "image": ref(f"cenas/{c}.jpg"), "resolution": "720p", "duration": 5, "generate_audio": False, "aspect_ratio": "9:16"})
    baixar(u, out); return f"{c} ok"
if __name__ == "__main__":
    fn = img if sys.argv[1] == "img" else clip
    with ThreadPoolExecutor(5) as ex:
        for r in ex.map(fn, sys.argv[2]): print(r, flush=True)
    print(json.loads(G.read_text())["usd"])
