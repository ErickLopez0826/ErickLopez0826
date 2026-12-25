"""Genera los SVG del perfil. Uso: python scripts/generar.py

Idea única: todo se dibuja en una pantalla de píxeles hexagonales sobre rejilla
cuadrada. Todo es monocromo, también los logotipos (carpeta logos/, de Devicon y
Simple Icons); el color solo aparece en Hexcut.
GitHub no permite CSS en el README, pero sí anima los SVG cargados como imagen.
"""
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
SALIDA, LOGOS = RAIZ / "assets", RAIZ / "logos"

FONDO, APAGADO, LINEA = "#0b0b0c", "#1a1a1c", "#2b2b2e"
HUESO, GRIS = "#eeece6", "#9b9993"
HEXCUT = "#35e0b4"
SANS = "'Segoe UI',-apple-system,'Helvetica Neue',Roboto,sans-serif"

# ------------------------------------------------------------------ letras 5x7
FUENTE = {k: v.split() for k, v in {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "G": "01110 10001 10000 10111 10001 10001 01110",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
}.items()}
TILDES = {"É": "E", "Í": "I", "Á": "A", "Ó": "O"}


def letras(palabra):
    """Lista de celdas (columna, fila) que forman la palabra."""
    celdas, col = [], 0
    for ch in palabra:
        if ch == " ":
            col += 4
            continue
        if ch in TILDES:
            celdas += [(col + 3, -3), (col + 2, -2)]
        for f, fila in enumerate(FUENTE[TILDES.get(ch, ch)]):
            celdas += [(col + c, f) for c, bit in enumerate(fila) if bit == "1"]
        col += 6
    return celdas


def dibujo(arte):
    """Convierte arte ASCII en celdas: '#' es un píxel encendido."""
    filas = arte.strip("\n").split("\n")
    return [(c, f) for f, fila in enumerate(filas) for c, ch in enumerate(fila) if ch == "#"]


def pixeles(celdas, x, y, paso, color=HUESO, extra=""):
    r = paso * .47
    h = r * .866
    d = "".join(f"M{x + c * paso + paso / 2 - r:.2f},{y + f * paso + paso / 2:.2f}"
                f"l{r / 2:.2f},{-h:.2f}h{r:.2f}l{r / 2:.2f},{h:.2f}l{-r / 2:.2f},{h:.2f}h{-r:.2f}z"
                for c, f in celdas)
    return f'<path d="{d}" fill="{color}" {extra}/>'


def patron(ident, paso):
    return (f'<pattern id="{ident}" width="{paso}" height="{paso}" patternUnits="userSpaceOnUse">'
            + pixeles([(0, 0)], 0, 0, paso, APAGADO) + "</pattern>")


# ------------------------------------------------------------------ piezas
def texto(x, y, contenido, tam=15, color=HUESO, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{tam}" fill="{color}" {extra}>{escape(contenido)}</text>'


def corte(x, y, w, h, c=14):
    return (f"M{x + c},{y}H{x + w - c}L{x + w},{y + c}V{y + h - c}L{x + w - c},{y + h}"
            f"H{x + c}L{x},{y + h - c}V{y + c}Z")


def panel(w, h):
    return f'<path d="{corte(.5, .5, w - 1, h - 1, 18)}" fill="{FONDO}" stroke="{LINEA}"/>'


def titulo_seccion(palabras):
    return pixeles(letras(palabras), 32, 34, 3)


def svg(nombre, w, h, cuerpo, css="", titulo="", defs=""):
    (SALIDA / nombre).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{escape(titulo)}"><title>{escape(titulo)}</title><defs>{defs}</defs><style>{css}'
        f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{cuerpo}</svg>',
        encoding="utf-8")


# Cada color de marca pasa a hueso, gris o fondo (huecos)
TONOS = {
    "typescript": {"#fff": "none", "#007acc": HUESO},
    "javascript": {"#F0DB4F": HUESO, "#323330": FONDO},
    "python": {"url(#python-python-original-a)": HUESO, "url(#python-python-original-b)": GRIS},
    "cplusplus": {"#00599c": HUESO, "#004482": HUESO, "#659ad2": HUESO, "#fff": FONDO},
    "csharp": {"#00599c": HUESO, "#004482": HUESO, "#659ad2": HUESO, "#fff": FONDO},
    "postgresql": {"#336791": HUESO, "#fff": FONDO},
    "mysql": {"#00618A": HUESO},
    "supabase": {"url(#supabase-a)": GRIS, "url(#supabase-b)": "none", "#3ecf8e": HUESO},
    "electron": {"#47848f": HUESO},
}


