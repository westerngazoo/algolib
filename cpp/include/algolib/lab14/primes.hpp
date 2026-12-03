// LAB 14 — Números primos: cribas y Miller–Rabin.
// Notas: notas/L14-primos.md (§8 Guía del Lab 14)
//
//  función            qué hace                                         costo
//  primes_up_to       primos <= n; criba de Eratóstenes, un bit/impar  O(n lg lg n)
//  segmented_primes   primos en [a, b); criba segmentada               O(√b + (b − a) lg lg b)
//  mulmod             (a·b) mod n sin desbordamiento                   O(1)
//  powmod             a^e mod n por cuadrados repetidos                O(lg e)
//  is_prime_u64       Miller–Rabin determinista, bases 2, 3, …, 37     O(lg n) mulmods por base
//  next_prime         menor primo >= x                                 ~ln x candidatos
//
// Contratos (fuera de las precondiciones: comportamiento indefinido):
//   primes_up_to(n):        precondición n < 2^32. Con n < 2, vector vacío.
//   segmented_primes(a, b): con a >= b, vector vacío. Si a < b, precondición
//                           b <= 2^40 y b − a <= 2^24 (primos base <= 2^20).
//   Las listas salen en orden creciente.
//   mulmod, powmod:         cualquier a, b, e; precondición n >= 1.
//                           powmod(a, 0, n) = 1 % n: con n = 1 todo da 0.
//   is_prime_u64:           determinista para todo uint64_t.
//   next_prime(x):          con x <= 2 da 2; con x > 2^64 − 59, std::nullopt.
//
// Producto de 128 bits: `unsigned __int128` (extensión de GCC/Clang; con -Wpedantic,
// `__extension__ typedef unsigned __int128 u128;`).
#pragma once

#include <algolib/common.hpp>

#include <cstdint>
#include <optional>
#include <vector>

namespace algolib {

inline std::vector<std::uint64_t> primes_up_to(std::uint64_t n) { (void)n; ALGOLIB_TODO(); }

inline std::vector<std::uint64_t> segmented_primes(std::uint64_t a, std::uint64_t b) {
    (void)a; (void)b; ALGOLIB_TODO();
}

inline std::uint64_t mulmod(std::uint64_t a, std::uint64_t b, std::uint64_t n) {
    (void)a; (void)b; (void)n; ALGOLIB_TODO();
}

inline std::uint64_t powmod(std::uint64_t a, std::uint64_t e, std::uint64_t n) {
    (void)a; (void)e; (void)n; ALGOLIB_TODO();
}

inline bool is_prime_u64(std::uint64_t n) { (void)n; ALGOLIB_TODO(); }

inline std::optional<std::uint64_t> next_prime(std::uint64_t x) { (void)x; ALGOLIB_TODO(); }

}  // namespace algolib
