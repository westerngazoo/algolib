/* LAB 14 — Números primos: cribas y Miller–Rabin.  Notas: notas/L14 (§8 Guía del Lab 14)
 *  primes_up_to      criba de Eratóstenes, un bit por impar; O(n lg lg n)
 *  segmented_primes  criba segmentada de la ventana [a, b); O(√b + (b − a) lg lg b)
 *  mulmod, powmod    aritmética módulo n sin desbordamiento (producto de 128 bits)
 *  is_prime_u64      Miller–Rabin determinista con las 12 bases 2, 3, …, 37
 *  next_prime        el menor primo >= x
 *
 * Listas (convención del curso, L01): las funciones que pueden fallar devuelven bool,
 * false = sin memoria. Con true, *out es un arreglo nuevo de malloc con *count primos
 * en orden creciente, que el llamador libera con free; si la lista es vacía,
 * *out = NULL y *count = 0. Con false también *out = NULL y *count = 0.
 * out y count no pueden ser NULL. Fuera de las precondiciones: comportamiento indefinido. */
#ifndef ALGOLIB_LAB14_PRIMES_H
#define ALGOLIB_LAB14_PRIMES_H

#include <algolib/common.h>

/* Los primos <= n. Precondición: n < 2^32. Con n < 2, lista vacía. */
bool primes_up_to(uint64_t n, uint64_t **out, size_t *count);

/* Los primos en [a, b). Con a >= b, lista vacía. Si a < b, precondición:
 * b <= 2^40 y b − a <= 2^24 (así los primos base son <= 2^20 y p·p cabe holgado). */
bool segmented_primes(uint64_t a, uint64_t b, uint64_t **out, size_t *count);

/* (a·b) mod n para cualquier a y b. Precondición: n >= 1. */
uint64_t mulmod(uint64_t a, uint64_t b, uint64_t n);

/* a^e mod n para cualquier a y e. Precondición: n >= 1. powmod(a, 0, n) = 1 % n. */
uint64_t powmod(uint64_t a, uint64_t e, uint64_t n);

/* ¿n es primo? Determinista para todo uint64_t (L14 §4.6). */
bool is_prime_u64(uint64_t n);

/* El menor primo >= x en *out. Con x <= 2 da 2. Si x > 2^64 − 59 no hay primo de
 * 64 bits >= x: devuelve false y deja *out sin tocar. out no puede ser NULL. */
bool next_prime(uint64_t x, uint64_t *out);

#endif
