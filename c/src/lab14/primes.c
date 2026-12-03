/* LAB14 — tu implementación de <algolib/lab14/primes.h>.
 * Reemplaza cada ALGOLIB_TODO() por tu código. Este archivo es TUYO:
 * `make actualizar` nunca lo sobrescribe.
 *
 * Orden sugerido (L14 §8): mulmod → powmod → is_prime_u64 → next_prime →
 * primes_up_to (primero con un byte por número, luego con bits) → segmented_primes.
 * Para el producto de 128 bits: `unsigned __int128` (extensión de GCC/Clang; con
 * -Wpedantic, escribe `__extension__ typedef unsigned __int128 u128;`). */
#include <algolib/lab14/primes.h>

#include <stdlib.h>
#include <string.h>

bool primes_up_to(uint64_t n, uint64_t **out, size_t *count) {
    (void)n;
    (void)out;
    (void)count;
    ALGOLIB_TODO();
}

bool segmented_primes(uint64_t a, uint64_t b, uint64_t **out, size_t *count) {
    (void)a;
    (void)b;
    (void)out;
    (void)count;
    ALGOLIB_TODO();
}

uint64_t mulmod(uint64_t a, uint64_t b, uint64_t n) {
    (void)a;
    (void)b;
    (void)n;
    ALGOLIB_TODO();
}

uint64_t powmod(uint64_t a, uint64_t e, uint64_t n) {
    (void)a;
    (void)e;
    (void)n;
    ALGOLIB_TODO();
}

bool is_prime_u64(uint64_t n) {
    (void)n;
    ALGOLIB_TODO();
}

bool next_prime(uint64_t x, uint64_t *out) {
    (void)x;
    (void)out;
    ALGOLIB_TODO();
}