def logo(nombre, x, y, lado, color=HUESO):
    """Incrusta un logotipo oficial; aísla sus id para que no choquen entre sí."""
    s = (LOGOS / f"{nombre}.svg").read_text(encoding="utf-8")
    caja = re.search(r'viewBox="([^"]+)"', s).group(1)
    s = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$|<title>.*?</title>", "", s, flags=re.S)
    s = re.sub(r'\bid="([^"]+)"', rf'id="{nombre}-\1"', s)
    s = re.sub(r"url\(#([^)]+)\)", rf"url(#{nombre}-\1)", s)
    s = re.sub(r'href="#([^"]+)"', rf'href="#{nombre}-\1"', s)
    for viejo, nuevo in TONOS.get(nombre, {}).items():
        s = s.replace(f'fill="{viejo}"', f'fill="{nuevo}"')
    s = re.sub(r"<defs>.*?</defs>|<linearGradient.*?</linearGradient>", "", s, flags=re.S)
    return f'<svg x="{x}" y="{y}" width="{lado}" height="{lado}" viewBox="{caja}" fill="{color}">{s}</svg>'


# ------------------------------------------------------------------ cabecera
CAMION = """
################..........
################.######...
################.#....##..
################.#.....##.
################.#......##
################.#########
################.#########
################.#########
##########################
.....###.........###......
....#####.......#####.....
.....###.........###......
"""
RANURA = """
####################
####################
"""
TICKET = """
.##############.
.##############.
.##........####.
.##############.
.##....###..###.
.##############.
.##......##.###.
.##############.
.##.######...##.
.##############.
.#.##.##.##.##..
"""
PISTAS = """
##########.###########........
##########.###########........
..............................
....#################.########
....#################.########
..............................
############.##########.......
############.##########.......
"""


def cabecera():
    w, h, p = 840, 300, 10
    escenas = (
        '<g class="e e1"><g class="bache">' + pixeles(dibujo(CAMION), 510, 80, p) + "</g></g>"
        + '<g class="e e2">' + pixeles(dibujo(RANURA), 540, 60, p)
        + '<g clip-path="url(#salida)"><g class="sale">' + pixeles(dibujo(TICKET), 560, 80, p) + "</g></g></g>"
        + '<g class="e e3">' + pixeles(dibujo(PISTAS), 490, 100, p, "#8d8b85")
        + '<g class="aguja">' + pixeles([(0, f) for f in range(12)] + [(-1, 0), (1, 0)], 500, 80, p) + "</g></g>")
    vidrio = corte(32, 212, 776, 66, 12)
    cuerpo = (
        panel(w, h) + f'<path d="{corte(.5, .5, w - 1, h - 1, 18)}" fill="url(#px)"/>'
        + pixeles(letras("ERICK"), 40, 40, p) + pixeles(letras("LOPEZ"), 40, 130, p)
        + escenas
        + f'<path d="{vidrio}" fill="#161618" fill-opacity=".86" stroke="#ffffff" stroke-opacity=".22"/>'
        + texto(52, 240, "Software a la medida para negocios: web, escritorio y puntos de venta.", 21)
        + texto(52, 265, "Estudio Ingeniería en Software en la UTM. Freelance en México. Creador de Hexcut.", 18, "#c4c2bb"))
    defs = (patron("px", p)
            + '<clipPath id="salida"><rect x="540" y="80" width="200" height="120"/></clipPath>')
    css = """
.e{animation:turno 15s steps(1) infinite}.e2,.e3{opacity:0}.e2{animation-delay:-10s}.e3{animation-delay:-5s}
@keyframes turno{0%{opacity:1}33.33%,100%{opacity:0}}
.bache{animation:bache 1.2s steps(1) infinite}@keyframes bache{0%,100%{transform:none}50%{transform:translateY(-10px)}62%{transform:none}}
.sale{animation:sale 5s steps(11) infinite}@keyframes sale{0%{transform:translateY(-110px)}55%,100%{transform:none}}
.aguja{animation:aguja 5s steps(27) infinite}@keyframes aguja{to{transform:translateX(270px)}}
"""
    svg("cabecera.svg", w, h, cuerpo, css,
        "Erick Lopez. Hago software a la medida para negocios y estudio Ingeniería en Software en la UTM. Freelance en México.", defs)


