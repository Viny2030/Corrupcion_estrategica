"""Las etiquetas del grafo no se pisan. Corre con node las funciones tal como están en static/index.html."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HTML = (Path(__file__).parent.parent / "static" / "index.html").read_text(encoding="utf-8")


def funcion(nombre):
    m = re.search(rf"^  function {nombre}\(.*?^  }}$", HTML, re.M | re.S)
    assert m, f"falta la función {nombre}"
    return m.group(0)


@pytest.mark.skipif(not shutil.which("node"), reason="hace falta node")
def test_con_las_fuerzas_del_grafo_las_etiquetas_no_se_pisan():
    # corre el tick() real (repulsión, resortes, centro y separación) con 45 nodos, como la vista inicial
    js = funcion("separarEtiquetas") + funcion("altoNecesario") + funcion("tick") + """
    let s = 1; const azar = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const canvas = {width: 953, height: 680}, dragNode = null;
    const nodes = Array.from({length: 45}, (_, i) => ({r: 9, bw: 70 + (i % 5) * 30, alto: 26 + (i % 3) * 13,
      vx: 0, vy: 0, x: 0, y: 0}));
    canvas.height = altoNecesario(nodes, canvas.width, 680);
    nodes.forEach(n => { n.x = canvas.width * (0.2 + azar() * 0.6); n.y = canvas.height * (0.2 + azar() * 0.6); });
    const edges = nodes.slice(1).map((b, i) => ({a: nodes[Math.floor(azar() * (i + 1))], b}));
    for (let i = 0; i < 900; i++) tick();
    let pisadas = 0, fuera = 0;
    nodes.forEach((a, i) => {
      if (a.x - a.bw / 2 < -1 || a.x + a.bw / 2 > canvas.width + 1 || a.y + a.alto > canvas.height + 1) fuera++;
      nodes.slice(i + 1).forEach(b => {
        const ox = (a.bw + b.bw) / 2 - Math.abs(a.x - b.x);
        const oy = Math.min(a.y + a.alto, b.y + b.alto) - Math.max(a.y - a.r, b.y - b.r);
        if (ox > 4 && oy > 4) pisadas++;
      });
    });
    console.log(JSON.stringify({pisadas, fuera}));
    """
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True)
    assert json.loads(r.stdout) == {"pisadas": 0, "fuera": 0}


def test_el_motor_usa_la_separacion():
    assert "separarEtiquetas(nodes, w, h, dragNode)" in HTML and "altoNecesario(nodes," in HTML
