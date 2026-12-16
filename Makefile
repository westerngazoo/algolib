# algolib — atajos para correr los labs en C, C++ y Rust.
#
#   make lab01         # el lab 01 en los tres lenguajes
#   make c-lab01       # solo C
#   make cpp-lab01     # solo C++
#   make rust-lab01    # solo Rust
#   make c-fugas-lab01 # busca fugas de memoria en tu C (en macOS usa `leaks`)
#   make all-labs      # todos los labs, los tres lenguajes
#   make extraer-L00   # copia los programas de las notas de L00 a ejemplos/L00/
#   make akademos      # exporta las notas a Akademos (notas/akademos/algolib.json)
#   make akademos-clase LECCIONES=L01  # la clase de L01 en Akademos, desde su guion
#   make akademos-entrevista  # el curso «Entrevista» (notas/entrevista/) en Akademos
#   make clean

LABS := $(patsubst cpp/tests/%,%,$(wildcard cpp/tests/lab*))
BUILD := cpp/build
CBUILD := c/build

# Nota: las reglas lab%/cpp-lab%/rust-lab% son patrones; no se declaran .PHONY
# porque make omite la búsqueda de reglas implícitas para objetivos .PHONY.
.PHONY: all-labs clean configure cconfigure html diagramas ejemplos extraer actualizar akademos akademos-clase akademos-entrevista

configure:
	@cmake -S cpp -B $(BUILD) > /dev/null

cconfigure:
	@cmake -S c -B $(CBUILD) > /dev/null

c-lab%: cconfigure
	@cmake --build $(CBUILD) --target lab$*_tests -- --no-print-directory 2>&1 | grep -Ev '^\[|^Built target|^gmake' || true
	@./$(CBUILD)/lab$*_tests || true

cpp-lab%: configure
	@cmake --build $(BUILD) --target lab$*_tests -- --no-print-directory 2>&1 | grep -Ev '^\[|^Built target|^gmake' || true
	@./$(BUILD)/lab$*_tests || true

# Fugas de memoria en C. En Linux, LeakSanitizer ya corre dentro de c-labNN.
# En macOS LeakSanitizer no existe: compilamos SIN sanitizers (leaks no convive con
# ASan) y corremos los tests bajo `leaks --atExit`, que reporta cada bloque sin liberar.
c-fugas-lab%:
ifeq ($(shell uname -s),Darwin)
	@cmake -S c -B c/build-fugas -DALGOLIB_SANITIZE=OFF > /dev/null
	@cmake --build c/build-fugas --target lab$*_tests -- --no-print-directory 2>&1 | grep -Ev '^\[|^Built target|^gmake' || true
	@MallocStackLogging=lite leaks --quiet --atExit -- ./c/build-fugas/lab$*_tests 2>&1 \
	  | grep -Ev 'MallocStackLogging|^Process [0-9]+ is not debuggable|^$$' ; true
else
	@$(MAKE) --no-print-directory c-lab$*
endif

rust-lab%:
	@cd rust && cargo test -q --test lab$* 2>&1 | grep -Ev '^\s*$$|Finished|Running|Compiling|error: test failed|Caused by|process didn.t exit' || true

lab%:
	@$(MAKE) --no-print-directory c-lab$*
	@echo
	@$(MAKE) --no-print-directory cpp-lab$*
	@echo
	@$(MAKE) --no-print-directory rust-lab$*

all-labs:
	@for l in $(LABS); do $(MAKE) --no-print-directory $$l; echo; done

diagramas:
	python3 notas/herramientas/gen_diagramas.py

# Actualiza el curso desde un zip nuevo SIN tocar tus labs (ver herramientas/actualizar.sh)
actualizar:
	@test -n "$(ZIP)" || (echo "uso: make actualizar ZIP=ruta/al/algolib.zip"; exit 1)
	@bash herramientas/actualizar.sh "$(ZIP)" "$(CURDIR)"

ejemplos:
	python3 notas/herramientas/check_ejemplos.py

# Copia los programas de las notas a ejemplos/LNN/ para correrlos y modificarlos.
# No sobrescribe carpetas existentes; FORZAR=1 las regenera.
extraer-L%:
	@cd notas/herramientas && python3 extraer_ejemplos.py L$* $(if $(FORZAR),--forzar)

extraer:
	@cd notas/herramientas && python3 extraer_ejemplos.py $(if $(FORZAR),--forzar)

html: diagramas
	python3 notas/herramientas/build_html.py

# Las notas como cursos de Akademos (ver notas/herramientas/AKADEMOS.md).
# LECCIONES="L00 L03" exporta solo esas.
akademos: diagramas
	python3 -m unittest -q notas/herramientas/test_akademos_export.py
	python3 notas/herramientas/akademos_export.py $(LECCIONES)

# La clase de cada lección como curso de Akademos, generada de su guion del
# profesor, más el guion de grabación (notas/akademos/LNN-clase.json y
# LNN-grabacion.md). LECCIONES="L01" genera solo esa; ESTRICTO=1 falla con
# cualquier aviso ⚠ (referencias al libro que no existen, ❓ sin respuesta).
akademos-clase:
	python3 -m unittest -q notas/herramientas/test_akademos_clase.py
	python3 notas/herramientas/akademos_clase.py $(LECCIONES) $(if $(ESTRICTO),--estricto)

clean:
	rm -rf $(BUILD) $(CBUILD) c/build-fugas rust/target

# El curso «Entrevista»: resumen y preguntas por lección, desde notas/entrevista/.
akademos-entrevista:
	python3 -m unittest -q notas/herramientas/test_akademos_entrevista.py
	python3 notas/herramientas/akademos_entrevista.py $(LECCIONES)
