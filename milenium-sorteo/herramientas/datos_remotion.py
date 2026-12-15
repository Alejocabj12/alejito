"""Prepara los datos de un video para Remotion: subtítulos, palabras en amarillo, carteles y tiempos.

python herramientas/datos_remotion.py tele  → remotion/src/datos/tele.json
- Subtítulos: palabras reales de la voz (audio/<video>/palabras-final.json), con los números en cifras
  como en la columna "Voz / subtítulo" de guiones.md.
- Amarillo: las palabras en **negrita** de esa columna.
"""
import json
import math
import os
import re
import sys

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TITULOS = {"tele": "## 1 · TELE", "aire": "## 2 · AIRE", "parlante": "## 3 · PARLANTE", "lunch": "## 4 · LUNCH"}

# palabras dichas → como se escriben en el subtítulo (guion: números en cifras)
CIFRAS = [
    (["sesenta", "y", "cinco"], "65"), (["cuarenta", "y", "uno"], "41"), (["treinta", "y", "uno"], "31"),
    (["dieciocho", "y", "treinta"], "18:30"), (["veintiséis"], "26"), (["cinco", "mil"], "5.000"),
]

PREMIOS = {"tele": 'Smart TV 65"', "aire": "Aire acondicionado portátil", "parlante": "Parlante",
           "lunch": "Lunch para recibir el Año Nuevo"}

# carteles chicos de contexto (arriba): (texto, toma desde, toma hasta)
CARTELES = {
    "tele": [("DOMINGO · MINUTO 90", "S1", "S2"), ("EL NIÑO ATACA DE NUEVO", "S2", "S5"),
             ("ARIETA Y TRIUNVIRATO", "S9", "S10")],
    "aire": [("DICIEMBRE · 15:00 · 41°C", "S1", "S2"), ("OLA DE CALOR", "S2", "S4"),
             ("ARIETA Y TRIUNVIRATO", "S8", "S9")],
    "parlante": [("SÁBADO · 23:45", "S1", "S2"), ("LA JUNTADA", "S2", "S3"), ("ARIETA Y TRIUNVIRATO", "S7", "S8")],
    "lunch": [("31 DE DICIEMBRE · 23:40", "S1", "S2"), ("CAYÓ TODA LA FAMILIA", "S2", "S3"),
              ("ERA UNA PESADILLA", "DESP", "S6"), ("ARIETA Y TRIUNVIRATO", "S7", "S8")],
}


def norm(w):
    return "".join(c for c in w.lower() if c.isalnum())


# remates agregados con la voz v4: también van en amarillo
REMATES = {
    "tele": ["grande"],
}


def negritas(video):
    g = open(os.path.join(RAIZ, "guiones.md"), encoding="utf-8").read()
    i = g.index(TITULOS[video])
    j = g.index("### Tomas", i)
    k = g.find("\n## ", j)
    tabla = g[j:k if k > 0 else len(g)]
    out = []
    for fila in tabla.splitlines():
        if not fila.startswith("|"):
            continue
        celdas = [c.strip() for c in fila.strip("|").split("|")]
        if len(celdas) < 4:
            continue
        for b in re.findall(r"\*\*(.+?)\*\*", celdas[3]):
            out.append([norm(w) for w in b.split() if norm(w)])
    return out


def tokens(pal):
    out, i = [], 0
    while i < len(pal):
        hecho = False
        for seq, cifra in CIFRAS:
            n = len(seq)
            if [norm(p["texto"]) for p in pal[i:i + n]] == seq:
                ult = pal[i + n - 1]["texto"]
                punt = re.sub(r"[\wáéíóúñü]+$", "", ult[len(ult.rstrip("!?.,:…¡¿\"")):]) if False else ""
                m = re.search(r"[!?.,:…]+$", ult)
                punt = m.group(0) if m else ""
                pre = pal[i]["texto"][0] if pal[i]["texto"][:1] in "¡¿" else ""
                out.append({"texto": pre + cifra + punt, "inicio": pal[i]["inicio"], "fin": pal[i + n - 1]["fin"],
                            "n": [norm(p["texto"]) for p in pal[i:i + n]]})
                i += n
                hecho = True
                break
        if not hecho:
            p = pal[i]
            txt = p["texto"].replace('"', "")
            out.append({"texto": txt, "inicio": p["inicio"], "fin": p["fin"], "n": [norm(p["texto"])]})
            i += 1
    return out


def marcar(toks, frases):
    planos = []
    for k, tk in enumerate(toks):
        for n in tk["n"]:
            planos.append((k, n))
    desde = 0
    for fr in frases:
        for s in range(desde, len(planos) - len(fr) + 1):
            if [n for _, n in planos[s:s + len(fr)]] == fr:
                for k, _ in planos[s:s + len(fr)]:
                    toks[k]["clave"] = True
                desde = s + len(fr)
                break


def paginas(toks, max_pal=4, max_car=19):
    """Agrupa en renglones cortos; corta en fin de frase o coma y no deja colgando "a", "de", "y"..."""
    cortas = {"a", "de", "y", "el", "la", "en", "que", "lo", "se", "le", "los", "una", "un", "al", "del"}
    pags, actual = [], []
    for tk in toks:
        actual.append(tk)
        largo = sum(len(t["texto"]) + 1 for t in actual)
        fin_frase = bool(re.search(r"[.!?:…]$", tk["texto"]))
        coma = tk["texto"].endswith(",") and len(actual) >= 2
        if fin_frase or coma or len(actual) >= max_pal or largo >= max_car:
            pasar = []
            while not fin_frase and len(actual) > 1 and norm(actual[-1]["texto"]) in cortas:
                pasar.insert(0, actual.pop())
            pags.append(actual)
            actual = pasar
    if actual:
        pags.append(actual)
    return pags


def main():
    video = sys.argv[1]
    pal = json.load(open(os.path.join(RAIZ, "audio", video, "palabras-final.json"), encoding="utf-8"))
    tiempos = json.load(open(os.path.join(RAIZ, "build", f"{video}-tiempos.json")))
    toks = tokens(pal)
    marcar(toks, negritas(video))
    for r in REMATES.get(video, []):
        marcar(toks, [[norm(w) for w in r.split()]])
    fin_voz = pal[-1]["fin"]
    dur = math.ceil((fin_voz + 0.45) * 30)
    F = tiempos["F"]
    datos = {
        "video": video,
        "duracion": dur,
        "F": F,
        "premio": PREMIOS[video],
        "paginas": [[{"t": t["texto"], "i": round(t["inicio"], 3), "f": round(t["fin"], 3), "k": bool(t.get("clave"))}
                     for t in p] for p in paginas(toks)],
        "carteles": [{"texto": tx, "desde": F[a], "hasta": F[b]} for tx, a, b in CARTELES.get(video, [])],
    }
    os.makedirs(os.path.join(RAIZ, "remotion", "src", "datos"), exist_ok=True)
    json.dump(datos, open(os.path.join(RAIZ, "remotion", "src", "datos", f"{video}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"{video}: {dur} frames ({dur / 30:.2f} s), {len(datos['paginas'])} renglones")
    print(" | ".join(" ".join(("[" + t["t"] + "]") if t["k"] else t["t"] for t in p) for p in datos["paginas"]))


if __name__ == "__main__":
    main()
