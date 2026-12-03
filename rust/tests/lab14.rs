mod common;
use algolib::lab14::*;
use common::Lcg;

fn main() {
    common::run(
        "lab14",
        cases![
            primos_chicos, primos_vs_division, pi_de_un_millon,
            ventana_vacia, ventanas_chicas, ventana_100_130, ventanas_aleatorias,
            ventana_10_12, ventana_tope_2_40, ventanas_grandes_vs_division, ventana_ancha,
            mulmod_cerca_de_2_64, mulmod_aleatorio, powmod_casos_borde, powmod_constantes,
            is_prime_chicos, carmichael, pseudoprimos_fuertes_base_2, pseudoprimos_fuertes_k_bases,
            primos_grandes, next_prime_casos, next_prime_vs_criba, next_prime_aleatorio,
        ],
    );
}

const M64: u64 = u64::MAX - 58; // 2^64 − 59, el mayor primo de 64 bits
const P61: u64 = (1 << 61) - 1; // primo de Mersenne 2^61 − 1
const T40: u64 = 1 << 40;

// ---------- oráculos (independientes de tu código) ----------

/// División de prueba, O(√n).
fn primo_lento(n: u64) -> bool {
    if n < 2 { return false; }
    let mut d = 2;
    while d * d <= n {
        if n % d == 0 { return false; }
        d += 1;
    }
    true
}

/// Criba de un byte por número: `es_p[i]` para `0 <= i <= lim`.
fn criba_ingenua(lim: u64) -> Vec<bool> {
    let mut es_p: Vec<bool> = (0..=lim).map(|i| i >= 2).collect();
    let mut p = 2;
    while p * p <= lim {
        if es_p[p as usize] {
            let mut m = p * p;
            while m <= lim { es_p[m as usize] = false; m += p; }
        }
        p += 1;
    }
    es_p
}

/// División de prueba por una lista de primos (que llegue al menos hasta √n).
fn primo_por_division(n: u64, primos: &[u64]) -> bool {
    n >= 2 && primos.iter().take_while(|&&p| p * p <= n).all(|&p| n % p != 0)
}

/// Antes de llamar a next_prime con x grande: si is_prime_u64 dice que r no es primo, el
/// ciclo de next_prime no se detiene en r y probaría ~2^64 candidatos. Mejor fallar ya.
fn exige_primo(r: u64) {
    assert!(is_prime_u64(r), "arregla primero is_prime_u64: dice que {r} no es primo");
}

/// `(a·b) mod n` sumando y duplicando, sin 128 bits: O(64) sumas.
fn sumamod(x: u64, y: u64, n: u64) -> u64 { if x >= n - y { x - (n - y) } else { x + y } } // x, y < n
fn mulmod_lento(mut a: u64, mut b: u64, n: u64) -> u64 {
    let mut r = 0;
    a %= n;
    while b > 0 {
        if b & 1 == 1 { r = sumamod(r, a, n); }
        a = sumamod(a, a, n);
        b >>= 1;
    }
    r
}

/// `Lcg::next` da 31 bits; tres llamadas cubren los 64.
fn u64_aleatorio(r: &mut Lcg) -> u64 {
    let x = r.next() << 42;
    let x = x ^ (r.next() << 21);
    x ^ r.next()
}

/// La lista son exactamente los `i` en `[a, b)` con `es_p[i]`, en orden creciente.
fn igual_a_oraculo(l: &[u64], es_p: &[bool], a: u64, b: u64) {
    let mut j = 0;
    for i in a..b {
        if !es_p[i as usize] { continue; }
        assert!(j < l.len(), "faltan primos en [{a}, {b}): el {i} no está");
        assert_eq!(l[j], i, "ventana [{a}, {b})");
        j += 1;
    }
    assert_eq!(l.len(), j, "ventana [{a}, {b})");
}

/// Creciente, primera, última y suma: una huella de una lista larga.
fn huella(l: &[u64], k: usize, primero: u64, ultimo: u64, suma: u64) {
    assert_eq!(l.len(), k);
    assert_eq!(l[0], primero);
    assert_eq!(l[l.len() - 1], ultimo);
    assert!(l.windows(2).all(|w| w[0] < w[1]), "la lista no es creciente");
    assert_eq!(l.iter().sum::<u64>(), suma);
}

// ---------- primes_up_to ----------

