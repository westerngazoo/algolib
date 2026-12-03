#!/usr/bin/env python3
"""Genera «la clase» de una lección para Akademos, a partir del guion del profesor.

Uso:   python3 notas/herramientas/akademos_clase.py L01              # esa lección
       python3 notas/herramientas/akademos_clase.py                  # todas las que tienen guion
       python3 notas/herramientas/akademos_clase.py L01 --estricto   # un aviso ⚠ es un error
Salida: notas/akademos/LNN-clase.json     paquete para `akctl import`
        notas/akademos/LNN-grabacion.md   qué decir y dibujar al grabar (NO se importa)

El curso se reparte en tres: el libro (las notas, `akademos_export.py`), la clase
(este exportador) y los labs (GitHub). La clase de cada lección es un curso de
Akademos, «Algoritmos · LNN — Clase: título»; el título difiere del del libro
porque `akctl import` empata los cursos por título exacto.

  # CLASE N, # RECITACIÓN   → un módulo
  ## §X …                   → una lección del módulo, con, en orden:
      - «Video: §X …», un video SIN url, por grabar (Akademos lo admite; el
        alumno ve «Este vídeo no tiene URL.» hasta que haya uno);
      - una pregunta (quiz) por cada ❓ con respuesta: `number` si la respuesta
        es un solo número, si no `text`, que el alumno califica comparando con
        la respuesta esperada;
      - «Lee en el libro»: un enlace por cada «notas §X» o «LNN §X» que la
        sección cita, a la nota en GitHub.
  Lo que un módulo trae antes de su primer `## ` sigue a la sección anterior
  («§X … (continuación)»). La última lección termina con el lab en GitHub.

Del guion a Akademos solo pasan los títulos, las preguntas ❓ y sus respuestas:
nunca el `# ANEXO` (soluciones), ni 💡, ⚠️, ⏱️, 🗣️ o ✍️. Lo que se dice y se
dibuja va a LNN-grabacion.md, para grabar los videos.
"""
import json
import math
import os
import pathlib
import re
import sys
from collections import namedtuple

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from akademos_export import CURSO, NOTAS, OUT, convert, tidy  # noqa: E402

RAIZ = NOTAS.parent
# The public course repository (README, «git remote add curso …»). The notes are
# not published as HTML anywhere, so the book links go to GitHub's rendering.
REPO = "https://github.com/westerngazoo/algolib"

# What Akademos accepts (akademos @68520b7: question.rs, akademos-cli validate_bundle,
# Course::validate, and the 2 MB cap on a saved course).
MAX_PROMPT = 2_000
MAX_FEEDBACK = 4_000
MAX_COURSE_BYTES = 2 * 1024 * 1024

Module = namedtuple("Module", "title sections")
# `line`: the guion's line number (1-based) of lines[0]
Section = namedtuple("Section", "title line lines")
# `line`/`end`: the guion's lines [line, end) the question and its answer take
Question = namedtuple("Question", "line end prompt answer")


# ── lectura del guion (pura) ────────────────────────────────────────────────


def _in_code(lines):
    """Para cada línea, si es parte de un bloque ``` (cercas incluidas)."""
    out, inside = [], False
    for ln in lines:
        if ln.startswith("```"):
            out.append(True)
            inside = not inside
        else:
            out.append(inside)
    return out


def _clean_title(t):
    """Un título sin sus tiempos «(⏱️ …)»."""
    return re.sub(r"\s*\(⏱️?[^)]*\)", "", t).strip()


