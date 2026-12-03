"""Pruebas de la lógica pura de akademos_clase.py (la clase de Akademos desde el guion).

Uso:  python3 -m unittest notas/herramientas/test_akademos_clase.py
"""
import json
import math
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from akademos_clase import (  # noqa: E402
    NOTAS, Question, anchor, book_reading, class_course, class_title, drift, headings,
    lab_reading, modules, number_of, problems, question_spec, questions, recording_script,
    references,
)
from akademos_export import course as book_course  # noqa: E402

# Every *-SECRETO string is instructor-only: it must never reach the JSON.
GUION = """# Lección 9 — Guion del profesor

### Convenciones del guion

| Marca | Significado |
|---|---|
| ❓ | Pregunta a la clase |

---

# CLASE 1

## §1. Motivación (⏱️ 0–10 min)

🗣️ *"DICHO-SECRETO en voz alta."*

❓ **¿Cuánto vale $|-4-3|$?**

> Respuesta esperada: $7$.

### 1.1 Un apartado (⏱️ 2–5)

✍️
```
PIZARRON-SECRETO
# no es un encabezado
❓ tampoco es pregunta
```

💡 NOTA-SECRETA para el profesor (notas §2.1).

⚠️ ERROR-SECRETO típico.

![un diagrama](diagramas/x.svg)

## §2. Cotas

❓ *"Término 3n²."* → Ya es múltiplo: $3n^2\\le3n^2$.

❓ **¿Una pregunta sin respuesta?**

🗣️ *"Sigo."*

Lee L00 §3.2 y §7.3, y las notas, §9.9.

---

# CLASE 2

🗣️ *"Repaso de la clase pasada."*

❓ **¿Por qué?**

> Partimos de la hipótesis.
>
> Segunda línea.

# RECITACIÓN (50 min)

## §3. Del papel al código

❓ **¿Mitad?**

> Respuesta esperada: 0,5

# ANEXO: Soluciones del Problem Set (solo instructor)

### Ejercicio 1

**Solución.** SOLUCION-SECRETA del anexo.

❓ **¿Pregunta del anexo?**

> RESPUESTA-ANEXO-SECRETA
"""

NOTE = """# Lección 9 — Prueba: una nota chica

## Objetivos de aprendizaje

## 1. Motivación

### 2.1 Algo

```text
# 9.9 no es encabezado
```

## 2.1 Algo
"""

L00 = "# Lección 0 — Prerrequisitos\n\n## 3. Inducción\n\n### 3.2 Ejemplo resuelto: la suma $1+2+\\dots+n$\n"
INDEX = {"L09": headings(NOTE), "L00": headings(L00)}
FILES = {"L09": "L09-prueba.md", "L00": "L00-prerrequisitos.md"}
SECRETS = ("SECRETO", "SOLUCION-SECRETA", "RESPUESTA-ANEXO", "Convenciones",
           "⏱️", "🗣️", "✍️", "💡", "⚠️", "Sigo.", "Repaso de la clase")


def section(title):
    return next(s for m in modules(GUION) for s in m.sections if s.title == title)


class Modules(unittest.TestCase):
    def test_classes_and_the_recitation_are_modules_and_each_section_a_lesson(self):
        mods = modules(GUION)
        self.assertEqual([m.title for m in mods], ["Clase 1", "Clase 2", "Recitación"])
        self.assertEqual(
            [[s.title for s in m.sections] for m in mods],
            [["§1. Motivación", "§2. Cotas"], ["§2. Cotas (continuación)"], ["§3. Del papel al código"]],
        )

    def test_a_section_knows_the_guion_line_it_starts_on(self):
        lines = GUION.split("\n")
        for m in modules(GUION):
            for s in m.sections:
                self.assertEqual(lines[s.line - 1], s.lines[0])

    def test_the_preamble_and_the_anexo_are_not_part_of_any_module(self):
        body = "\n".join(ln for m in modules(GUION) for s in m.sections for ln in s.lines)
        for gone in ("Convenciones", "SOLUCION-SECRETA", "RESPUESTA-ANEXO-SECRETA"):
            self.assertNotIn(gone, body)
        # a `# ` inside a code block does not end the section
        self.assertIn("PIZARRON-SECRETO", "\n".join(section("§1. Motivación").lines))

    def test_a_guion_without_classes_is_rejected(self):
        with self.assertRaises(ValueError):
            modules("# Lección 9\n\n## §1. Algo\n\n# ANEXO\n")


