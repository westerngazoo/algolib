# Llevar las notas a Akademos

Cómo convertir las notas del curso (`notas/LNN-*.md`) en cursos de Akademos y
verlos en un Akademos local. La conversión es mecánica: el texto de Akademos es
el de las notas, así que **para cambiar lo que se ve en Akademos se editan las
notas y se vuelve a exportar**. El JSON no se edita a mano.

## 1. Exportar

```bash
make akademos                      # todas las lecciones
make akademos LECCIONES="L00 L03"  # solo esas
```

El comando:
1. regenera los diagramas (`make diagramas`);
2. corre las pruebas del convertidor;
3. escribe `notas/akademos/algolib.json` (está en `.gitignore`).

El guion del profesor nunca se exporta.

Qué queda en Akademos:
- **Un curso por lección**, «Algoritmos · LNN — título». Es un curso por
  lección y no uno solo porque el servidor acepta a lo sumo 2 MB por curso, y
  los diagramas incrustados pesan. Si una lección pasa de 2 MB, el exportador
  lo avisa con ⚠.
- **Una lección del curso por cada sección `## `**, con una lectura. Lo que va
  antes de la primera sección abre la primera.

## 2. Importar en un Akademos local

En el checkout de Akademos (`~/projects/akademos`, o un worktree ya construido):

```bash
PORT=8795 AKADEMOS_DEMO_DB=target/algolib.redb scripts/demo.sh
```

```bash
BASE=http://localhost:8795 EMAIL=professor@akademos.test PASSWORD=akademos-professor-2026 \
  target/debug/akctl import ~/code/personal/algolib/notas/akademos/algolib.json
```

Para verlo, abre http://localhost:8795/app/ y entra con la cuenta de alumno
del demo (`student@akademos.test`; su contraseña está en el seed del demo).

Importar otra vez un curso con el **mismo título** lo actualiza: Akademos
vacía su árbol de lecciones y lo vuelve a crear. Los ids cambian, así que se
pierde el progreso de los alumnos y cualquier video que el profesor haya
agregado en el editor. Para empezar de cero, para el demo con
`PORT=8795 scripts/stop.sh`, borra `target/algolib.redb` y vuelve a
arrancarlo.

## 2b. La clase, desde el guion

El libro son las notas (sección 1). La **clase** es otro curso,
«Algoritmos · LNN — Clase: título», que se arma desde el guion del profesor:

```bash
make akademos-clase LECCIONES=L01             # escribe notas/akademos/L01-clase.json
make akademos-clase LECCIONES=L01 ESTRICTO=1  # falla si hay avisos
```

- Cada `# CLASE N` / `# RECITACIÓN` del guion es un módulo y cada `## §` una
  lección con: un video vacío para grabar, una pregunta por cada ❓ (`number`
  si la respuesta esperada es un número; si no, `text` con la respuesta
  modelo) y «Lee en el libro» con enlaces a las secciones que cita el guion.
  La última lección enlaza al lab en GitHub.
- **No sale nunca:** el Anexo (soluciones), 💡, ⚠️, ⏱️, 🗣️ y ✍️.
- `notas/akademos/LNN-grabacion.md` es para el profesor y no se importa: por
  cada video, lo que dice (🗣️), dibuja (✍️) y sus notas, con la marca de cada
  pregunta.
- **Aviso de desfase:** si el guion cita «notas §X» o «LNN §X» y esa sección
  no existe, sale un ⚠ (y con `ESTRICTO=1`, un error).
- Las respuestas esperadas se copian tal cual: escríbelas para el alumno, no
  como nota para el profesor («Alguien dirá…»).
- Se importa con el mismo `akctl import`. Ojo: reimportar borra los videos que
  hayas subido en el editor (ver arriba).

## 2c. El camino, el lab y el curso «Entrevista»

- **Camino.** `make akademos` escribe también `notas/akademos/camino.json`: el
  camino «Estructuras de Datos y Algoritmos», con los cursos de las lecciones en
  orden. Se importa **después** del libro: `akctl import-path notas/akademos/camino.json`
  (aparece en «Caminos»). Los cursos quedan además encadenados como prerrequisitos.
