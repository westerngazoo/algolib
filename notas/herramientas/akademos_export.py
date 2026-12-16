#!/usr/bin/env python3
"""Exporta las notas del curso a Akademos, como paquete para `akctl import`.

Uso:   python3 notas/herramientas/akademos_export.py            # todas las lecciones
       python3 notas/herramientas/akademos_export.py L00 L03    # solo esas
Salida: notas/akademos/algolib.json, notas/akademos/camino.json  (y los PNG de los diagramas en notas/akademos/png/)

Cada lección (`notas/LNN-*.md`, nunca un guion del profesor) es un curso de
Akademos; cada sección `## ` de la lección es una lección del curso con una
lectura. Un curso por lección porque el servidor acepta a lo sumo 2 MB por curso
guardado, y los diagramas incrustados pesan.

El texto es el de las notas: la conversión es mecánica. Akademos (R-0110)
dibuja tal cual las pestañas `::: {.tabs}`, los bloques ```{.c .x} (con su
botón «Copiar»; la salida `.salida`, sin él) y las soluciones
`<details><summary>…</summary>`. Lo que todavía no dibuja se reescribe:
  - tablas            → listas, una fila por viñeta
  - citas `>`         → párrafos
  - `---`             → se quita
  - ```{.rust .no-compila} fuera de pestañas → una nota «(no compila, a propósito)» antes
  - diagramas SVG     → PNG incrustado (Akademos no acepta SVG: puede llevar
                        scripts). Se renderizan con Chrome sin ventana; sin
                        Chrome, queda el texto alternativo en cursiva.
"""
import base64
import json
import pathlib
import re
import shutil
import subprocess
import sys

NOTAS = pathlib.Path(__file__).resolve().parent.parent
OUT = NOTAS / "akademos"
CHROME = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome",
    "chromium",
]
CURSO = "Estructuras de Datos y Algoritmos"


# ── conversión pura (probada en test_akademos_export.py) ────────────────────


def cells(row):
    """Las celdas de una fila de tabla, con `\\|` como barra literal."""
    parts = re.split(r"(?<!\\)\|", row.strip().strip("|"))
    return [p.strip().replace("\\|", "|") for p in parts]


def bold(cell):
    """The cell in bold, unless it already has emphasis (`****x****` renders as text)."""
    return cell if "*" in cell else f"**{cell}**"


def table(rows):
    """Una tabla Markdown (encabezado, separador, filas) como lista."""
    head = cells(rows[0])
    out = []
    for r in rows[2:]:
        c = cells(r)
        first = [bold(c[0])] if c[0] else []
        rest = [f"{h}: {v}" for h, v in zip(head[1:], c[1:]) if v]
        out.append("- " + " · ".join(first + rest))
    return out


def convert(lines, image=lambda alt, path: f"_[{alt}]_"):
    """Las líneas de una nota en el Markdown que Akademos dibuja.

    `image(alt, path)` da el Markdown de un diagrama SVG.
    """
    body, i, in_tabs = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if re.match(r"^:::\s*\{[^}]*\.tabs[^}]*\}\s*$", ln.strip()):
            in_tabs = True
        elif ln.strip() == ":::":
            in_tabs = False
        sep = i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?\s*$", lines[i + 1])
        if ln.startswith("|") and sep:
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            body += table(lines[i:j])
            i = j
            continue
        if ln.startswith("```"):
            # a code block passes whole: Akademos reads its language and `.salida`
            if "no-compila" in ln and not in_tabs:
                body += ["_(no compila, a propósito)_", ""]
            body.append(ln)
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                body.append(lines[i])
                i += 1
            if i < len(lines):
                body.append(lines[i])
            i += 1
            continue
        if ln.strip() == "---":
            i += 1
            continue
        if ln.startswith(">"):
            ln = ln[1:].lstrip()
        ln = re.sub(r"!\[([^\]]*)\]\(([^)]+\.svg)\)", lambda m: image(m.group(1), m.group(2)), ln)
        body.append(ln)
        i += 1
    return body


def sections(body):
    """El título de la nota y sus secciones `## ` como (título, líneas).

    Lo que va antes de la primera sección abre la primera.
    """
    title = body[0].lstrip("# ").strip()
    out, cur, name = [], [], None
    for ln in body[1:]:
        if ln.startswith("## "):
            if name is not None or any(x.strip() for x in cur):
                out.append((name, cur))
            name, cur = ln[3:].strip(), []
        else:
            cur.append(ln)
    out.append((name, cur))
    if out[0][0] is None and len(out) > 1:
        pre = out.pop(0)[1]
        out[0] = (out[0][0], pre + [""] + out[0][1])
    return title, out