def modules(text):
    """Los módulos de la clase en el guion `text`: cada `# CLASE N` y `# RECITACIÓN`.

    Cada módulo trae sus secciones `## ` en orden. Lo que un módulo trae antes de
    su primer `## ` (si no es solo espacio o `---`) es una sección
    «<sección anterior> (continuación)», o lleva el título del módulo si no hay
    sección anterior.

    Se omite lo que va antes del primer módulo (título, convenciones, plan) y lo
    que va desde cualquier otro `# ` (el `# ANEXO` de soluciones) hasta el
    siguiente módulo. Un `# ` dentro de un bloque de código no cuenta.

    Lanza ValueError si el guion no tiene ningún módulo.
    """
    lines = text.split("\n")
    code = _in_code(lines)
    mods, cur = [], None
    for i, ln in enumerate(lines):
        if not code[i]:
            h1 = re.match(r"^# (?!#)(.*)$", ln)
            if h1:
                name = h1.group(1).strip()
                if re.match(r"(CLASE|RECITACI[ÓO]N)\b", name, re.I):
                    cur = Module(re.sub(r"\s*\([^)]*\)", "", name).strip().capitalize(), [])
                    mods.append(cur)
                else:
                    cur = None
                continue
            if cur is not None and ln.startswith("## "):
                cur.sections.append(Section(_clean_title(ln[3:]), i + 2, []))
                continue
        if cur is None:
            continue
        if not cur.sections:
            cur.sections.append(Section(None, i + 1, []))
        cur.sections[-1].lines.append(ln)
    if not mods:
        raise ValueError("el guion no tiene ningún «# CLASE N» ni «# RECITACIÓN»")
    prev = None
    for m in mods:
        if m.sections and m.sections[0].title is None:
            pre = m.sections.pop(0)
            if any(x.strip() not in ("", "---") for x in pre.lines):
                title = f"{prev} (continuación)" if prev else m.title
                m.sections.insert(0, pre._replace(title=title))
        if m.sections:
            prev = re.sub(r" \(continuación\)$", "", m.sections[-1].title)
    return mods


def _unwrap(prompt):
    """Un enunciado sin el énfasis que lo envuelve entero: **…** o *"…"*."""
    m = re.fullmatch(r"\*\*((?:(?!\*\*).)+)\*\*", prompt) or re.fullmatch(r'\*"(.+)"\*', prompt)
    return m.group(1).strip() if m else prompt


def _unlabel(answer):
    """Una respuesta sin su etiqueta «Respuesta esperada (…):» o «Respuestas típicas:»."""
    return re.sub(
        r"^(\*\*)?Respuestas?\s+(esperadas?|típicas?)(\s*\([^)]*\))?\s*:(\*\*)?\s*",
        "", answer, flags=re.I,
    )


def questions(lines, line=1):
    """Las preguntas ❓ de una sección, en orden.

    `lines` son las líneas de la sección y `line` el número (en el guion) de la
    primera. Una pregunta es una línea que empieza con ❓ (más las que la siguen
    hasta una línea en blanco); su respuesta, en este orden:
      - lo que sigue a « → » en la misma línea, si el enunciado cierra con * o ";
      - si no, la cita `> …` que la sigue (solo con líneas en blanco en medio),
        sin su etiqueta «Respuesta esperada:» y con el Markdown de Akademos.
    Una pregunta sin ninguna de las dos se devuelve con `answer=None`: quien
    llama decide (el curso la avisa y la omite). Un ❓ dentro de un bloque de
    código no es una pregunta.
    """
    code = _in_code(lines)
    out, i = [], 0
    while i < len(lines):
        if code[i] or not lines[i].startswith("❓"):
            i += 1
            continue
        start = i
        text = [lines[i][1:].lstrip("\ufe0f").strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not code[i] and not lines[i].startswith(">"):
            text.append(lines[i].strip())
            i += 1
        prompt, answer = " ".join(text), None
        inline = re.fullmatch(r'(.*?[*"])\s+→\s+(.+)', prompt)
        if inline:
            prompt, answer = inline.group(1), inline.group(2).strip()
        else:
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].startswith(">"):
                quote = []
                while j < len(lines) and lines[j].startswith(">"):
                    quote.append(lines[j])
                    j += 1
                answer = _unlabel(tidy(convert(quote))) or None
                i = j
        out.append(Question(line + start, line + i, _unwrap(prompt.strip()), answer))
    return out


def number_of(answer):
    """(valor, tolerancia) si `answer` es un solo número; si no, None.

    Acepta el número entre $, ** o `, con punto final, con «−» y con coma
    decimal («1,5»). La tolerancia es media unidad de la última cifra dada:
    0 para un entero (Akademos: «exactamente»), 0.05 para «2.5».
    """
    s = re.sub(r"[*$`]", "", answer).strip().rstrip(".").strip()
    if not re.fullmatch(r"[-−]?\d+(?:[.,]\d+)?", s):
        return None
    s = s.replace("−", "-").replace(",", ".")
    decimals = len(s.split(".")[1]) if "." in s else 0
    return float(s), (0.5 * 10 ** -decimals if decimals else 0.0)