# ------------------------------------------------------------------ Hexcut
def hexcut():
    w, h, p = 840, 210, 10
    cuerpo = (panel(w, h) + f'<path d="{corte(.5, .5, w - 1, h - 1, 18)}" fill="url(#px)"/>'
              + '<g class="izq">' + pixeles(letras("HEX"), 40, 60, p, HEXCUT) + "</g>"
              + '<g class="der">' + pixeles(letras("CUT"), 240, 60, p, HEXCUT) + "</g>"
              + '<g class="navaja">' + pixeles([(0, f) for f in range(15)] + [(-1, 0), (1, 0)], 220, 20, p) + "</g>"
              + f'<path d="{corte(454, 26, 360, 158, 12)}" fill="{FONDO}" stroke="{LINEA}"/>'
              + texto(474, 60, "Editor de video para Windows", 22, HUESO, 'font-weight="600"')
              + texto(474, 90, "Lo manejas tú o una IA. 506 transiciones,", 17, "#c4c2bb")
              + texto(474, 114, "subtítulos y voces con IA en tu equipo.", 17, "#c4c2bb")
              + texto(474, 152, "Gratis y de código abierto (MIT)", 17, HEXCUT))
    css = """
.navaja{animation:baja 6s steps(1) infinite}
@keyframes baja{0%{transform:translateY(-190px)}4%{transform:translateY(-120px)}7%{transform:translateY(-60px)}10%,60%{transform:none}64%,100%{transform:translateY(-190px)}}
.izq{animation:abreI 6s steps(1) infinite}@keyframes abreI{0%{transform:none}12%{transform:translateX(-10px)}64%,100%{transform:none}}
.der{animation:abreD 6s steps(1) infinite}@keyframes abreD{0%{transform:none}12%{transform:translate(10px,10px)}64%,100%{transform:none}}
"""
    svg("hexcut.svg", w, h, cuerpo, css, "Hexcut: editor de video gratuito y de código abierto para Windows. Lo puedes manejar tú o una IA.", patron("px", p))


# ------------------------------------------------------------------ clientes
def clientes():
    """El cliente es el protagonista; debajo, un hexágono por mes de trabajo."""
    w, h, x0, paso, r = 840, 432, 46, 28.75, 12.4
    k = r * .866
    cx = lambda i: x0 + i * paso            # 0 = agosto de 2025
    cuerpo = panel(w, h) + pixeles(letras("PROYECTOS PARA CLIENTES"), 32, 34, 2.4, GRIS)
    proyectos = [
        ("APYCAR", "Outriders", ["Sitio web de ventas para una comercializadora y aplicación", "administrativa interna que gestiona los datos del sitio."], "Agosto 2025 a diciembre 2026", "17 meses", 0, 17, False),
        ("POLLO REBELDE", "Outsystem", ["ERP a la medida y punto de venta para sus sucursales."],
         "Octubre 2026 a octubre 2027", "En curso", 14, 27, True),
    ]
    for n, (cliente, proyecto, detalle, fechas, estado, a, b, en_curso) in enumerate(proyectos):
        y0 = 84 + n * 182
        cuerpo += (pixeles(letras(cliente), 32, y0 - 6, 6.4)
                   + texto(806, y0 + 12, fechas, 18, HUESO, 'text-anchor="end"')
                   + texto(806, y0 + 35, estado, 17, GRIS, 'text-anchor="end"')
                   + f'<text x="34" y="{y0 + 66}" font-family="{SANS}" font-size="18" fill="#c4c2bb">'
                     f'<tspan fill="{HUESO}" font-weight="600">{proyecto}.</tspan> {escape(detalle[0])}</text>'
                   + "".join(texto(34, y0 + 90, t, 18, "#c4c2bb") for t in detalle[1:]))
        y = y0 + 92 + 24 * (len(detalle) - 1)
        for i in range(27):
            pts = " ".join(f"{cx(i) + u:.1f},{y + v:.1f}" for u, v in
                           ((-r, 0), (-r / 2, -k), (r / 2, -k), (r, 0), (r / 2, k), (-r / 2, k)))
            if not a <= i < b:
                cuerpo += f'<polygon points="{pts}" fill="{APAGADO}"/>'
                continue
            estilo = (f'fill="{HUESO}" fill-opacity=".14" stroke="{HUESO}" stroke-width="1.4"' if en_curso
                      else f'fill="{HUESO}"')
            cuerpo += f'<polygon class="mes" style="animation-delay:{(i - a) * .12:.2f}s" points="{pts}" {estilo}/>'
        for anio, i, j in (("2025", 0, 4), ("2026", 5, 16), ("2027", 17, 26)):
            izq, der = cx(i) - 12, cx(j) + 12
            cuerpo += (f'<path d="M{izq:.1f},{y + 17}V{y + 22}H{der:.1f}V{y + 17}" fill="none" stroke="#55534e"/>'
                       + texto(f"{(izq + der) / 2:.1f}", y + 41, anio, 16, GRIS, 'text-anchor="middle"'))
    css = ".mes{animation:mes 7s ease-out infinite}@keyframes mes{0%{opacity:.25}6%,100%{opacity:1}}"
    svg("clientes.svg", w, h, cuerpo, css,
        "Proyectos para clientes. APYCAR: Outriders, sitio web de ventas y aplicación administrativa interna, agosto 2025 a diciembre 2026. "
        "Pollo Rebelde: Outsystem, ERP y punto de venta, en curso desde octubre 2026, entrega prevista en octubre 2027.")