- **Lab.** Cada curso del libro termina con una lección «Lab NN»: el comando
  `make labNN` y enlaces al código y a las pruebas del lab en GitHub.
- **Entrevista.** Un curso aparte, «Algoritmos · Entrevista», con un módulo por
  lección: «Resumen» (hoja de repaso) y «Preguntas» (opción múltiple y numéricas,
  que Akademos califica; de texto, que el alumno se autoevalúa). Se escribe en
  `notas/entrevista/LNN-entrevista.md`:

  ```markdown
  # L05 — Entrevista: Ordenamiento
  ## Resumen
  …la hoja de repaso, en Markdown…
  ## Preguntas
  ### ¿Cota inferior de ordenar por comparaciones?
  - [ ] $O(n)$
  - [x] $\Omega(n \lg n)$
  Por qué: el árbol de decisión tiene $n!$ hojas.

  ### ¿Comparaciones de mergesort con $n=4$, peor caso?
  Número: 5
  Tolerancia: 0
  Por qué: …

  ### Explica con tus palabras…
  Respuesta modelo: …
  ```

  `make akademos-entrevista [LECCIONES="L05 L06"]` escribe
  `notas/akademos/entrevista.json`; se importa con `akctl import`. Una pregunta
  mal formada (dos `[x]`, sin respuesta, número inválido) detiene la exportación.

## 3. Escribir notas que se vean bien en Akademos

Akademos dibuja tal cual tres cosas que las notas ya usan (R-0110 de Akademos):

| En las notas | En Akademos |
|---|---|
| `::: {.tabs}` … `:::` con bloques de código | Pestañas C / C++ / Rust (el nombre sale del lenguaje); clic o flechas para cambiar |
| Cualquier bloque ` ```c `, ` ```{.rust .x} ` | El bloque con un botón «Copiar» |
| ` ```{.text .salida} ` | La salida, sin botón «Copiar» |
| `<details><summary>Solución</summary>` … `</details>` | Una sección que se abre y se cierra |
| `$…$`, `$$…$$`, `### …` | Igual |

Lo demás lo reescribe el exportador:

| En las notas | En Akademos |
|---|---|
| Tabla | Una lista, una viñeta por fila: «**celda 1** · encabezado 2: celda 2 · …» |
| Cita `> …` | Párrafo normal: se pierde el recuadro |
| `---` | Se quita |
| ` ```{.rust .no-compila} ` fuera de pestañas | Una nota «(no compila, a propósito)» antes del bloque |
| `![alt](diagramas/x.svg)` | PNG incrustado, renderizado con Chrome sin ventana (Akademos no acepta SVG). Sin Chrome, queda *[alt]* |

Reglas prácticas:
- **Una sección `## ` es una lección de Akademos**, sin su «3. » del título (Akademos numera las lecciones; la lectura conserva el número para los «§3.2» del texto). Si una sección es enorme,
  partirla en dos `## ` la hace más fácil de leer allá.
- **Dentro de `::: {.tabs}` solo van bloques de código.** Con una frase en
  medio, Akademos deja el bloque sin pestañas (y se ve `::: {.tabs}`).
- **El `<details>` va en su propia línea, exactamente**
  `<details><summary>Texto</summary>`, y `</details>` en otra. El resumen no
  lleva HTML. Cualquier otro HTML se ve como texto: Akademos escapa todo el
  HTML del autor.
- **Las tablas anchas pierden su forma.** Si la tabla es el punto (por ejemplo,
  comparar costos), un bloque de código con las columnas alineadas a mano se ve
  mejor.
- **Los diagramas van en `notas/diagramas/` como SVG con `viewBox`**, como los
  de `gen_diagramas.py`. El exportador lo necesita para el tamaño del PNG.
- **Los ejercicios de las notas siguen siendo lectura.** Los quizzes
  calificados salen del guion (sección 2b). En una pregunta de opción
  múltiple, la explicación por opción es opcional.

## 4. Cambiar el convertidor

- La lógica pura está en `akademos_export.py` (`convert`, `sections`, `course`).
- Sus pruebas están en `test_akademos_export.py`. Corren con:

  ```bash
  python3 -m unittest notas/herramientas/test_akademos_export.py
  ```

- Una regla nueva de conversión lleva su prueba.
