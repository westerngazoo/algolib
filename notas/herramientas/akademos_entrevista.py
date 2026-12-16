#!/usr/bin/env python3
"""Exporta el curso «Entrevista» a Akademos: un resumen y preguntas por lección.

Uso:   python3 notas/herramientas/akademos_entrevista.py            # todas las que hay
       python3 notas/herramientas/akademos_entrevista.py L05 L06    # solo esas
Entrada: notas/entrevista/LNN-entrevista.md
Salida:  notas/akademos/entrevista.json   paquete para `akctl import`

Un solo curso, «Algoritmos · Entrevista», con un módulo por lección. Cada
módulo tiene «Resumen» (la hoja de repaso, una lectura) y «Preguntas» (un quiz
por pregunta, que Akademos califica). El formato de cada archivo:

    # L05 — Entrevista: Ordenamiento
    ## Resumen
    …Markdown libre: la hoja de repaso…
    ## Preguntas
    ### ¿Enunciado de la pregunta?        ← un `###` por pregunta
    - [ ] opción falsa                     ← opción múltiple: exactamente una [x]
    - [x] opción correcta
    Por qué: la explicación que ve el alumno al corregir.

    ### ¿Cuántas comparaciones…?          ← numérica
    Número: 21
    Tolerancia: 0                          ← opcional (0 por defecto)
    Por qué: …

    ### Explica con tus palabras…          ← de texto: el alumno se autoevalúa
    Respuesta modelo: lo que esperas que diga.

Todo Markdown (con $…$, código, listas) es válido en el enunciado y en las
explicaciones; las marcas (`- [x]`, `Número:`, `Por qué:`, …) van al inicio de
línea y fuera de un bloque de código.
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from akademos_export import CURSO, NOTAS, OUT, tidy  # noqa: E402

ENTRADA = NOTAS / "entrevista"
TITULO = "Algoritmos · Entrevista"
# Lo que Akademos acepta (QuestionOf::problem): ver akademos_clase.py
MAX_PROMPT = 2_000
MAX_FEEDBACK = 4_000
MAX_COURSE_BYTES = 2 * 1024 * 1024

OPTION = re.compile(r"^- \[([ xX])\] (.+)$")
NUMBER = re.compile(r"^N[úu]mero:\s*(\S+)\s*$")
TOLERANCE = re.compile(r"^Tolerancia:\s*(\S+)\s*$")
WHY = re.compile(r"^Por qu[ée]:\s*(.*)$")
MODEL = re.compile(r"^Respuesta modelo:\s*(.*)$")


def _split(lines, level):
    """Las líneas, partidas en (título, líneas) por cada encabezado de ese nivel.

    Ignora los encabezados dentro de bloques de código. Lo anterior al primer
    encabezado se descarta.
    """
    out, fence, mark = [], False, "#" * level + " "
    for ln in lines:
        if ln.startswith("```"):
            fence = not fence
        if not fence and ln.startswith(mark):
            out.append((ln[len(mark):].strip(), []))
        elif out:
            out[-1][1].append(ln)
    return out


def question(title, lines):
    """La pregunta `###` como pregunta de Akademos (dict). Lanza ValueError si está mal formada."""
    prompt, options, answer, number, tol, why, model = [], [], None, None, 0.0, [], []
    sink, fence = prompt, False
    for ln in lines:
        if ln.startswith("```"):
            fence = not fence
        m = None if fence else (OPTION.match(ln) or NUMBER.match(ln) or TOLERANCE.match(ln) or WHY.match(ln) or MODEL.match(ln))
        if not m:
            sink.append(ln)
            continue
        if OPTION.match(ln):
            if m.group(1) != " ":
                if answer is not None:
                    raise ValueError(f"«{title}»: más de una opción marcada [x]")
                answer = len(options)
            options.append(m.group(2).strip())
            sink = []  # a line after an option, not a mark, is not part of anything
        elif NUMBER.match(ln):
            try:
                number = float(m.group(1).replace(",", "."))
            except ValueError:
                raise ValueError(f"«{title}»: «Número:» no es un número: {m.group(1)!r}") from None
        elif TOLERANCE.match(ln):
            try:
                tol = float(m.group(1).replace(",", "."))
            except ValueError:
                raise ValueError(f"«{title}»: «Tolerancia:» no es un número: {m.group(1)!r}") from None
        elif WHY.match(ln):
            sink = why
            why.append(m.group(1))
        else:
            sink = model
            model.append(m.group(1))
    text = "\n".join([title] + prompt).strip() if prompt and any(p.strip() for p in prompt) else title
    q = {"prompt": tidy(text.split("\n"))}
    kinds = [bool(options), number is not None, bool(model)]
    if sum(kinds) != 1:
        raise ValueError(f"«{title}»: debe ser de opción múltiple, o «Número:», o «Respuesta modelo:» (una sola)")
    if options:
        if len(options) < 2 or answer is None:
            raise ValueError(f"«{title}»: opción múltiple necesita 2+ opciones y una marcada [x]")
        q.update(kind="choice", options=options, answer=answer)
    elif number is not None:
        if tol < 0:
            raise ValueError(f"«{title}»: «Tolerancia:» no puede ser negativa")
        q.update(kind="number", number=number, tolerance=tol)
    else:
        q.update(kind="text", model=tidy(model))
    explain = tidy(why)
    if explain and q["kind"] != "text":
        q["explain"] = explain
    elif explain:
        q["model"] = tidy(model + [""] + why)
    for field, limit in (("prompt", MAX_PROMPT), ("explain", MAX_FEEDBACK), ("model", MAX_FEEDBACK)):
        if len(q.get(field, "")) > limit:
            raise ValueError(f"«{title}»: {field} pasa de {limit} caracteres")
    return q


def module(text):
    """El archivo de una lección como módulo de curso: {title, lessons}.

    Lanza ValueError si falta el título, «Resumen» o «Preguntas», o una pregunta
    está mal formada.
    """
    lines = text.split("\n")
    if not lines or not lines[0].startswith("# "):
        raise ValueError("el archivo debe empezar con «# LNN — Entrevista: título»")
    head = re.match(r"# (L\d\d) — Entrevista: (.+)$", lines[0])
    if not head:
        raise ValueError(f"título inválido: {lines[0]!r} (esperado «# LNN — Entrevista: título»)")
    parts = dict(_split(lines[1:], 2))
    for needed in ("Resumen", "Preguntas"):
        if needed not in parts:
            raise ValueError(f"falta la sección «## {needed}»")
    asked = _split(parts["Preguntas"], 3)
    if not asked:
        raise ValueError("«## Preguntas» no tiene ninguna pregunta «### …»")
    items = [
        {"kind": "quiz", "title": f"Pregunta {k}", "questions": [question(t, ls)]}
        for k, (t, ls) in enumerate(asked, 1)
    ]
    return {
        "title": f"{head.group(1)} — {head.group(2).strip()}",
        "lessons": [
            {"title": "Resumen", "items": [{"kind": "reading", "title": "Resumen", "markdown": tidy(parts["Resumen"])}]},
            {"title": "Preguntas", "items": items},
        ],
    }


def course(modules):
    """El curso «Entrevista» con esos módulos."""
    return {
        "title": TITULO,
        "summary": f"{CURSO}. Hoja de repaso y preguntas de entrevista de cada lección.",
        "modules": modules,
    }


def main(wanted):
    files = sorted(ENTRADA.glob("L[0-9][0-9]-entrevista.md"))
    if wanted:
        missing = set(wanted) - {p.name[:3] for p in files}
        if missing:
            sys.exit(f"✗ no hay entrevista para {', '.join(sorted(missing))}")
        files = [p for p in files if p.name[:3] in wanted]
    if not files:
        sys.exit(f"✗ no hay archivos en {ENTRADA.relative_to(NOTAS.parent)}")
    mods = []
    for p in files:
        try:
            mods.append(module(p.read_text(encoding="utf-8")))
        except ValueError as e:
            sys.exit(f"✗ {p.name}: {e}")
    c = course(mods)
    size = len(json.dumps(c, ensure_ascii=False).encode())
    if size > MAX_COURSE_BYTES:
        sys.exit(f"✗ el curso pasa de 2 MB ({size // 1024} KiB): el servidor lo rechazará")
    OUT.mkdir(exist_ok=True)
    dest = OUT / "entrevista.json"
    bundle = {"source": f"algolib — {CURSO}: notas/entrevista/, por akademos_entrevista.py.", "courses": [c]}
    dest.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in mods:
        n = len(m["lessons"][1]["items"])
        print(f"✓ {m['title']}: resumen + {n} preguntas")
    print(f"→ {dest.relative_to(NOTAS.parent)} ({size // 1024} KiB)")


if __name__ == "__main__":
    main(sys.argv[1:])