class Questions(unittest.TestCase):
    def test_an_answer_loses_its_label_and_a_question_in_code_is_none(self):
        qs = questions(section("§1. Motivación").lines)
        self.assertEqual([(q.prompt, q.answer) for q in qs], [("¿Cuánto vale $|-4-3|$?", "$7$.")])

    def test_an_answer_after_the_arrow_and_a_question_without_answer(self):
        qs = questions(section("§2. Cotas").lines)
        self.assertEqual(qs[0].prompt, "Término 3n².")
        self.assertEqual(qs[0].answer, "Ya es múltiplo: $3n^2\\le3n^2$.")
        self.assertEqual(qs[1].prompt, "¿Una pregunta sin respuesta?")
        self.assertIsNone(qs[1].answer)

    def test_an_unlabelled_quote_of_several_lines_is_the_answer(self):
        (q,) = questions(section("§2. Cotas (continuación)").lines)
        self.assertEqual(q.answer, "Partimos de la hipótesis.\n\nSegunda línea.")

    def test_a_question_spans_the_guion_lines_of_its_prompt_and_answer(self):
        s = section("§1. Motivación")
        (q,) = questions(s.lines, s.line)
        lines = GUION.split("\n")
        self.assertTrue(lines[q.line - 1].startswith("❓"))
        self.assertEqual(lines[q.end - 2], "> Respuesta esperada: $7$.")


class Numbers(unittest.TestCase):
    def test_a_single_number_is_a_number_with_half_a_unit_of_tolerance(self):
        self.assertEqual(number_of("$7$."), (7.0, 0.0))
        self.assertEqual(number_of("−4"), (-4.0, 0.0))
        v, tol = number_of("0,5")
        self.assertEqual(v, 0.5)
        self.assertAlmostEqual(tol, 0.05)
        v, tol = number_of("**2.50**")
        self.assertEqual(v, 2.5)
        self.assertAlmostEqual(tol, 0.005)

    def test_anything_else_is_not_a_number(self):
        for text in ("dos", "3 y 4", "$n_0 = 20$", "", "Sí: $c=2$", "1/2"):
            self.assertIsNone(number_of(text), text)

    def test_a_number_answer_makes_a_number_question_and_words_a_text_one(self):
        self.assertEqual(
            question_spec(Question(1, 2, "¿Cuánto vale $|-4-3|$?", "$7$.")),
            {"kind": "number", "prompt": "¿Cuánto vale $|-4-3|$?", "number": 7.0},
        )
        q = question_spec(Question(1, 2, "¿Mitad?", "0,5"))
        self.assertEqual((q["kind"], q["number"]), ("number", 0.5))
        self.assertAlmostEqual(q["tolerance"], 0.05)
        self.assertEqual(
            question_spec(Question(1, 2, "¿Por qué?", "Porque sí.")),
            {"kind": "text", "prompt": "¿Por qué?", "model": "Porque sí."},
        )

    def test_a_question_without_answer_has_no_akademos_question(self):
        with self.assertRaises(ValueError):
            question_spec(Question(7, 8, "¿Y?", None))


class References(unittest.TestCase):
    def test_every_way_the_guion_cites_the_book(self):
        lines = [
            "(los pasos 2 a 6 de las notas, §3.3.4)",
            "es el estándar de L00 §3.1 (modelo completo en L00 §3.2)",
            "Está en las notas del alumno §6.5 y §6.6; en las notas §6.5 otra vez.",
            "Las notas (§3.3.10, Proposición 3.4) y las notas es el Ejemplo E, §3.3.8",
            "notas, §6.4(a), pasos 1 a 11",
        ]
        self.assertEqual(
            references(lines, "L01"),
            [("L01", "3.3.4"), ("L00", "3.1"), ("L00", "3.2"), ("L01", "6.5"), ("L01", "6.6"),
             ("L01", "3.3.10"), ("L01", "3.3.8"), ("L01", "6.4")],
        )

    def test_a_bare_section_sign_or_another_word_is_not_the_book(self):
        lines = ["§7.2 de este guion", "Ejercicio 0.2 de la lección 0", "L1 §3", "anotas §2"]
        self.assertEqual(references(lines, "L01"), [])


class Headings(unittest.TestCase):
    def test_numbered_headings_with_githubs_anchors(self):
        self.assertEqual(INDEX["L09"], {"1": ("1. Motivación", "1-motivación"), "2.1": ("2.1 Algo", "21-algo")})
        # checked against the anchors GitHub renders for notas/L01-modelo-asintotica-pilas.md
        self.assertEqual(anchor("3.3.4 Ejemplo A (calentamiento): $5n+3\\in O(n)$"),
                         "334-ejemplo-a-calentamiento-5n3in-on")
        self.assertEqual(anchor("7.2 C++: memoria cruda vs. objetos"), "72-c-memoria-cruda-vs-objetos")

    def test_a_repeated_heading_gets_githubs_suffix(self):
        # «1-a» is not numbered, but takes the anchor first
        self.assertEqual(headings("## 1-a\n## 1 a")["1"], ("1 a", "1-a-1"))
        # the same number twice: the first one is the section
        self.assertEqual(headings("## 2. A\n### 2. B")["2"], ("2. A", "2-a"))

    def test_code_unnumbered_headings_and_plain_text_give_nothing(self):
        self.assertNotIn("9.9", INDEX["L09"])
        self.assertEqual(headings("## Objetivos\n\ntexto 3.2 suelto\n"), {})