# ------------------------------------------------------------------ áreas
def areas():
    w, h, p = 840, 390, 6
    edificio = dibujo("""
......###########
......#.#.#.#.#.#
......###########
......#.#.#.#.#.#
#################
#.#.#.#.#.#.#.#.#
#################
#.#.#.#.#.#.#.#.#
#################
#################
#################
""")
    ventanas = [[(9, 1), (13, 1), (3, 5)], [(7, 3), (11, 5), (1, 7)], [(15, 3), (5, 7), (13, 7)]]
    camion = dibujo("""
.................
##########.......
##########.####..
##########.#..##.
##########.#...##
##########.######
##########.######
#################
..###......###...
..###......###...
""")
    recibo = dibujo("""
.############
.#..........#
.#.######...#
.#..........#
.#.####..##.#
.#..........#
.#.#####.##.#
.#..........#
.#......###.#
.##.##.##.###
""")
    clips = dibujo("""
#######.#########
#######.#########
.................
...#########.####
...#########.####
.................
##########.#####.
##########.#####.
""")
    movil = dibujo("""
#########
#.......#
#.......#
#.......#
#.......#
#.......#
#.......#
#.......#
#.......#
#...#...#
#########
""")
    mensajes = [[(c, f) for c in range(2, 6) for f in (2,)], [(c, f) for c in range(4, 7) for f in (4,)],
                [(c, f) for c in range(2, 7) for f in (6, 7)]]
    tres = dibujo("""
..######..
.##....##.
.......##.
......##..
...####...
......##..
.......##.
.##....##.
..######..
""")
    ruido = random.Random(7).sample([(c, f) for c in range(14) for f in range(11)], 48)

    def capas(i, x, y):
        if i == 0:
            return pixeles(edificio, x, y, p, "#77756f") + "".join(
                pixeles(c, x, y, p, HUESO, f'class="celda" style="animation-delay:{k * .7}s"') for k, c in enumerate(ventanas))
        if i == 1:
            return '<g class="viaje">' + pixeles(camion, x, y, p) + "</g>"
        if i == 2:
            return (pixeles([(c, 0) for c in range(14)], x, y, p)
                    + f'<svg x="{x}" y="{y + p}" width="90" height="62"><g class="papel">' + pixeles(recibo, 0, 0, p) + "</g></svg>")
        if i == 3:
            return (pixeles(clips, x, y + p, p, "#8d8b85") + '<g class="cabezal">'
                    + pixeles([(0, f) for f in range(11)], x, y - p / 2, p) + "</g>")
        if i == 4:
            return pixeles(movil, x + 4 * p, y, p, "#8d8b85") + "".join(
                pixeles(m, x + 4 * p, y, p, HUESO, f'class="celda" style="animation-delay:{k * .7}s"')
                for k, m in enumerate(mensajes))
        return (pixeles(ruido, x, y, p, "#8d8b85", 'class="ruido"')
                + pixeles(tres, x + 2 * p, y + p, p, HUESO, 'class="cifra"'))

    nombres = ["ERP y gestión", "Logística de vehículos", "Puntos de venta",
               "Editores de video", "Aplicaciones móviles", "IA y machine learning"]
    donde = ["Outriders y Outsystem", "Outriders", "Outsystem, en curso", "Hexcut", "Proyectos personales", "Hexcut"]
    cuerpo = panel(w, h) + titulo_seccion("QUÉ CONSTRUYO")
    for i, nombre in enumerate(nombres):
        x, y = 36 + (i % 3) * 264, 78 + (i // 3) * 150
        cuerpo += (f'<g transform="translate({x},{y})"><rect width="240" height="78" fill="url(#px)"/>'
                   + capas(i, 6 if i == 1 else 66, 6) + "</g>" + texto(x + 1, y + 104, nombre, 19) + texto(x + 1, y + 126, donde[i], 16, GRIS))
    css = """
.celda{animation:celda 5s steps(1) infinite}@keyframes celda{0%{opacity:0}12%,100%{opacity:1}}
.viaje{animation:viaje 6s steps(20) infinite alternate}@keyframes viaje{to{transform:translateX(120px)}}
.papel{animation:papel 5s steps(10) infinite}@keyframes papel{0%{transform:translateY(-60px)}45%,100%{transform:none}}
.cabezal{animation:cabezal 5s steps(17) infinite}@keyframes cabezal{to{transform:translateX(102px)}}
.ruido{opacity:0;animation:ruido 6s steps(1) infinite}@keyframes ruido{0%{opacity:1}25%{opacity:.55}40%,100%{opacity:0}}
.cifra{animation:cifra 6s steps(1) infinite}@keyframes cifra{0%{opacity:0}25%{opacity:.5}40%,100%{opacity:1}}
"""
    svg("areas.svg", w, h, cuerpo, css, "Qué construyo: " + ", ".join(nombres), patron("px", p))


# ------------------------------------------------------------------ tecnologías
def tecnologias():
    w, h = 840, 350
    grupos = [
        ("Lenguajes", [("csharp", "C#"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
                       ("python", "Python"), ("rust", "Rust"), ("cplusplus", "C++"), ("dart", "Dart")]),
        ("Datos, aplicaciones y despliegue", [("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("supabase", "Supabase"),
                                            ("electron", "Electron"), ("flutter", "Flutter"), ("vercel", "Vercel")]),
    ]
    cuerpo = panel(w, h) + titulo_seccion("CON QUÉ TRABAJO")
    for g, (grupo, items) in enumerate(grupos):
        y = 94 + g * 130
        cuerpo += texto(34, y, grupo, 17, GRIS)
        ancho = 772 / len(items)
        for i, (archivo, nombre) in enumerate(items):
            cx = 34 + ancho * (i + .5)
            cuerpo += (logo(archivo, f"{cx - 24:.1f}", y + 16, 48)
                       + texto(f"{cx:.1f}", y + 88, nombre, 17, HUESO, 'text-anchor="middle"'))
    svg("tecnologias.svg", w, h, cuerpo, "", "Tecnologías: " + ", ".join(n for _, it in grupos for _, n in it))


# ------------------------------------------------------------------ contacto
def boton(archivo, nombre, ancho=190):
    cuerpo = (f'<path d="{corte(.5, .5, ancho - 1, 51, 12)}" fill="{FONDO}" stroke="#4a4945"/>'
              + logo(archivo, 22, 14, 24) + texto(60, 32, nombre, 17))
    svg(f"{archivo}.svg", ancho, 52, cuerpo, "", nombre)


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    cabecera(); hexcut(); clientes(); areas(); tecnologias()
    boton("correo", "xerick_cid@outlook.com", 270)
    boton("facebook", "Facebook", 160)
    boton("instagram", "Instagram", 160)
    print("SVG generados en", SALIDA)