/// n < 2 da la lista vacía; el 2 entra aunque sea par; n se incluye.
fn primos_chicos() {
    assert!(primes_up_to(0).is_empty());
    assert!(primes_up_to(1).is_empty());
    assert_eq!(primes_up_to(2), [2]);
    assert_eq!(primes_up_to(3), [2, 3]);
    assert_eq!(primes_up_to(30), [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]);
    let l = primes_up_to(25); // 25 = 5²: p·p == n debe tacharse
    assert_eq!((l.len(), l[l.len() - 1]), (9, 23));
    let l = primes_up_to(29); // n primo: se incluye
    assert_eq!((l.len(), l[l.len() - 1]), (10, 29));
}

/// Cada n <= 300 (pares, impares, cuadrados de primos) y n = 10^5, contra división de prueba.
fn primos_vs_division() {
    let lim = 100_000;
    let es_p: Vec<bool> = (0..=lim).map(primo_lento).collect();
    for n in 0..=300 { igual_a_oraculo(&primes_up_to(n), &es_p, 0, n + 1); }
    let l = primes_up_to(lim);
    igual_a_oraculo(&l, &es_p, 0, lim + 1);
    assert_eq!(l.len(), 9592);
}

/// π(10^6) = 78 498 (L14 §5); el último es 999 983.
fn pi_de_un_millon() {
    huella(&primes_up_to(1_000_000), 78498, 2, 999_983, 37_550_402_023);
}

// ---------- segmented_primes ----------

/// a >= b: lista vacía sin mirar las precondiciones (b puede ser enorme).
fn ventana_vacia() {
    for (a, b) in [(0, 0), (5, 5), (130, 100), (u64::MAX, u64::MAX), (u64::MAX, 0), (T40, 2)] {
        assert!(segmented_primes(a, b).is_empty(), "ventana [{a}, {b})");
    }
}

/// Todas las [a, b) con 0 <= a <= b <= 120, incluidas las que empiezan en 0, 1 y 2:
/// el 0 y el 1 no son primos, y sin el max con p² el primo p se tacha a sí mismo.
fn ventanas_chicas() {
    let lim = 100_000;
    let es_p = criba_ingenua(lim);
    for a in 0..=120 {
        for b in a..=120 { igual_a_oraculo(&segmented_primes(a, b), &es_p, a, b); }
    }
    for a in 0..=2 { igual_a_oraculo(&segmented_primes(a, lim + 1), &es_p, a, lim + 1); }
}

/// El ejemplo de L14 §3.2: el 7 empieza en 105 y el 11 en 121, no en 110.
fn ventana_100_130() {
    assert_eq!(segmented_primes(100, 130), [101, 103, 107, 109, 113, 127]);
}

/// 300 ventanas al azar en [0, 2·10^6), anchos 0..5000, contra la criba simple.
fn ventanas_aleatorias() {
    let lim = 2_000_000;
    let es_p = criba_ingenua(lim);
    let mut rng = Lcg::new(141);
    for _ in 0..300 {
        let a = rng.below(lim);
        let b = (a + rng.below(5001)).min(lim);
        igual_a_oraculo(&segmented_primes(a, b), &es_p, a, b);
    }
}

/// La ventana de L14 §3.1: [10^12, 10^12 + 10^6) sin cribar los 10^12 anteriores.
fn ventana_10_12() {
    let a = 1_000_000_000_000;
    huella(&segmented_primes(a, a + 1_000_000), 36249, 1_000_000_000_039, 1_000_000_999_999, 36_249_018_122_131_905);
}

/// [2^40 − 1000, 2^40): b en el límite de la precondición; 26 primos.
fn ventana_tope_2_40() {
    huella(&segmented_primes(T40 - 1000, T40), 26, 1_099_511_626_781, 1_099_511_627_689, 28_587_302_309_106);
}

/// 10 ventanas al azar cerca de 2^40 contra la división de prueba por los primos <= 2^20.
fn ventanas_grandes_vs_division() {
    let es_p = criba_ingenua(1 << 20);
    let primos: Vec<u64> = (0..=1u64 << 20).filter(|&i| es_p[i as usize]).collect();
    let mut rng = Lcg::new(142);
    for _ in 0..10 {
        let a = T40 - 1 - rng.below(1 << 24);
        let b = (a + rng.below(301)).min(T40);
        let esperado: Vec<u64> = (a..b).filter(|&x| primo_por_division(x, &primos)).collect();
        assert_eq!(segmented_primes(a, b), esperado, "ventana [{a}, {b})");
    }
}

/// Ventana de 2^20 números que termina en b = 2^40 (primos base hasta 2^20): la
/// criba segmentada sin cribar los 2^40 anteriores.
fn ventana_ancha() {
    huella(&segmented_primes(T40 - (1 << 20), T40), 37798, 1_099_510_579_247, 1_099_511_627_689, 41_559_320_701_046_562);
}

// ---------- mulmod y powmod ----------

