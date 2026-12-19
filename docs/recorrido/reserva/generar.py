"""Flujo de aprobación en Android, en español e inglés, para escritorio y móvil.

Ejecuta python docs/recorrido/reserva/generar.py --fonts RUTA con fontTools y
TeX Gyre Pagella (OTF). Sin --fonts se consultan las fuentes de TeX Live.
Las rutas se comprueban en reservations.controller.ts y en el cliente móvil.
"""
from argparse import ArgumentParser
from html import escape
from pathlib import Path
from subprocess import check_output

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
PALETTE = (("#E7EAF0", "#2B467B"), ("#FFEED3", "#805619"), ("#E7F2DF", "#1B5C28"))
CONTENT = {
    "es": ("De la solicitud a la confirmación", (
        ("1. Solicitud", "La aplicación envía la fecha,", "el horario y el número de", "personas. Recibe un código.", "POST · Crear la reserva"),
        ("2. Comprobante", "El cliente puede cambiar", "la imagen sin perder el", "código de su solicitud.", "PUT · Adjuntar la imagen"),
        ("3. Confirmación", "El administrador revisa", "la imagen vigente y aprueba", "la misma solicitud.", "PATCH · Aprobar la reserva"),
    )),
    "en": ("From request to confirmation", (
        ("1. Request", "The app sends the date,", "time and party size. It gets", "a booking code in return.", "POST · Create the booking"),
        ("2. Payment receipt", "Guests can replace the", "image and keep their", "original booking code.", "PUT · Attach the image"),
        ("3. Confirmation", "The manager reviews the", "current image and approves", "the same request.", "PATCH · Approve the booking"),
    )),
}


def check_routes():
    api = (ROOT / "apps/api/src/reservations/reservations.controller.ts").read_text("utf-8")
    app = (ROOT / "apps/mobile/src/services/reservations.service.ts").read_text("utf-8")
    for route in ("@Post()", "@Put('mias/:id/comprobante')", "@Patch(':id/aprobar')"):
        assert route in api, route
    for path in ("'/reservas'", "/reservas/mias/${id}/comprobante", "/admin/reservas/${id}/aprobar"):
        assert path in app, path


def layout(lang, narrow, fonts):
    title, sections = CONTENT[lang]
    definitions, body = {}, []
    width, height = (360, 746) if narrow else (1120, 238)

    # Trazamos las letras una vez para que GitHub conserve la tipografía del diagrama.
    def label(text, baseline, style="regular", size=21, color="#15181A"):
        font = fonts[style]
        cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
        units = size / font["head"].unitsPerEm
        x, line = 0, []
        for ch in text:
            glyph = cmap[ord(ch)]
            if ch != " ":
                code = style[0] + str(ord(ch))
                if code not in definitions:
                    pen = SVGPathPen(glyphs)
                    glyphs[glyph].draw(pen)
                    definitions[code] = f'<path id="{code}" d="{pen.getCommands()}"/>'
                line.append(f'<use xlink:href="#{code}" x="{x}"/>')
            x += font["hmtx"][glyph][0]
        assert x * units < 301, (text, x * units)
        left = (324 - x * units) / 2
        body.append(f'<g aria-label="{escape(text)}" fill="{color}" '
                    f'transform="translate({left:.3f} {baseline}) scale({units} {-units})">'
                    + "".join(line) + "</g>")

    for i, (heading, *lines, action) in enumerate(sections):
        tint, ink = PALETTE[i]
        x, y = (18, 18 + 254 * i) if narrow else (18 + 380 * i, 18)
        body.extend([f'<g transform="translate({x} {y})">',
                     f'<rect width="324" height="52" fill="{tint}"/>',
                     f'<path d="M0 0H324V202H0ZM0 52H324" fill="none" stroke="{ink}" stroke-width="1.35"/>'])
        label(heading, 34, "bold", 24, ink)
        for row, line in enumerate(lines):
            label(line, 86 + 27 * row)
        label(action, 180, "italic", 19, ink)
        if i < 2:
            stem, tip = (("M162 202v42", "M162 253l-4 -10h8Z") if narrow
                         else ("M324 101h46", "M379 101l-10 4v-8Z"))
            body.extend([f'<path d="{stem}" stroke="#4F5B6E" stroke-width="1.6"/>',
                         f'<path d="{tip}" fill="#4F5B6E"/>'])
        body.append("</g>")
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"',
        f' width="{width}" height="{height}" viewBox="0 0 {width} {height}" xml:lang="{lang}"',
        ' role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">' + escape(" ".join(" ".join(s) for s in sections)) + '</desc>',
        '<defs>', *definitions.values(), '</defs>',
        f'<rect width="{width}" height="{height}" fill="#FFFFFF"/>', *body, '</svg>', ''
    ])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path)
    folder = parser.parse_args().fonts
    check_routes()
    fonts = {}
    for style in ("regular", "bold", "italic"):
        name = f"texgyrepagella-{style}.otf"
        file = folder / name if folder else check_output(["kpsewhich", name], text=True).strip()
        fonts[style] = TTFont(file)
    for lang in CONTENT:
        for narrow in (False, True):
            filename = f"flow.{lang}{'.narrow' if narrow else ''}.svg"
            (OUT / filename).write_bytes(layout(lang, narrow, fonts).encode("utf-8"))
