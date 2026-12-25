"""Genera los SVG del perfil. Uso: python scripts/generar.py

GitHub no permite CSS ni JavaScript en un README, pero sí anima los SVG
que se cargan como imagen. Por eso todo el diseño vive en estos archivos.
"""
from pathlib import Path
from xml.sax.saxutils import escape

SALIDA = Path(__file__).resolve().parent.parent / "assets"

# Paleta compartida con Hexcut
FONDO, PANEL, LINEA = "#0e1014", "#14171d", "#2a303b"
TEXTO, TENUE = "#e8ebf0", "#9098a8"
MENTA, AZUL, VIOLETA, AMBAR, CIAN = "#35e0b4", "#3d7dff", "#b27bff", "#ffb445", "#2fc6e0"
ROJO = "#d71921"  # punto de Nothing: se usa una sola vez, en la cabecera

MONO = "'Space Mono','JetBrains Mono',Consolas,monospace"
SANS = "'Space Grotesk','Segoe UI',system-ui,sans-serif"


def texto(x, y, contenido, tam=14, color=TEXTO, fuente=SANS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{fuente}" font-size="{tam}" '
            f'fill="{color}" {extra}>{escape(contenido)}</text>')


def etiqueta(x, y, contenido, color=TENUE, tam=12, extra=""):
    return texto(x, y, contenido.upper(), tam, color, MONO, f'letter-spacing="1.6" {extra}')


def hexagono(cx, cy, r, extra=""):
    h = r * 0.866
    puntos = [(cx - r, cy), (cx - r / 2, cy - h), (cx + r / 2, cy - h),
              (cx + r, cy), (cx + r / 2, cy + h), (cx - r / 2, cy + h)]
    return f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in puntos)}" {extra}/>'


def chaflan(x, y, w, h, c=12):
    """Rectángulo con esquinas cortadas: el híbrido cuadrado-hexágono."""
    return (f"M{x + c},{y} H{x + w - c} L{x + w},{y + c} V{y + h - c} L{x + w - c},{y + h} "
            f"H{x + c} L{x},{y + h - c} V{y + c} Z")


def cristal(x, y, w, h, c=12):
    d = chaflan(x, y, w, h, c)
    return f'<path d="{d}" fill="url(#vidrio)" stroke="url(#borde)" stroke-width="1"/>'


def svg(nombre, ancho, alto, cuerpo, css="", titulo=""):
    doc = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" role="img" aria-label="{escape(titulo)}">