/// Productos de casi 128 bits: `a * b % n` en 64 bits da basura (y en debug, *panic*).
/// Valores de Python.
fn mulmod_cerca_de_2_64() {
    assert_eq!(mulmod(u64::MAX, u64::MAX, M64), 3364);
    assert_eq!(mulmod(M64 - 1, M64 - 1, M64), 1); // (−1)² = 1
    assert_eq!(mulmod(1 << 63, 2, u64::MAX), 1); // 2^64 ≡ 1
    assert_eq!(mulmod(u64::MAX, u64::MAX, u64::MAX), 0);
    assert_eq!(mulmod(123_456_789_123_456_789, 987_654_321_987_654_321, M64), 14_759_604_945_044_498_069);
    assert_eq!(mulmod(u64::MAX, u64::MAX - 1, 1_000_000_007), 532_600_269); // a, b >= n
    assert_eq!(mulmod((1 << 62) + 1, (1 << 62) + 3, (1 << 63) + 5), 6_917_529_027_641_081_859);
    assert_eq!(mulmod(u64::MAX, u64::MAX, 1), 0); // n = 1: todo es 0
    assert_eq!(mulmod(0, u64::MAX, M64), 0);
    assert_eq!(mulmod(7, 6, 5), 2);
}

/// 2000 ternas al azar (la mitad con n >= 2^63) contra sumar y duplicar.
fn mulmod_aleatorio() {
    let mut rng = Lcg::new(143);
    for q in 0..2000 {
        let (a, b, mut n) = (u64_aleatorio(&mut rng), u64_aleatorio(&mut rng), u64_aleatorio(&mut rng));
        if q % 2 == 1 { n |= 1 << 63; }
        if n == 0 { n = 1; }
        assert_eq!(mulmod(a, b, n), mulmod_lento(a, b, n), "mulmod({a}, {b}, {n})");
    }
}

/// e = 0 da 1 % n (con n = 1, 0, no 1); a >= n se reduce; 0^0 = 1.
fn powmod_casos_borde() {
    assert_eq!(powmod(5, 0, 1), 0);
    assert_eq!(powmod(0, 0, 1), 0);
    assert_eq!(powmod(u64::MAX, u64::MAX, 1), 0);
    assert_eq!(powmod(5, 1, 1), 0);
    assert_eq!(powmod(0, 0, 7), 1);
    assert_eq!(powmod(10, 0, u64::MAX), 1);
    assert_eq!(powmod(0, 5, 7), 0);
    assert_eq!(powmod(u64::MAX, 1, M64), 58);
    assert_eq!(powmod(3, 13, 7), 3); // la tabla de L14 §4.7
}

/// Exponentes y módulos de 64 bits (valores de pow(a, e, n) de Python) y Fermat.
fn powmod_constantes() {
    assert_eq!(powmod(2, 64, u64::MAX), 1);
    assert_eq!(powmod(3, 1_000_000_000_000_000_000, M64), 4_014_180_641_660_839_766);
    assert_eq!(powmod(u64::MAX, u64::MAX, M64), 4_959_809_447_704_153_900);
    assert_eq!(powmod(u64::MAX - 2, M64 - 2, M64), 14_164_464_199_455_548_517);
    assert_eq!(powmod(10, u64::MAX, P61), 1_000_000_000_000_000);
    assert_eq!(powmod(2, 1023, 2047), 1); // L14 §4.5: 2 miente
    assert_eq!(powmod(3, 1023, 2047), 1565);
    assert_eq!(powmod(2, 35, 561), 263); // L14 §4.4
    let mut rng = Lcg::new(144);
    for _ in 0..300 {
        let a = 1 + u64_aleatorio(&mut rng) % (M64 - 1);
        assert_eq!(powmod(a, M64 - 1, M64), 1, "Fermat con a = {a}");
        assert_eq!(powmod(a, P61 - 1, P61), if a % P61 != 0 { 1 } else { 0 });
        let (e1, e2, n) = (u64_aleatorio(&mut rng) >> 2, u64_aleatorio(&mut rng) >> 2, u64_aleatorio(&mut rng) | 1);
        assert_eq!(powmod(a, e1 + e2, n), mulmod_lento(powmod(a, e1, n), powmod(a, e2, n), n));
    }
}

// ---------- is_prime_u64 ----------

/// 0 y 1 no son primos, 2 sí; todo n <= 10^5 contra la criba simple.
fn is_prime_chicos() {
    assert!(!is_prime_u64(0));
    assert!(!is_prime_u64(1));
    assert!(is_prime_u64(2));
    assert!(is_prime_u64(3));
    assert!(!is_prime_u64(4));
    let es_p = criba_ingenua(100_000);
    for n in 0..=100_000 { assert_eq!(is_prime_u64(n), es_p[n as usize], "n = {n}"); }
}