def tidy(lines):
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines).strip())


def unnumbered(name):
    """A section title without its «3. » prefix: Akademos numbers the lessons itself."""
    return re.sub(r"^\d+(\.\d+)*\.?\s+", "", name)


def edges(courses):
    """Cada curso, prerrequisito del siguiente: L00 → L01 → … (Akademos los muestra como un camino).

    Solo entre cursos presentes en el paquete, para que exportar unas pocas lecciones no deje aristas sueltas.
    """
    return [
        {"from_title": a["title"], "to_title": b["title"], "kind": "prerequisite"}
        for a, b in zip(courses, courses[1:])
    ]


def path_seed(courses):
    """El camino «Algoritmos»: los cursos del paquete en orden (para `akctl import-path`)."""
    return {
        "slug": "algoritmos",
        "title": CURSO,
        "summary": "De los prerrequisitos a primos y Miller–Rabin, lección por lección.",
        "area": "COM",
        "steps": [{"course": c["title"]} for c in courses],
    }


def course(md_name, text, image=lambda alt, path: f"_[{alt}]_", lab=None):
    """La nota `md_name` como curso del paquete de `akctl import`.

    `lab`, si lo hay, es el Markdown del lab: va como última lección del curso.
    """
    title, secs = sections(convert(text.split("\n"), image))
    code = md_name[:3]
    lessons = [
        {"title": unnumbered(n), "items": [{"kind": "reading", "title": n, "markdown": tidy(b)}]}
        for n, b in secs
    ]
    if lab:
        lessons.append({"title": f"Lab {code[1:]}", "items": [{"kind": "reading", "title": f"Lab {code[1:]}", "markdown": lab}]})
    return {
        "title": f"Algoritmos · {code} — {title.split(' — ', 1)[-1]}",
        "summary": f"{CURSO}. {title}.",
        "modules": [{"title": title, "lessons": lessons}],
    }


# ── E/S: los diagramas y el archivo ─────────────────────────────────────────


def chrome():
    for c in CHROME:
        if pathlib.Path(c).exists() or shutil.which(c):
            return c
    return None


def png_of(svg, browser):
    """El SVG como PNG, renderizado una vez con Chrome a su tamaño (×1.5)."""
    png = OUT / "png" / (svg.stem + ".png")
    if png.exists() and png.stat().st_mtime >= svg.stat().st_mtime:
        return png
    box = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg.read_text(encoding="utf-8"))
    if not (browser and box):
        return None
    w, h = (round(float(v)) for v in box.groups())
    png.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--force-device-scale-factor=1.5", f"--window-size={w},{h}",
         f"--screenshot={png}", svg.as_uri()],
        check=False, capture_output=True,
    )
    return png if png.exists() else None


def main(wanted):
    browser = chrome()
    if not browser:
        print("· sin Chrome: los diagramas quedan como texto alternativo", file=sys.stderr)

    def image(alt, path):
        png = png_of(NOTAS / path, browser)
        if not png:
            return f"_[{alt}]_"
        return f"![{alt}](data:image/png;base64,{base64.b64encode(png.read_bytes()).decode()})"

    notes = sorted(p for p in NOTAS.glob("L[0-9][0-9]-*.md") if "guion" not in p.name)
    if wanted:
        notes = [p for p in notes if p.name[:3] in wanted]
        missing = set(wanted) - {p.name[:3] for p in notes}
        if missing:
            sys.exit(f"✗ no hay notas para {', '.join(sorted(missing))}")
    from akademos_clase import lab_paths, lab_reading  # here: akademos_clase imports this module

    def lab_of(p):
        paths = lab_paths(p.name[:3])
        return lab_reading(p.name[:3], paths) if paths else None

    courses = [course(p.name, p.read_text(encoding="utf-8"), image, lab_of(p)) for p in notes]
    OUT.mkdir(exist_ok=True)
    dest = OUT / "algolib.json"
    bundle = {
        "source": f"algolib — {CURSO}: las notas, exportadas por notas/herramientas/akademos_export.py.",
        "courses": courses,
        "edges": edges(courses),
    }
    dest.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "camino.json").write_text(json.dumps(path_seed(courses), ensure_ascii=False, indent=2), encoding="utf-8")
    for c in courses:
        size = len(json.dumps(c, ensure_ascii=False).encode()) // 1024
        warn = "  ⚠ pasa de 2 MB: el servidor lo rechazará" if size > 2000 else ""
        print(f"✓ {c['title']}: {len(c['modules'][0]['lessons'])} secciones, {size} KiB{warn}")
    print(f"→ {dest.relative_to(NOTAS.parent)}")


if __name__ == "__main__":
    main(sys.argv[1:])