def question_spec(q):
    """La pregunta de Akademos (`number` o `text`) de una `Question` con respuesta.

    `number` si la respuesta es un solo número (`number_of`); si no, `text`, con
    la respuesta como modelo para que el alumno se califique. Lanza ValueError
    si la pregunta no tiene respuesta: Akademos no acepta una `text` sin modelo.
    """
    if not q.answer:
        raise ValueError(f"la pregunta de la línea {q.line} no tiene respuesta esperada")
    prompt = tidy(convert([q.prompt]))
    n = number_of(q.answer)
    if n is None:
        return {"kind": "text", "prompt": prompt, "model": q.answer}
    spec = {"kind": "number", "prompt": prompt, "number": n[0]}
    if n[1]:
        spec["tolerance"] = n[1]
    return spec


_REF = re.compile(
    r"(?:(?i:\bnotas\b)[^§\n]{0,30}?|\b(L\d\d)\s+)§(\d+(?:\.\d+)*)"
    r"((?:\s*(?:,|y)\s*§\d+(?:\.\d+)*)*)"
)


def references(lines, lesson):
    """Las secciones del libro que citan `lines`, en orden y sin repetir: [("L01", "3.2"), …].

    «notas §X» (también «notas, §X», «notas del alumno §X», «notas (§X») es la
    nota de `lesson`; «L00 §X» es la de L00. «§X y §Y» tras una cita cuenta las
    dos. Un «§X» suelto (por ejemplo «§7.2 de este guion») no es del libro.
    """
    out = []
    for ln in lines:
        for m in _REF.finditer(ln):
            code = m.group(1) or lesson
            for n in [m.group(2)] + re.findall(r"§(\d+(?:\.\d+)*)", m.group(3)):
                if (code, n) not in out:
                    out.append((code, n))
    return out


