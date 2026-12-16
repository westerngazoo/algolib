"""Pruebas de la conversión pura de akademos_export.py.

Uso:  python3 -m unittest notas/herramientas/test_akademos_export.py
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from akademos_export import convert, course, sections, unnumbered  # noqa: E402

NOTE = """# Lección 9 — Prueba: una nota chica

> **Qué es.** Una nota de prueba.
>
> Segunda línea.

---

## 1. Tablas y código

| Lenguaje | Comando |
|---|---|
| C | `cc a.c \\| ./a.out` |
| Rust | `cargo run` |

```{.c .no-ejecutar}
int main(void) { return 0; }
```

```{.text .salida}
hola
```

![un diagrama](diagramas/x.svg)

## 2. Ejercicio

<details><summary>Solución</summary>

Es $n+1$.
</details>
"""


class Convert(unittest.TestCase):
    def test_a_note_becomes_a_course_one_lesson_per_section(self):
        c = course("L09-prueba.md", NOTE)
        self.assertEqual(c["title"], "Algoritmos · L09 — Prueba: una nota chica")
        lessons = c["modules"][0]["lessons"]
        self.assertEqual([l["title"] for l in lessons], ["Tablas y código", "Ejercicio"])
        first = lessons[0]["items"][0]["markdown"]
        # the preface opens the first section, without its quote marks or rule
        self.assertTrue(first.startswith("**Qué es.** Una nota de prueba.\n\nSegunda línea."))
        self.assertNotIn("---", first)

    def test_what_akademos_does_not_draw_is_rewritten(self):
        md = "\n".join(convert(NOTE.split("\n")))
        self.assertIn("- **C** · Comando: `cc a.c | ./a.out`", md)
        self.assertIn("- **Rust** · Comando: `cargo run`", md)
        self.assertIn("_[un diagrama]_", md)
        for gone in ("|---|", "\n>", "\n---\n"):
            self.assertNotIn(gone, md)

    def test_what_akademos_draws_passes_as_written(self):
        md = "\n".join(convert(NOTE.split("\n")))
        self.assertIn("```{.c .no-ejecutar}\nint main(void) { return 0; }\n```", md)
        self.assertIn("```{.text .salida}\nhola\n```", md)
        self.assertIn("<details><summary>Solución</summary>", md)
        self.assertIn("</details>", md)
        tabs = ["::: {.tabs}", "```rust", "fn main() {}", "```", ":::"]
        self.assertEqual(convert(tabs), tabs)

    def test_a_block_that_does_not_compile_says_so_outside_tabs_only(self):
        alone = convert(["```{.rust .no-compila}", "let x;", "```"])
        self.assertEqual(alone[0], "_(no compila, a propósito)_")
        inside = convert(["::: {.tabs}", "```{.rust .no-compila}", "let x;", "```", ":::"])
        self.assertNotIn("_(no compila, a propósito)_", inside)

    def test_a_table_inside_a_code_block_is_not_rewritten(self):
        code = ["```text", "| a | b |", "|---|---|", "| 1 | 2 |", "```"]
        self.assertEqual(convert(code), code)

    def test_a_diagram_is_what_the_image_function_gives(self):
        md = convert(["![a](diagramas/x.svg)"], lambda alt, path: f"<{alt}:{path}>")
        self.assertEqual(md, ["<a:diagramas/x.svg>"])

    def test_a_note_without_sections_is_one_lesson_and_odd_lines_pass_untouched(self):
        title, secs = sections(convert(["# Solo", "texto", "| no es tabla"]))
        self.assertEqual(title, "Solo")
        self.assertEqual(secs, [(None, ["texto", "| no es tabla"])])


if __name__ == "__main__":
    unittest.main()


class Emphasis(unittest.TestCase):
    def test_a_table_cell_already_in_bold_is_not_wrapped_again(self):
        rows = ["| Zona | Qué |", "|---|---|", "| **Stack** (pila) | locales |", "| Heap | libre |"]
        out = convert(rows)
        self.assertEqual(out[0], "- **Stack** (pila) · Qué: locales")
        self.assertEqual(out[1], "- **Heap** · Qué: libre")
        self.assertNotIn("***", "\n".join(out))

    def test_lesson_titles_drop_the_section_number_but_the_reading_keeps_it(self):
        self.assertEqual(unnumbered("3. Notación asintótica"), "Notación asintótica")
        self.assertEqual(unnumbered("7.1 Algo"), "Algo")
        self.assertEqual(unnumbered("Objetivos de aprendizaje"), "Objetivos de aprendizaje")
        c = course("L09-prueba.md", NOTE)
        lesson = c["modules"][0]["lessons"][0]
        self.assertEqual(lesson["title"], "Tablas y código")
        self.assertEqual(lesson["items"][0]["title"], "1. Tablas y código")