<title>{escape(titulo)}</title>
<defs>
<pattern id="puntos" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#ffffff" opacity=".07"/></pattern>
<linearGradient id="vidrio" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".085"/><stop offset="1" stop-color="#ffffff" stop-opacity=".022"/></linearGradient>
<linearGradient id="borde" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".28"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".06"/><stop offset="1" stop-color="{MENTA}" stop-opacity=".35"/></linearGradient>
<radialGradient id="halo"><stop offset="0" stop-color="{MENTA}" stop-opacity=".22"/><stop offset="1" stop-color="{MENTA}" stop-opacity="0"/></radialGradient>
<radialGradient id="halo2"><stop offset="0" stop-color="{VIOLETA}" stop-opacity=".18"/><stop offset="1" stop-color="{VIOLETA}" stop-opacity="0"/></radialGradient>
</defs>
<style>{css}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}</style>
{cuerpo}
</svg>'''
    (SALIDA / nombre).write_text(doc, encoding="utf-8")


def lienzo(ancho, alto):
    d = chaflan(0.5, 0.5, ancho - 1, alto - 1, 18)
    return (f'<path d="{d}" fill="{FONDO}" stroke="{LINEA}"/>'
            f'<path d="{d}" fill="url(#puntos)"/>')


# ---------------------------------------------------------------- cabecera
LETRAS = {
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
}


def cabecera():
    paso, x0, y0 = 9.4, 44, 76
    puntos, col = [], 0
    for letra in "ERICK LOPEZ":
        if letra == " ":
            col += 3
            continue
        for f, fila in enumerate(LETRAS[letra]):
            for c, bit in enumerate(fila):
                if bit == "1":
                    puntos.append(f'<circle class="p" cx="{x0 + (col + c) * paso:.1f}" cy="{y0 + f * paso:.1f}" '
                                  f'r="3.5" style="animation-delay:{(col + c) * 18}ms"/>')
        col += 6
    fin = x0 + (col - 1) * paso
    hexes = "".join(
        f'<g class="flota" style="animation-delay:{d}s">'
        + hexagono(cx, cy, r, f'fill="none" stroke="{color}" stroke-opacity=".55" stroke-width="1.2"')
        + "</g>"
        for cx, cy, r, color, d in [(752, 62, 30, MENTA, 0), (798, 118, 18, VIOLETA, -2),
                                    (726, 130, 11, AZUL, -4)])
    cuerpo = (
        lienzo(840, 240)
        + '<circle cx="770" cy="70" r="150" fill="url(#halo)"/><circle cx="90" cy="220" r="170" fill="url(#halo2)"/>'
        + etiqueta(44, 44, "México · disponible como freelance")
        + f'<circle class="rec" cx="28" cy="40" r="4" fill="{ROJO}"/>'
        + hexes
        + f'<g fill="#ffffff">{"".join(puntos)}</g>'
        + f'<circle cx="{fin + 14:.1f}" cy="{y0 + 6 * paso:.1f}" r="4" fill="{MENTA}"/>'
        + cristal(32, 158, 776, 58)
        + texto(52, 184, "Estudiante de Ingeniería en Software (UTM) y desarrollador freelance", 17)
        + texto(52, 204, "Aplicaciones a la medida para empresas y experimentos con IA", 14, TENUE)
    )
    css = """
.p { animation: enciende .5s ease-out both; }
@keyframes enciende { from { opacity: .22 } to { opacity: 1 } }
.flota { animation: flota 7s ease-in-out infinite; }
@keyframes flota { 50% { transform: translateY(-7px) } }
.rec { animation: rec 2s steps(2, start) infinite; }
@keyframes rec { 50% { opacity: .25 } }
"""
    svg("cabecera.svg", 840, 240, cuerpo, css,
        "Erick Lopez: estudiante de Ingeniería en Software en la UTM y desarrollador freelance en México")


# ---------------------------------------------------------------- experiencia
def icono_erp(x, y, c):
    return "".join(
        f'<rect class="barra" x="{x + i * 12}" y="{y}" width="7" height="34" fill="{c}" '
        f'style="animation-delay:{i * .25}s;opacity:{.45 + i * .18}"/>' for i in range(4))


def icono_ruta(x, y, c):
    camino = f"M{x},{y + 30} H{x + 16} L{x + 28},{y + 6} H{x + 46}"
    return (f'<path d="{camino}" fill="none" stroke="{c}" stroke-opacity=".4" stroke-width="2" stroke-dasharray="3 4"/>'
            + hexagono(x, y + 30, 5, f'fill="{c}" fill-opacity=".5"')
            + hexagono(x + 46, y + 6, 5, f'fill="{c}"')
            + f'<circle r="4" fill="#ffffff"><animateMotion dur="3.2s" repeatCount="indefinite" path="{camino}"/></circle>')


def icono_venta(x, y, c):
    lineas = "".join(
        f'<rect class="ticket" x="{x + 8}" y="{y + 6 + i * 8}" width="{w}" height="3" fill="{c}" '
        f'style="animation-delay:{i * .4}s"/>' for i, w in enumerate([28, 20, 24]))
    return (f'<path d="M{x},{y} h44 v36 l-5.5,-4 -5.5,4 -5.5,-4 -5.5,4 -5.5,-4 -5.5,4 -5.5,-4 -5.5,4 z" '
            f'fill="none" stroke="{c}" stroke-opacity=".5" stroke-width="1.5"/>' + lineas)


def icono_video(x, y, c):
    clips = "".join(
        f'<rect x="{x + a}" y="{y + f}" width="{w}" height="8" rx="2" fill="{c}" fill-opacity="{o}"/>'
        for a, f, w, o in [(0, 3, 26, .7), (28, 3, 18, .35), (8, 15, 30, .5), (0, 27, 20, .35), (22, 27, 24, .7)])
    return clips + f'<g class="cabezal"><rect x="{x}" y="{y - 2}" width="2" height="41" fill="#ffffff"/></g>'


def icono_gestion(x, y, c):
    salida = ""
    for i in range(3):
        cy = y + 6 + i * 13
        salida += (hexagono(x + 7, cy, 6, f'fill="none" stroke="{c}" stroke-width="1.5"')
                   + f'<path class="marca" d="M{x + 4},{cy} l2.5,2.5 4,-4.5" fill="none" stroke="#ffffff" '
                     f'stroke-width="1.6" style="animation-delay:{i * .6}s"/>'
                   + f'<rect x="{x + 18}" y="{cy - 2}" width="{28 - i * 5}" height="3" fill="{c}" fill-opacity=".45"/>')
    return salida


def icono_ia(x, y, c):
    a = [(x + 4, y + 6), (x + 4, y + 30)]
    b = [(x + 23, y), (x + 23, y + 18), (x + 23, y + 36)]
    s = (x + 42, y + 18)
    redes = "".join(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{c}" stroke-opacity=".35"/>'
                    for grupo, sig in [(a, b), (b, [s])] for p in grupo for q in sig)
    nodos = "".join(
        f'<circle class="nodo" cx="{px}" cy="{py}" r="3.6" fill="{c}" style="animation-delay:{d}s"/>'
        for capa, d in [(a, 0), (b, .4), ([s], .8)] for px, py in capa)
    return redes + nodos


def experiencia():
    areas = [
        ("ERP a la medida", "Aplicaciones administrativas", "para empresas", MENTA, icono_erp),
        ("Logística", "Control y seguimiento", "de vehículos", AZUL, icono_ruta),
        ("Puntos de venta", "Cobro y operación", "en mostrador", AMBAR, icono_venta),
        ("Editores de video", "Líneas de tiempo, efectos", "y exportación", VIOLETA, icono_video),
        ("Sistemas de gestión", "Organización de procesos", "y registros", CIAN, icono_gestion),
        ("IA y machine learning", "Modelos, agentes", "y experimentos", MENTA, icono_ia),
    ]
    cuerpo = lienzo(840, 372) + '<circle cx="420" cy="190" r="260" fill="url(#halo2)"/>' + etiqueta(32, 42, "Áreas en las que he trabajado")
    for i, (nombre, l1, l2, color, icono) in enumerate(areas):
        x, y = 32 + (i % 3) * 262, 62 + (i // 3) * 148
        cuerpo += (cristal(x, y, 252, 136)
                   + icono(x + 20, y + 20, color)
                   + texto(x + 20, y + 85, nombre, 17, TEXTO, SANS, 'font-weight="600"')
                   + texto(x + 20, y + 107, l1, 13, TENUE)
                   + texto(x + 20, y + 124, l2, 13, TENUE))
    css = """
.barra { transform-box: fill-box; transform-origin: bottom; animation: crece 2.8s ease-in-out infinite alternate; }
@keyframes crece { from { transform: scaleY(.3) } to { transform: scaleY(1) } }
.ticket { transform-box: fill-box; transform-origin: left; animation: imprime 3s ease-out infinite; }
@keyframes imprime { 0% { transform: scaleX(0) } 30%, 100% { transform: scaleX(1) } }
.cabezal { animation: barre 4s linear infinite; }
@keyframes barre { to { transform: translateX(46px) } }
.marca { stroke-dasharray: 12; animation: tacha 3.6s ease-out infinite; }
@keyframes tacha { 0% { stroke-dashoffset: 12 } 25%, 100% { stroke-dashoffset: 0 } }
.nodo { animation: pulso 2.4s ease-in-out infinite; }
@keyframes pulso { 50% { opacity: .25 } }
"""
    svg("experiencia.svg", 840, 372, cuerpo, css,
        "Experiencia: ERP a la medida, logística de vehículos, puntos de venta, editores de video, "
        "sistemas de gestión, IA y machine learning")


# ---------------------------------------------------------------- proyectos
def hexcut():
    cuerpo = (lienzo(840, 190) + '<circle cx="90" cy="60" r="180" fill="url(#halo)"/>'
              + etiqueta(32, 42, "Proyecto principal · código abierto · MIT", MENTA)
              + hexagono(52, 82, 20, f'fill="{MENTA}"')
              + texto(84, 94, "Hexcut", 34, TEXTO, SANS, 'font-weight="700"')
              + texto(32, 132, "Editor de video gratuito para Windows", 16)
              + texto(32, 154, "que puedes manejar tú o una IA", 16, TENUE))
    # Miniatura de línea de tiempo
    cuerpo += cristal(420, 30, 388, 130)
    for fila, clips in enumerate([[(0, 120, AMBAR), (124, 96, AMBAR)],
                                  [(48, 250, AZUL)],
                                  [(0, 190, AZUL), (194, 160, CIAN)],
                                  [(20, 320, VIOLETA)]]):
        for i, (a, w, color) in enumerate(clips):
            cuerpo += (f'<rect class="clip" x="{436 + a}" y="{48 + fila * 25}" width="{w}" height="18" rx="3" '
                       f'fill="{color}" fill-opacity=".28" stroke="{color}" style="animation-delay:{fila * .18 + i * .1}s"/>')
    cuerpo += (f'<g class="cabezal"><rect x="436" y="40" width="2" height="108" fill="{MENTA}"/>'
               + hexagono(437, 40, 6, f'fill="{MENTA}"') + "</g>")
    css = """
.clip { animation: entra .6s ease-out both; }
@keyframes entra { from { opacity: .3; transform: translateX(-14px) } to { opacity: 1 } }
.cabezal { animation: barre 7s linear infinite; }
@keyframes barre { to { transform: translateX(354px) } }
"""
    svg("hexcut.svg", 840, 190, cuerpo, css, "Hexcut: editor de video gratuito para Windows, manejable por una persona o una IA")


def clientes():
    # Eje en meses: 0 = agosto 2025, 27 = fin de octubre 2027
    x0, ancho = 44, 752
    mx = lambda m: x0 + ancho * m / 27
    cuerpo = (lienzo(840, 262) + '<circle cx="700" cy="60" r="220" fill="url(#halo)"/>'
              + etiqueta(32, 42, "Proyectos para clientes"))
    proyectos = [
        ("Outriders", "APYCAR", "Detalles privados por confidencialidad",
         "ago 2025 — dic 2026", 0, 17, AZUL),
        ("Outsystem", "Pollo Rebelde (antes Chen Pollo)", "ERP a la medida y punto de venta para sus sucursales",
         "oct 2026 — oct 2027 (previsto)", 14, 27, AMBAR),
    ]
    for i, (nombre, empresa, detalle, fechas, ini, fin, color) in enumerate(proyectos):
        y = 60 + i * 88
        cuerpo += (cristal(32, y, 776, 78)
                   + hexagono(56, y + 24, 8, f'fill="{color}"')
                   + texto(74, y + 30, nombre, 19, TEXTO, SANS, 'font-weight="600"')
                   + texto(180, y + 30, empresa, 14, color)
                   + etiqueta(788, y + 29, fechas, TENUE, 12, 'text-anchor="end"')
                   + texto(48, y + 52, detalle, 13, TENUE)
                   + f'<rect x="{x0}" y="{y + 63}" width="{ancho}" height="4" rx="2" fill="{LINEA}"/>'
                   + f'<rect class="tramo" x="{mx(ini):.1f}" y="{y + 63}" width="{mx(fin) - mx(ini):.1f}" '
                     f'height="4" rx="2" fill="{color}" style="animation-delay:{i * .5}s"/>')
    cuerpo += (etiqueta(32, 250, "2025", TENUE, 11) + etiqueta(mx(5), 250, "2026", TENUE, 11)
               + etiqueta(mx(17), 250, "2027", TENUE, 11))
    css = """
.tramo { transform-box: fill-box; transform-origin: left; animation: avanza 6s ease-out infinite; }
@keyframes avanza { 0% { transform: scaleX(.08) } 30%, 100% { transform: scaleX(1) } }
"""
    svg("clientes.svg", 840, 262, cuerpo, css,
        "Proyectos para clientes: Outriders para APYCAR (agosto 2025 a diciembre 2026) y Outsystem para "
        "Pollo Rebelde (octubre 2026 a octubre 2027, previsto)")


# ---------------------------------------------------------------- tecnologías
def tecnologias():
    lista = [("Java", AMBAR), ("Kotlin", VIOLETA), ("TypeScript", AZUL), ("JavaScript", AMBAR),
             ("Python", CIAN), ("Rust", AMBAR), ("C++", AZUL), ("Electron", MENTA)]
    cuerpo = lienzo(840, 196) + etiqueta(32, 42, "Tecnologías con las que he trabajado")
    for i, (nombre, color) in enumerate(lista):
        x, y = 32 + (i % 4) * 196, 60 + (i // 4) * 60
        cuerpo += (cristal(x, y, 188, 50, 10)
                   + hexagono(x + 24, y + 25, 8, f'class="hex" fill="{color}" style="animation-delay:{i * .35}s"')
                   + texto(x + 44, y + 31, nombre, 16))
    css = """
.hex { animation: turno 2.8s ease-in-out infinite; }
@keyframes turno { 0%, 30%, 100% { opacity: .45 } 12% { opacity: 1 } }
"""
    svg("tecnologias.svg", 840, 196, cuerpo, css, "Tecnologías: " + ", ".join(n for n, _ in lista))


# ---------------------------------------------------------------- contacto
def boton(nombre, etiqueta_boton, color):
    cuerpo = (f'<path d="{chaflan(.5, .5, 189, 47, 12)}" fill="{FONDO}" stroke="{LINEA}"/>'
              + cristal(.5, .5, 189, 47)
              + hexagono(30, 24, 8, f'class="hex" fill="{color}"')
              + texto(52, 30, etiqueta_boton, 16)
              + texto(168, 30, "↗", 16, TENUE))
    css = ".hex { animation: late 3s ease-in-out infinite; } @keyframes late { 50% { opacity: .35 } }"
    svg(nombre, 190, 48, cuerpo, css, etiqueta_boton)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    cabecera()
    experiencia()
    hexcut()
    clientes()
    tecnologias()
    boton("facebook.svg", "Facebook", AZUL)
    boton("instagram.svg", "Instagram", VIOLETA)
    print("SVG generados en", SALIDA)
