"""La pestaña en inglés muestra el detalle completo de cada vector."""
import json
import re
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "static"
HTML = (STATIC / "index.html").read_text(encoding="utf-8")
JS = (STATIC / "panel_en.js").read_text(encoding="utf-8")
TABLA = json.loads(JS[JS.index("{"):JS.rindex("}") + 1])


def test_cada_interpretacion_nest_tiene_traduccion():
    bloque = HTML[HTML.index("const INTERPRETACION_NEST = {"):]
    bloque = bloque[:bloque.index("\n};")]
    textos = [json.loads(m) for m in re.findall(r'^\s*"[^"]+":\s*("(?:[^"\\]|\\.)*"),?\s*$', bloque, re.M)]
    assert textos and all(t in TABLA for t in textos)


def test_el_detalle_en_ingles_usa_las_traducciones():
    assert '<script src="/panel_en.js?v=' in HTML
    for campo in ("v.notas", "v.mecanismo", "v.contraparte_argentina"):
        assert f"enT({campo})" in HTML