/// Pasan Fermat con base 2 (2^(n−1) ≡ 1), pero Miller–Rabin los delata.
fn carmichael() {
    for n in [561, 1105, 1729, 2465, 2821, 6601, 8911] {
        assert_eq!(powmod(2, n - 1, n), 1);
        assert!(!is_prime_u64(n), "{n} es de Carmichael");
    }
}

/// Engañan a Miller–Rabin con la base 2 sola: hace falta más de una base.
fn pseudoprimos_fuertes_base_2() {
    for n in [2047, 3277, 4033, 4681, 8321] { assert!(!is_prime_u64(n), "{n} es compuesto"); }
}

/// El menor compuesto que engaña a las primeras 2, 3, 4, 5, 6, 8 y 11 bases primas;
/// 3825123056546413051 solo lo delata el 37 (L14 §4.6): no te saltes bases.
fn pseudoprimos_fuertes_k_bases() {
    for n in [1_373_653, 25_326_001, 3_215_031_751, 2_152_302_898_747, 3_474_749_660_383,
              341_550_071_728_321, 3_825_123_056_546_413_051u64] {
        assert!(!is_prime_u64(n), "{n} es compuesto");
    }
}

/// Primos y compuestos de 64 bits: mulmod de 128 bits obligatorio.
fn primos_grandes() {
    assert!(is_prime_u64(P61));
    assert!(is_prime_u64(M64));
    assert!(is_prime_u64(u64::MAX - 82)); // 2^64 − 83
    assert!(is_prime_u64(P61 + 16)); // 2^61 + 15
    let (p, q) = (4_294_967_291u64, 4_294_967_279u64); // 2^32 − 5, 2^32 − 17
    assert!(is_prime_u64(p));
    assert!(is_prime_u64(q));
    assert!(!is_prime_u64(p * q)); // < 2^64
    assert!(!is_prime_u64(p * p));
    assert!(!is_prime_u64(u64::MAX)); // 3·5·17·257·641·65537·6700417
    for n in M64 + 1..=u64::MAX { assert!(!is_prime_u64(n), "{n} es compuesto"); } // 2^64 − 58 .. 2^64 − 1
}

// ---------- next_prime ----------

/// x <= 2 da 2; x primo se devuelve a sí mismo; arriba de 2^64 − 59 no hay.
/// Antes de cada llamada se exige que is_prime_u64 acierte en [x, r]: así un is_prime_u64
/// roto da FAIL aquí en lugar de dejar a next_prime buscando para siempre.
fn next_prime_casos() {
    let casos = [(0, 2), (1, 2), (2, 2), (3, 3), (4, 5), (14, 17),
                 (1 << 61, P61 + 16), // 2^61 + 15
                 (M64 - 1, M64), (u64::MAX - 81, M64), (M64, M64)];
    for (x, r) in casos {
        exige_primo(r);
        assert!((x..r).all(|y| !is_prime_u64(y)), "arregla primero is_prime_u64: un compuesto en [{x}, {r}) pasó por primo");
        assert_eq!(next_prime(x), Some(r), "next_prime({x})");
    }
    assert_eq!(next_prime(M64 + 1), None);
    assert_eq!(next_prime(u64::MAX), None); // x += 2 daría la vuelta (en debug, panic)
}

/// Todo x <= 10^4 contra la criba simple.
fn next_prime_vs_criba() {
    let es_p = criba_ingenua(10_100);
    for x in 0..=10_000u64 {
        let esperado = (x..).find(|&y| es_p[y as usize]);
        assert_eq!(next_prime(x), esperado, "next_prime({x})");
    }
}

/// x al azar (de 64 bits y junto al tope): r primo, r >= x y ningún primo en [x, r).
/// Primero, is_prime_u64 debe reconocer primos de 64 bits: si no, next_prime no termina.
fn next_prime_aleatorio() {
    for p in [M64, P61, u64::MAX - 82] { exige_primo(p); }
    let mut rng = Lcg::new(145);
    for q in 0..200 {
        let x = if q % 2 == 1 { u64_aleatorio(&mut rng) } else { M64 - rng.below(1_000_000) };
        let Some(r) = next_prime(x) else { panic!("next_prime({x}) = None") };
        assert!(r >= x && is_prime_u64(r), "next_prime({x}) = {r}");
        assert!(r - x <= 2000, "next_prime({x}) = {r}: el mayor hueco bajo 2^64 es 1550");
        assert!((x..r).all(|y| !is_prime_u64(y)), "hay un primo en [{x}, {r})");
    }
}