class Drift(unittest.TestCase):
    def test_references_that_exist_are_fine(self):
        self.assertEqual(drift([("L09", "1"), ("L09", "2.1"), ("L00", "3.2")], INDEX), [])

    def test_a_missing_heading_or_missing_notes_is_drift(self):
        out = drift([("L09", "9.9"), ("L42", "1"), ("L00", "3.2")], INDEX)
        self.assertEqual(len(out), 2)
        self.assertIn("«L09 §9.9»", out[0])
        self.assertIn("no hay notas L42", out[1])


class BookReading(unittest.TestCase):
    def test_one_link_per_reference_to_the_note_on_github(self):
        md = book_reading([("L09", "1"), ("L00", "3.2")], INDEX, FILES)
        self.assertIn("- [L09 §1. Motivación](https://github.com/westerngazoo/algolib/blob/main/"
                      "notas/L09-prueba.md#1-motivación)", md)
        self.assertIn("notas/L00-prerrequisitos.md#32-ejemplo-resuelto-la-suma-12dotsn)", md)

    def test_no_reading_when_no_reference_exists(self):
        self.assertIsNone(book_reading([], INDEX, FILES))
        self.assertIsNone(book_reading([("L09", "9.9"), ("L42", "1")], INDEX, FILES))


class LabReading(unittest.TestCase):
    def test_the_lab_links_its_folders_files_and_guide(self):
        md = lab_reading("L09", [("cpp/tests/lab09", True), ("rust/tests/lab09.rs", False)],
                         ("L09-prueba.md", ("1. Motivación", "1-motivación")))
        self.assertIn("make lab09", md)
        self.assertIn("(https://github.com/westerngazoo/algolib/tree/main/cpp/tests/lab09)", md)
        self.assertIn("(https://github.com/westerngazoo/algolib/blob/main/rust/tests/lab09.rs)", md)
        self.assertIn("notas/L09-prueba.md#1-motivación", md)

    def test_a_lesson_without_lab_has_nothing_to_link(self):
        with self.assertRaises(ValueError):
            lab_reading("L00", [])


class ClassTitle(unittest.TestCase):
    def test_the_class_is_named_apart_from_the_book(self):
        title = class_title("L09", "Prueba: una nota chica")
        self.assertEqual(title, "Algoritmos · L09 — Clase: Prueba: una nota chica")
        self.assertNotEqual(title, book_course("L09-prueba.md", NOTE)["title"])

    def test_a_bad_lesson_or_an_empty_title_is_rejected(self):
        for lesson, title in (("L9", "x"), ("09", "x"), ("L09", "  ")):
            with self.assertRaises(ValueError):
                class_title(lesson, title)


def build():
    return class_course("L09", "Prueba", modules(GUION), INDEX, FILES, "LAB-AL-FINAL")


class ClassCourse(unittest.TestCase):
    def test_each_lesson_is_video_then_its_questions_then_the_book(self):
        course, _, notes = build()
        kinds = [[[it["kind"] for it in l["items"]] for l in m["lessons"]] for m in course["modules"]]
        self.assertEqual(kinds, [
            [["video", "quiz", "reading"], ["video", "quiz", "reading"]],
            [["video", "quiz"]],
            [["video", "quiz", "reading"]],
        ])
        first = course["modules"][0]["lessons"][0]["items"]
        self.assertEqual(first[0], {"kind": "video", "title": "Video: §1. Motivación", "url": "", "duration_s": 0})
        self.assertIn("notas/L09-prueba.md#21-algo", first[2]["markdown"])  # cited only in a 💡
        self.assertEqual(len(notes), 2)  # the continuation and §3 cite no book
        self.assertEqual(problems({"courses": [course]}), [])

    def test_numbers_and_words_become_number_and_text_questions(self):
        course, _, _ = build()
        qs = [it["questions"][0] for m in course["modules"] for l in m["lessons"]
              for it in l["items"] if it["kind"] == "quiz"]
        self.assertEqual([q["kind"] for q in qs], ["number", "text", "text", "number"])
        self.assertEqual((qs[0]["number"], qs[3]["number"]), (7.0, 0.5))

    def test_the_lab_closes_the_last_lesson(self):
        course, _, _ = build()
        last = course["modules"][-1]["lessons"][-1]["items"][-1]
        self.assertEqual((last["kind"], last["markdown"]), ("reading", "LAB-AL-FINAL"))

    def test_a_question_without_answer_is_warned_and_left_out(self):
        _, warnings, _ = build()
        self.assertEqual(len(warnings), 1)
        self.assertIn("¿Una pregunta sin respuesta?", warnings[0])
        self.assertIn(f"línea {GUION.split(chr(10)).index('❓ **¿Una pregunta sin respuesta?**') + 1}",
                      warnings[0])

    def test_nothing_for_the_instructor_alone_reaches_akademos(self):
        dump = json.dumps(build()[0], ensure_ascii=False)
        for secret in SECRETS:
            self.assertNotIn(secret, dump)


