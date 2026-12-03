/* alarm(), write() y _exit() son POSIX: con -std=c17 (sin extensiones) glibc no los
 * declara a menos que se pida POSIX explícitamente. */
#define _POSIX_C_SOURCE 200809L

#include "algotest.h"

#include <setjmp.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

enum { RES_OK = 0, RES_FAIL = 1, RES_TODO = 2 };

static jmp_buf entorno;
static char mensaje[512];
static int n_ok, n_fail, n_todo;

_Noreturn void algolib_todo(const char *funcion) {
    snprintf(mensaje, sizeof mensaje, "no implementado: %s", funcion);
    longjmp(entorno, RES_TODO);
}

_Noreturn void algotest_fail(const char *file, int line, const char *msg) {
    snprintf(mensaje, sizeof mensaje, "%s:%d  %s", file, line, msg);
    longjmp(entorno, RES_FAIL);
}

/* Límite de tiempo por caso: un ciclo infinito en el código del alumno se reporta
 * como [FAIL] en vez de congelar la terminal. alarm() es POSIX; donde no existe
 * SIGALRM (Windows) los casos corren sin límite. */
#ifdef SIGALRM
#define LIMITE_S 30
#define TEXTO2_(x) #x
#define TEXTO_(x) TEXTO2_(x)

static const char *volatile caso_actual;

static void escribir(const char *s) { (void)!write(STDOUT_FILENO, s, strlen(s)); }

/* Solo funciones async-signal-safe (write, strlen, _exit): el caso pudo quedar
 * detenido a la mitad de un printf o un malloc. stdout va con búfer de línea, así
 * que no queda nada pendiente en el búfer de stdio que _exit pudiera perder. */
static void al_agotar_tiempo(int sig) {
    (void)sig;
    escribir("  [FAIL] ");
    escribir(caso_actual);
    escribir("\n         tiempo agotado (" TEXTO_(LIMITE_S) " s): ¿un ciclo infinito?\n");
    _exit(1);
}

static void armar_limite(const char *caso) {
    caso_actual = caso;
    alarm(LIMITE_S);
}
static void desarmar_limite(void) { alarm(0); }
/* signal() basta: el manejador termina el proceso en la primera alarma, así que no
 * importa si el sistema lo reinstala (BSD) o no (System V). */
static void instalar_limite(void) { signal(SIGALRM, al_agotar_tiempo); }
#else
static void armar_limite(const char *caso) { (void)caso; }
static void desarmar_limite(void) {}
static void instalar_limite(void) {}
#endif

int algotest_run(const char *suite, const AlgoTest *tests) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    instalar_limite();
    printf("== %s (C) ==\n", suite);
    for (const AlgoTest *t = tests; t->name != NULL; t++) {
        switch (setjmp(entorno)) {
            case RES_OK:
                armar_limite(t->name);
                t->fn();
                n_ok++;
                printf("  [ OK ] %s\n", t->name);
                break;
            case RES_TODO:
                n_todo++;
                printf("  [TODO] %s  (%s)\n", t->name, mensaje);
                break;
            default:
                n_fail++;
                printf("  [FAIL] %s\n         %s\n", t->name, mensaje);
                break;
        }
        desarmar_limite(); /* también tras un longjmp de CHECK o ALGOLIB_TODO */
        fflush(stdout);
    }
    printf("-- %d ok, %d fallidos, %d pendientes\n", n_ok, n_fail, n_todo);
    fflush(stdout);
    /* Si algo falló o está pendiente, un caso abortado pudo dejar memoria sin liberar:
     * salimos con _exit para que LeakSanitizer no reporte esas fugas "falsas". */
    if (n_fail || n_todo) _exit(1);
    return 0;
}
