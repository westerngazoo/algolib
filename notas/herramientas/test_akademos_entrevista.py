"""Pruebas del formato de notas/entrevista/ (akademos_entrevista.py).

Uso:  python3 -m unittest notas/herramientas/test_akademos_entrevista.py
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from akademos_entrevista import course, module, question  # noqa: E402

FILE = """# L05 — Entrevista: Ordenamiento

## Resumen

- **Inserción**: $O(n^2)$.

```text
## no soy un encabezado
```

## Preguntas

### ¿Cota inferior de ordenar por comparaciones?
- [ ] $O(n)$
- [x] $\\Omega(n \\lg n)$
Por qué: el árbol de decisión tiene $n!$ hojas.

### ¿Cuántas comparaciones hace mergesort con $n=4$ en el peor caso?
Número: 5
Tolerancia: 0
Por qué: $4\\lg 4 - 4 + 1 = 5$.

### ¿Por qué quicksort aleatorio evita el peor caso?
Respuesta modelo: el pivote malo deja de depender de la entrada.
"""


class Module(unittest.TestCase):
    def test_a_file_becomes_a_module_with_summary_and_graded_questions(self):
        m = module(FILE)
        self.assertEqual(m["title"], "L05 — Ordenamiento")
        summary, asked = m["lessons"]
        self.assertEqual(summary["items"][0]["kind"], "reading")
        self.assertIn("## no soy un encabezado", summary["items"][0]["markdown"])
        qs = [it["questions"][0] for it in asked["items"]]
        self.assertEqual([q["kind"] for q in qs], ["choice", "number", "text"])
        self.assertEqual(qs[0]["answer"], 1)
        self.assertEqual(qs[0]["options"], ["$O(n)$", "$\\Omega(n \\lg n)$"])
        self.assertIn("$n!$", qs[0]["explain"])
        self.assertEqual((qs[1]["number"], qs[1]["tolerance"]), (5.0, 0.0))
        self.assertIn("pivote", qs[2]["model"])

    def test_the_course_title_is_fixed_and_modules_keep_their_order(self):
        c = course([module(FILE)])
        self.assertEqual(c["title"], "Algoritmos · Entrevista")
        self.assertEqual(len(c["modules"]), 1)

    def test_a_missing_section_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Preguntas"):
            module("# L05 — Entrevista: X\n\n## Resumen\n\nhola\n")
        with self.assertRaisesRegex(ValueError, "título"):
            module("# Ordenamiento\n\n## Resumen\n\n## Preguntas\n")


class Question(unittest.TestCase):
    def test_two_marked_options_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "más de una"):
            question("¿Cuál?", ["- [x] a", "- [x] b"])

    def test_no_marked_option_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "marcada"):
            question("¿Cuál?", ["- [ ] a", "- [ ] b"])

    def test_mixing_kinds_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "una sola"):
            question("¿Cuál?", ["- [x] a", "- [ ] b", "Número: 3"])

    def test_a_question_with_no_answer_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "debe ser"):
            question("¿Cuál?", ["solo texto"])

    def test_a_bad_number_or_negative_tolerance_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "no es un número"):
            question("¿Cuánto?", ["Número: tres"])
        with self.assertRaisesRegex(ValueError, "negativa"):
            question("¿Cuánto?", ["Número: 3", "Tolerancia: -1"])

    def test_a_decimal_comma_is_a_number(self):
        self.assertEqual(question("¿Cuánto?", ["Número: 2,5"])["number"], 2.5)

    def test_a_mark_inside_a_code_block_is_part_of_the_prompt(self):
        q = question("¿Qué imprime?", ["```c", "Número: 3", "```", "Número: 7"])
        self.assertEqual(q["number"], 7.0)
        self.assertIn("Número: 3", q["prompt"])

    def test_a_too_long_prompt_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "prompt"):
            question("¿?", ["x" * 2100, "Número: 1"])


if __name__ == "__main__":
    unittest.main()