class RecordingScript(unittest.TestCase):
    def test_what_to_say_and_draw_per_video_in_order(self):
        md = recording_script("L09", "Prueba", modules(GUION))
        for kept in ("DICHO-SECRETO", "PIZARRON-SECRETO", "NOTA-SECRETA", "ERROR-SECRETO",
                     "### 🎬 Video: §1. Motivación", "#### 1.1 Un apartado",
                     "❓ → **Pregunta 1** en Akademos: ¿Cuánto vale $|-4-3|$?",
                     "❓ (sin respuesta esperada: no está en Akademos) ¿Una pregunta sin respuesta?",
                     "](../diagramas/x.svg)"):
            self.assertIn(kept, md)
        self.assertLess(md.index("DICHO-SECRETO"), md.index("PIZARRON-SECRETO"))
        self.assertIn("\n# no es un encabezado\n", md)  # code is left as it is
        self.assertNotIn("Respuesta esperada: $7$", md)

    def test_never_the_anexo_and_no_video_without_sections(self):
        md = recording_script("L09", "Prueba", modules(GUION))
        self.assertNotIn("SOLUCION-SECRETA", md)
        self.assertNotIn("RESPUESTA-ANEXO", md)
        self.assertNotIn("🎬", recording_script("L09", "Prueba", []))


class Problems(unittest.TestCase):
    def bundle(self, *items, title="C"):
        return {"courses": [{"title": title, "modules": [{"title": "M", "lessons": [
            {"title": "L", "items": list(items)}]}]}]}

    def test_what_this_exporter_writes_passes(self):
        ok = self.bundle(
            {"kind": "video", "title": "V", "url": ""},
            {"kind": "quiz", "title": "Q", "questions": [
                {"kind": "number", "prompt": "¿?", "number": 7.0},
                {"kind": "text", "prompt": "¿?", "model": "Así."}]},
            {"kind": "reading", "title": "R", "markdown": "x"},
        )
        self.assertEqual(problems(ok), [])

    def test_what_akademos_would_refuse_is_named(self):
        bad = self.bundle(
            {"kind": "video", "title": "V"},
            {"kind": "reading", "title": " ", "markdown": "x"},
            {"kind": "quiz", "title": "Q", "questions": [
                {"kind": "text", "prompt": "¿?", "model": "  "},
                {"kind": "number", "prompt": "¿?", "number": math.nan},
                {"kind": "number", "prompt": "¿?", "number": 1, "tolerance": -1},
                {"kind": "text", "prompt": "x" * 2001, "model": "y"}]},
            {"kind": "board", "title": "B"},
        )
        errs = problems(bad)
        for why in ("a video needs a url", "an item has an empty title", "needs a model answer",
                    "needs its number", "the tolerance", "the prompt is too long", "unknown item kind"):
            self.assertTrue(any(why in e for e in errs), why)
        two = {"courses": self.bundle()["courses"] * 2}
        self.assertIn("duplicate course title: 'C'", problems(two))


GUION_L01 = NOTAS / "L01-guion-profesor.md"


@unittest.skipUnless(GUION_L01.exists(), "the guiones live only on the instructor branch")
class RealL01(unittest.TestCase):
    def test_no_line_of_the_l01_anexo_reaches_the_class(self):
        text = GUION_L01.read_text(encoding="utf-8")
        course, _, _ = class_course("L01", "t", modules(text), {}, {})
        dump = json.dumps(course, ensure_ascii=False)
        anexo = text[text.index("\n# ANEXO"):].split("\n")
        checked = [ln.strip() for ln in anexo if len(ln.strip()) > 40]
        self.assertGreater(len(checked), 20)
        for ln in checked:
            self.assertNotIn(json.dumps(ln, ensure_ascii=False)[1:-1], dump)
        self.assertEqual(problems({"courses": [course]}), [])


if __name__ == "__main__":
    unittest.main()