def anchor(heading):
    """El ancla que GitHub da a un encabezado: minúsculas, sin puntuación ni
    símbolos, espacios a guiones (como github-slugger; con fórmulas puede no
    coincidir del todo)."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def headings(text):
    """Los encabezados numerados de una nota: {"3.2": ("3.2 Definiciones", "32-definiciones")}.

    Solo los que empiezan con un número («1. Motivación», «3.3.4 Ejemplo A»).
    El ancla cuenta los repetidos como GitHub («-1», «-2»). Un `#` dentro de un
    bloque de código no es encabezado.
    """
    lines = text.split("\n")
    code = _in_code(lines)
    out, seen = {}, {}
    for ln, c in zip(lines, code):
        m = None if c else re.match(r"^#{1,6}\s+(.*?)\s*$", ln)
        if not m:
            continue
        title = m.group(1)
        slug = anchor(title)
        k = seen.get(slug, 0)
        seen[slug] = k + 1
        num = re.match(r"(\d+(?:\.\d+)*)\.?(?:\s|$)", title)
        if num and num.group(1) not in out:
            out[num.group(1)] = (title, f"{slug}-{k}" if k else slug)
    return out


def drift(refs, index):
    """Un aviso por cada referencia al libro que no existe como encabezado.

    `index` es {"L01": headings(nota de L01), …}; una lección que no está en
    `index` (no tiene notas) también es deriva.
    """
    out = []
    for code, n in refs:
        if code not in index:
            out.append(f"el guion cita «{code} §{n}», pero no hay notas {code}")
        elif n not in index[code]:
            out.append(f"el guion cita «{code} §{n}», que no es un encabezado de las notas {code}")
    return out


def _book_url(file, slug):
    return f"{REPO}/blob/main/notas/{file}#{slug}"


def book_reading(refs, index, files):
    """El Markdown de «Lee en el libro»: un enlace por referencia, o None si no hay ninguna.

    `files` da el archivo de cada lección ({"L01": "L01-….md"}). Una referencia
    que no existe en `index` se omite aquí: `drift` es quien la avisa.
    """
    links = []
    for code, n in refs:
        h = index.get(code, {}).get(n)
        if h and code in files:
            links.append(f"- [{code} §{h[0]}]({_book_url(files[code], h[1])})")
    if not links:
        return None
    return "Lee esto en el libro, las notas de la lección, antes de seguir:\n\n" + "\n".join(links)


def lab_reading(lesson, paths, guide=None):
    """El Markdown del lab de la lección en GitHub.

    `paths` son (ruta relativa a la raíz, es_carpeta) de lo que el lab tiene en
    el repositorio; `guide`, si lo hay, (archivo de la nota, (título, ancla)) de
    su guía. Lanza ValueError si `paths` está vacío: no hay lab que enlazar.
    """
    if not paths:
        raise ValueError(f"{lesson} no tiene lab en el repositorio")
    lab = "lab" + lesson[1:]
    out = [
        f"Ya puedes empezar el {lab}. En tu fork del repositorio ({REPO}):",
        "",
        "```bash",
        f"make {lab}",
        "```",
        "",
    ]
    if guide:
        out.append(f"- La guía: [{lesson} §{guide[1][0]}]({_book_url(guide[0], guide[1][1])})")
    out.append("- El código y las pruebas, en GitHub:")
    for p, is_dir in paths:
        out.append(f"  - [{p}]({REPO}/{'tree' if is_dir else 'blob'}/main/{p})")
    return "\n".join(out)


def class_title(lesson, title):
    """El título del curso de la clase: «Algoritmos · L01 — Clase: <título de la lección>».

    Distinto del del libro («Algoritmos · L01 — <título>») para que importar uno
    no reemplace al otro. Lanza ValueError si `lesson` no es «LNN» o el título
    está vacío.
    """
    if not re.fullmatch(r"L\d\d", lesson) or not title.strip():
        raise ValueError(f"lección o título inválidos: {lesson!r}, {title!r}")
    return f"Algoritmos · {lesson} — Clase: {title.strip()}"


def class_course(lesson, title, mods, index, files, lab=None):
    """El curso de la clase y lo que hay que avisar: (curso, avisos, notas).

    `mods` viene de `modules`; `index` y `files`, como en `book_reading`; `lab`,
    el Markdown del lab (o None), va al final de la última lección.
    `avisos` (⚠): cada ❓ sin respuesta, que se omite. `notas` (·): cada sección
    que no cita el libro y queda sin «Lee en el libro».
    """
    warnings, notes, out = [], [], []
    for m in mods:
        lessons = []
        for s in m.sections:
            items = [{"kind": "video", "title": f"Video: {s.title}", "url": "", "duration_s": 0}]
            for q in questions(s.lines, s.line):
                if not q.answer:
                    warnings.append(f"{lesson} {s.title}, línea {q.line}: ❓ sin respuesta esperada,"
                                    f" no se exporta: «{q.prompt[:70]}»")
                    continue
                k = sum(1 for it in items if it["kind"] == "quiz") + 1
                items.append({"kind": "quiz", "title": f"Pregunta {k}", "questions": [question_spec(q)]})
            reading = book_reading(references(s.lines, lesson), index, files)
            if reading:
                items.append({"kind": "reading", "title": "Lee en el libro", "markdown": reading})
            else:
                notes.append(f"{lesson} {s.title}: no cita el libro, queda sin «Lee en el libro»")
            lessons.append({"title": s.title, "items": items})
        out.append({"title": m.title, "lessons": lessons})
    if lab:
        last = [l for m in out for l in m["lessons"]]
        if last:
            last[-1]["items"].append({"kind": "reading", "title": "El lab, en GitHub", "markdown": lab})
    course = {
        "title": class_title(lesson, title),
        "summary": f"{CURSO}. La clase de la lección {lesson[1:].lstrip('0') or '0'}: "
                   "videos, preguntas para comprobar y lecturas del libro.",
        "modules": out,
    }
    return course, warnings, notes


def recording_script(lesson, title, mods):
    """El guion de grabación (Markdown): por cada video de la clase, la sección del
    guion en orden —🗣️, ✍️, 💡, ⚠️ y las indicaciones sin marca— con cada ❓
    cambiado por una marca de dónde va su pregunta en Akademos (para la pausa).

    Nunca lleva el ANEXO (no está en `mods`). Los encabezados de la sección
    bajan un nivel, bajo el de su video; los diagramas apuntan a
    `../diagramas/`, porque el archivo vive en notas/akademos/.
    """
    out = [
        f"# {lesson} — Grabación de la clase: {title}",
        "",
        "> Para el profesor; **no** se importa a Akademos. Un bloque por cada video",
        f"> de `{lesson}-clase.json`, con lo que dices (🗣️), escribes (✍️) y tus notas",
        "> (💡, ⚠️), en el orden del guion. Cada ❓ es una pregunta que Akademos hace",
        "> después del video: la marca dice cuál, por si quieres pausar el video ahí.",
        "> Se regenera con `make akademos-clase`: edita el guion, no este archivo.",
    ]
    for m in mods:
        out += ["", f"## {m.title}"]
        for s in m.sections:
            qs = questions(s.lines, s.line)
            code = _in_code(s.lines)
            body, k, i = [], 0, 0
            while i < len(s.lines):
                q = next((q for q in qs if q.line == s.line + i), None)
                if q:
                    if q.answer:
                        k += 1
                        body.append(f"❓ → **Pregunta {k}** en Akademos: {q.prompt}")
                    else:
                        body.append(f"❓ (sin respuesta esperada: no está en Akademos) {q.prompt}")
                    i = q.end - s.line
                    continue
                ln = s.lines[i]
                if not code[i] and re.match(r"#{1,5} ", ln):
                    ln = "#" + ln  # the section's own headings go under its video's
                if ln.strip() != "---":
                    body.append(ln.replace("](diagramas/", "](../diagramas/"))
                i += 1
            out += ["", f"### 🎬 Video: {s.title}", "", tidy(body)]
    return "\n".join(out) + "\n"


def _question_problem(q):
    """Lo que Akademos objetaría de una pregunta (QuestionOf::problem), o None."""
    prompt = q.get("prompt", "")
    if not prompt.strip():
        return "a question needs a prompt"
    if len(prompt) > MAX_PROMPT:
        return "the prompt is too long"
    if any(len(q.get(f, "")) > MAX_FEEDBACK for f in ("explain", "model", "passage")):
        return "an explanation, model answer or passage is too long"
    kind = q.get("kind", "choice")
    if kind == "number":
        v, tol = q.get("number"), q.get("tolerance", 0.0)
        if not isinstance(v, (int, float)) or not math.isfinite(v):
            return "a number question needs its number"
        if not isinstance(tol, (int, float)) or not math.isfinite(tol) or tol < 0:
            return "the tolerance is a number, 0 or more"
        return None
    if kind == "text":
        return None if q.get("model", "").strip() else "a question in one's own words needs a model answer"
    return f"kind {kind!r}: this exporter writes only number and text questions"


def problems(bundle):
    """Lo que `akctl import` o el servidor rechazarían del paquete: [] si nada.

    Espejo, para lo que este exportador escribe (reading, video, quiz con
    preguntas number/text), de `validate_bundle`, `QuestionOf::problem` y
    `Course::validate` de Akademos (@68520b7), más el tope de 2 MB por curso.
    """
    errs, titles = [], set()
    for c in bundle.get("courses", []):
        t = c.get("title", "")
        if not t.strip():
            errs.append("a course has an empty title")
        elif t in titles:
            errs.append(f"duplicate course title: {t!r}")
        titles.add(t)
        if len(json.dumps(c, ensure_ascii=False).encode()) > MAX_COURSE_BYTES:
            errs.append(f"course {t!r} is over 2 MB")
        mods = c.get("modules", [])
        if any(not m.get("title", "").strip() for m in mods):
            errs.append(f"course {t!r}: a module has an empty title")
        for l in c.get("lessons", []) + [l for m in mods for l in m.get("lessons", [])]:
            if not l.get("title", "").strip():
                errs.append(f"course {t!r}: a lesson has an empty title")
            for it in l.get("items", []):
                kind, title = it.get("kind"), it.get("title", "")
                where = f"{l.get('title')!r} / {title!r}"
                if not title.strip():
                    errs.append(f"{where}: an item has an empty title")
                if kind == "reading" and not isinstance(it.get("markdown"), str):
                    errs.append(f"{where}: a reading needs its markdown")
                elif kind == "video" and not isinstance(it.get("url"), str):
                    errs.append(f"{where}: a video needs a url field (it may be empty)")
                elif kind == "quiz":
                    for k, q in enumerate(it.get("questions", []), 1):
                        why = _question_problem(q)
                        if why:
                            errs.append(f"quiz {where}, question {k}: {why}")
                elif kind not in ("reading", "video", "quiz"):
                    errs.append(f"{where}: unknown item kind {kind!r}")
    return errs


# ── E/S: el guion, las notas, el lab y los archivos ─────────────────────────


def _notes_file(code):
    """Las notas del alumno de la lección `code`, o None."""
    found = [p for p in NOTAS.glob(f"{code}-*.md") if "guion" not in p.name]
    return found[0] if found else None


def _lab_paths(lesson):
    """Lo que el lab de la lección tiene en c/, cpp/ y rust/: [(ruta, es_carpeta)]."""
    lab, out = "lab" + lesson[1:], []
    for top in ("c", "cpp", "rust"):
        for d, dirs, files in os.walk(RAIZ / top):
            dirs[:] = sorted(x for x in dirs if x not in ("build", "build-fugas", "target"))
            rel = pathlib.Path(d).relative_to(RAIZ)
            if lab in dirs:
                out.append((str(rel / lab), True))
                dirs.remove(lab)
            out += [(str(rel / f), False) for f in sorted(files) if f == f"{lab}.rs"]
    return out


def export(lesson):
    """Escribe la clase y la grabación de `lesson`; devuelve el número de avisos ⚠."""
    guion = NOTAS / f"{lesson}-guion-profesor.md"
    book = _notes_file(lesson)
    if book is None:
        sys.exit(f"✗ {lesson}: no hay notas del alumno")
    title = book.read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").split(" — ", 1)[-1].strip()
    text = guion.read_text(encoding="utf-8")
    try:
        mods = modules(text)
    except ValueError as e:
        sys.exit(f"✗ {guion.name}: {e}")
    refs = references(text.split("\n"), lesson)
    files, index = {}, {}
    for code in {lesson} | {c for c, _ in refs}:
        p = _notes_file(code)
        if p:
            files[code], index[code] = p.name, headings(p.read_text(encoding="utf-8"))
    warnings = drift(refs, index)
    paths = _lab_paths(lesson)
    lab = None
    if paths:
        guide = next((h for h in index[lesson].values() if re.search(r"Gu[ií]a del lab", h[0], re.I)), None)
        lab = lab_reading(lesson, paths, guide and (files[lesson], guide))
    course, more, notes = class_course(lesson, title, mods, index, files, lab)
    warnings += more
    if not paths:
        notes.append(f"{lesson} no tiene lab en c/, cpp/ ni rust/: la clase termina sin él")
    bundle = {
        "source": f"algolib — {CURSO}: la clase de {lesson}, generada de su guion"
                  " por notas/herramientas/akademos_clase.py.",
        "courses": [course],
    }
    errs = problems(bundle)
    if errs:
        sys.exit(f"✗ {lesson}: Akademos rechazaría el paquete:\n  " + "\n  ".join(errs))
    OUT.mkdir(exist_ok=True)
    dest, rec = OUT / f"{lesson}-clase.json", OUT / f"{lesson}-grabacion.md"
    dest.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    rec.write_text(recording_script(lesson, title, mods), encoding="utf-8")

    items = [it for m in course["modules"] for l in m["lessons"] for it in l["items"]]
    kinds = [q["kind"] for it in items if it["kind"] == "quiz" for q in it["questions"]]
    print(f"✓ {course['title']}")
    for m in course["modules"]:
        print(f"  {m['title']}")
        for l in m["lessons"]:
            n = {k: sum(1 for it in l["items"] if it["kind"] == k) for k in ("video", "quiz", "reading")}
            print(f"    {l['title']}: {n['video']} video, {n['quiz']} preguntas, {n['reading']} lecturas")
    print(f"  {kinds.count('number')} preguntas number, {kinds.count('text')} text;"
          f" {len(json.dumps(course, ensure_ascii=False).encode()) // 1024} KiB")
    for n in notes:
        print(f"· {n}")
    for w in warnings:
        print(f"⚠ {w}")
    print(f"→ {dest.relative_to(RAIZ)}\n→ {rec.relative_to(RAIZ)}")
    return len(warnings)


def main(argv):
    strict = "--estricto" in argv
    wanted = [a for a in argv if a != "--estricto"]
    bad = [a for a in wanted if not re.fullmatch(r"L\d\d", a)]
    if bad:
        sys.exit(f"✗ no es una lección: {', '.join(bad)} (uso: akademos_clase.py [LNN …] [--estricto])")
    have = sorted(p.name[:3] for p in NOTAS.glob("L[0-9][0-9]-guion-profesor.md"))
    missing = sorted(set(wanted) - set(have))
    if missing:
        sys.exit(f"✗ no hay guion del profesor para {', '.join(missing)}")
    total = sum(export(code) for code in (wanted or have))
    if strict and total:
        sys.exit(f"✗ --estricto: {total} avisos")


if __name__ == "__main__":
    main(sys.argv[1:])
