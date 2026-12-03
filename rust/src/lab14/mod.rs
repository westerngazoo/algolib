//! LAB 14 — Números primos: cribas y Miller–Rabin. Notas: notas/L14-primos.md (§8)
//!
//! Mismos contratos que en C++ (ver primes.hpp). Las listas salen en orden creciente.
//! Fuera de las precondiciones, la función puede hacer *panic*.
//!
//! Contraste con C y C++: `u128` es un tipo del lenguaje (no hace falta `__int128`), y en
//! modo debug un `u64` que se desborda hace *panic* en lugar de dar la vuelta en silencio.
//! Un `Vec<bool>` usa un byte por elemento: para un bit por impar, `Vec<u64>`.

/// Los primos `<= n`. Precondición: `n < 2^32`. Con `n < 2`, vector vacío.
pub fn primes_up_to(n: u64) -> Vec<u64> { todo!() }

/// Los primos en `[a, b)`. Con `a >= b`, vector vacío. Si `a < b`, precondición:
/// `b <= 2^40` y `b - a <= 2^24` (así los primos base son `<= 2^20`).
pub fn segmented_primes(a: u64, b: u64) -> Vec<u64> { todo!() }

/// `(a·b) mod n` para cualquier `a` y `b`. Precondición: `n >= 1` (con `n = 0`, *panic*).
pub fn mulmod(a: u64, b: u64, n: u64) -> u64 { todo!() }

/// `a^e mod n` para cualquier `a` y `e`. Precondición: `n >= 1` (con `n = 0`, *panic*).
/// `powmod(a, 0, n)` es `1 % n`: con `n = 1` todo da 0.
pub fn powmod(a: u64, e: u64, n: u64) -> u64 { todo!() }

/// ¿`n` es primo? Determinista para todo `u64` (L14 §4.6).
pub fn is_prime_u64(n: u64) -> bool { todo!() }

/// El menor primo `>= x`. Con `x <= 2` da 2. Si `x > 2^64 - 59`, `None`.
pub fn next_prime(x: u64) -> Option<u64> { todo!() }
