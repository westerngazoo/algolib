#include <algolib/lab14/primes.hpp>

#include <algotest.hpp>

#include <cstdint>
#include <limits>
#include <string>
#include <vector>

using namespace algolib;
using u64 = std::uint64_t;

namespace {

constexpr u64 U64_MAX = std::numeric_limits<u64>::max();
constexpr u64 M64 = U64_MAX - 58;          // 2^64 − 59, el mayor primo de 64 bits
constexpr u64 P61 = (u64{1} << 61) - 1;    // primo de Mersenne 2^61 − 1
constexpr u64 T40 = u64{1} << 40;

// ---------- oráculos (independientes de tu código) ----------

// División de prueba, O(√n).
bool primo_lento(u64 n) {
    if (n < 2) return false;
    for (u64 d = 2; d * d <= n; ++d)
        if (n % d == 0) return false;
    return true;
}

// Criba de un byte por número: es_p[i] para 0 <= i <= lim.
std::vector<char> criba_ingenua(u64 lim) {
    std::vector<char> es_p(lim + 1, 1);
    es_p[0] = 0;
    if (lim >= 1) es_p[1] = 0;
    for (u64 p = 2; p * p <= lim; ++p)
        if (es_p[p])
            for (u64 m = p * p; m <= lim; m += p) es_p[m] = 0;
    return es_p;
}

// División de prueba por una lista de primos (que llegue al menos hasta √n).
bool primo_por_division(u64 n, const std::vector<u64>& primos) {
    if (n < 2) return false;
    for (u64 p : primos) {
        if (p * p > n) break;
        if (n % p == 0) return false;
    }
    return true;
}

// Antes de llamar a next_prime con x grande: si is_prime_u64 dice que r no es primo, el
// ciclo de next_prime no se detiene en r y probaría ~2^64 candidatos. Mejor fallar ya.
void exige_primo(u64 r) {
    if (!is_prime_u64(r))
        algotest::fail(__FILE__, __LINE__,
                       "arregla primero is_prime_u64: dice que " + std::to_string(r) + " no es primo");
}

// (a·b) mod n sumando y duplicando, sin 128 bits: O(64) sumas.
u64 sumamod(u64 x, u64 y, u64 n) { return x >= n - y ? x - (n - y) : x + y; }  // x, y < n
u64 mulmod_lento(u64 a, u64 b, u64 n) {
    u64 r = 0;
    a %= n;
    for (; b > 0; b >>= 1) {
        if (b & 1) r = sumamod(r, a, n);
        a = sumamod(a, a, n);
    }
    return r;
}

// Lcg::next da 31 bits; tres llamadas cubren los 64.
u64 u64_aleatorio(algotest::Lcg& r) {
    u64 x = r.next() << 42;
    x ^= r.next() << 21;
    return x ^ r.next();
}

// La lista son exactamente los i en [a, b) con es_p[i], en orden creciente.
void igual_a_oraculo(const std::vector<u64>& l, const std::vector<char>& es_p, u64 a, u64 b) {
    std::size_t j = 0;
    for (u64 i = a; i < b; ++i) {
        if (!es_p[i]) continue;
        CHECK(j < l.size());
        CHECK_EQ(l[j], i);
        ++j;
    }
    CHECK_EQ(l.size(), j);
}

// Creciente, primera, última y suma: una huella de una lista larga.
void huella(const std::vector<u64>& l, std::size_t k, u64 primero, u64 ultimo, u64 suma) {
    CHECK_EQ(l.size(), k);
    CHECK_EQ(l.front(), primero);
    CHECK_EQ(l.back(), ultimo);
    u64 s = 0;
    for (std::size_t i = 0; i < l.size(); ++i) {
        if (i > 0) CHECK(l[i - 1] < l[i]);
        s += l[i];
    }
    CHECK_EQ(s, suma);
}

}  // namespace

// ---------- primes_up_to ----------

TEST(primos_chicos) {
    // n < 2 da la lista vacía; el 2 entra aunque sea par; n se incluye.
    CHECK(primes_up_to(0).empty());
    CHECK(primes_up_to(1).empty());
    CHECK(primes_up_to(2) == std::vector<u64>{2});
    CHECK(primes_up_to(3) == (std::vector<u64>{2, 3}));
    CHECK(primes_up_to(30) == (std::vector<u64>{2, 3, 5, 7, 11, 13, 17, 19, 23, 29}));
    auto l = primes_up_to(25);  // 25 = 5²: p·p == n debe tacharse
    CHECK_EQ(l.size(), 9u);
    CHECK_EQ(l.back(), 23u);
    l = primes_up_to(29);       // n primo: se incluye
    CHECK_EQ(l.size(), 10u);
    CHECK_EQ(l.back(), 29u);
}

TEST(primos_vs_division) {
    // Cada n <= 300 (pares, impares, cuadrados de primos) y n = 10^5, contra división de prueba.
    const u64 lim = 100000;
    std::vector<char> es_p(lim + 1);
    for (u64 i = 0; i <= lim; ++i) es_p[i] = primo_lento(i);
    for (u64 n = 0; n <= 300; ++n) igual_a_oraculo(primes_up_to(n), es_p, 0, n + 1);
    auto l = primes_up_to(lim);
    igual_a_oraculo(l, es_p, 0, lim + 1);
    CHECK_EQ(l.size(), 9592u);
}

TEST(pi_de_un_millon) {
    // π(10^6) = 78 498 (L14 §5); el último es 999 983.
    huella(primes_up_to(1000000), 78498, 2, 999983, 37550402023ULL);
}

// ---------- segmented_primes ----------

TEST(ventana_vacia) {
    // a >= b: lista vacía sin mirar las precondiciones (b puede ser enorme).
    const u64 casos[][2] = {{0, 0}, {5, 5}, {130, 100}, {U64_MAX, U64_MAX}, {U64_MAX, 0}, {T40, 2}};
    for (auto& c : casos) CHECK(segmented_primes(c[0], c[1]).empty());
}

TEST(ventanas_chicas) {
    // Todas las [a, b) con 0 <= a <= b <= 120, incluidas las que empiezan en 0, 1 y 2:
    // el 0 y el 1 no son primos, y sin el max con p² el primo p se tacha a sí mismo.
    const u64 lim = 100000;
    auto es_p = criba_ingenua(lim);
    for (u64 a = 0; a <= 120; ++a)
        for (u64 b = a; b <= 120; ++b) igual_a_oraculo(segmented_primes(a, b), es_p, a, b);
    for (u64 a = 0; a <= 2; ++a) igual_a_oraculo(segmented_primes(a, lim + 1), es_p, a, lim + 1);
}

TEST(ventana_100_130) {
    // El ejemplo de L14 §3.2: el 7 empieza en 105 y el 11 en 121, no en 110.
    CHECK(segmented_primes(100, 130) == (std::vector<u64>{101, 103, 107, 109, 113, 127}));
}

TEST(ventanas_aleatorias) {
    // 300 ventanas al azar en [0, 2·10^6), anchos 0..5000, contra la criba simple.
    const u64 lim = 2000000;
    auto es_p = criba_ingenua(lim);
    algotest::Lcg rng(141);
    for (int q = 0; q < 300; ++q) {
        u64 a = rng.below(lim), b = a + rng.below(5001);
        if (b > lim) b = lim;
        igual_a_oraculo(segmented_primes(a, b), es_p, a, b);
    }
}

TEST(ventana_10_12) {
    // La ventana de L14 §3.1: [10^12, 10^12 + 10^6) sin cribar los 10^12 anteriores.
    const u64 a = 1000000000000ULL;
    huella(segmented_primes(a, a + 1000000), 36249, 1000000000039ULL, 1000000999999ULL, 36249018122131905ULL);
}

TEST(ventana_tope_2_40) {
    // [2^40 − 1000, 2^40): b en el límite de la precondición; 26 primos.
    huella(segmented_primes(T40 - 1000, T40), 26, 1099511626781ULL, 1099511627689ULL, 28587302309106ULL);
}

TEST(ventanas_grandes_vs_division) {
    // 10 ventanas al azar cerca de 2^40 contra la división de prueba por los primos <= 2^20.
    const u64 raiz = u64{1} << 20;
    auto es_p = criba_ingenua(raiz);
    std::vector<u64> primos;
    for (u64 i = 0; i <= raiz; ++i)
        if (es_p[i]) primos.push_back(i);
    algotest::Lcg rng(142);
    for (int q = 0; q < 10; ++q) {
        u64 a = T40 - 1 - rng.below(u64{1} << 24), b = a + rng.below(301);
        if (b > T40) b = T40;
        auto l = segmented_primes(a, b);
        std::size_t j = 0;
        for (u64 x = a; x < b; ++x) {
            if (!primo_por_division(x, primos)) continue;
            CHECK(j < l.size());
            CHECK_EQ(l[j], x);
            ++j;
        }
        CHECK_EQ(l.size(), j);
    }
}

TEST(ventana_ancha) {
    // Ventana de 2^20 números que termina en b = 2^40 (primos base hasta 2^20): la
    // criba segmentada sin cribar los 2^40 anteriores.
    huella(segmented_primes(T40 - (u64{1} << 20), T40), 37798, 1099510579247ULL, 1099511627689ULL,
           41559320701046562ULL);
}

// ---------- mulmod y powmod ----------

TEST(mulmod_cerca_de_2_64) {
    // Productos de casi 128 bits: `a * b % n` en 64 bits da basura. Valores de Python.
    CHECK_EQ(mulmod(U64_MAX, U64_MAX, M64), 3364u);
    CHECK_EQ(mulmod(M64 - 1, M64 - 1, M64), 1u);              // (−1)² = 1
    CHECK_EQ(mulmod(u64{1} << 63, 2, U64_MAX), 1u);           // 2^64 ≡ 1
    CHECK_EQ(mulmod(U64_MAX, U64_MAX, U64_MAX), 0u);
    CHECK_EQ(mulmod(123456789123456789ULL, 987654321987654321ULL, M64), 14759604945044498069ULL);
    CHECK_EQ(mulmod(U64_MAX, U64_MAX - 1, 1000000007), 532600269u);  // a, b >= n
    CHECK_EQ(mulmod((u64{1} << 62) + 1, (u64{1} << 62) + 3, (u64{1} << 63) + 5), 6917529027641081859ULL);
    CHECK_EQ(mulmod(U64_MAX, U64_MAX, 1), 0u);                // n = 1: todo es 0
    CHECK_EQ(mulmod(0, U64_MAX, M64), 0u);
    CHECK_EQ(mulmod(7, 6, 5), 2u);
}

TEST(mulmod_aleatorio) {
    // 2000 ternas al azar (la mitad con n >= 2^63) contra sumar y duplicar.
    algotest::Lcg rng(143);
    for (int q = 0; q < 2000; ++q) {
        u64 a = u64_aleatorio(rng), b = u64_aleatorio(rng), n = u64_aleatorio(rng);
        if (q % 2) n |= u64{1} << 63;
        if (n == 0) n = 1;
        CHECK_EQ(mulmod(a, b, n), mulmod_lento(a, b, n));
    }
}

TEST(powmod_casos_borde) {
    // e = 0 da 1 % n (con n = 1, 0, no 1); a >= n se reduce; 0^0 = 1.
    CHECK_EQ(powmod(5, 0, 1), 0u);
    CHECK_EQ(powmod(0, 0, 1), 0u);
    CHECK_EQ(powmod(U64_MAX, U64_MAX, 1), 0u);
    CHECK_EQ(powmod(5, 1, 1), 0u);
    CHECK_EQ(powmod(0, 0, 7), 1u);
    CHECK_EQ(powmod(10, 0, U64_MAX), 1u);
    CHECK_EQ(powmod(0, 5, 7), 0u);
    CHECK_EQ(powmod(U64_MAX, 1, M64), 58u);
    CHECK_EQ(powmod(3, 13, 7), 3u);                           // la tabla de L14 §4.7
}

TEST(powmod_constantes) {
    // Exponentes y módulos de 64 bits (valores de pow(a, e, n) de Python) y Fermat.
    CHECK_EQ(powmod(2, 64, U64_MAX), 1u);
    CHECK_EQ(powmod(3, 1000000000000000000ULL, M64), 4014180641660839766ULL);
    CHECK_EQ(powmod(U64_MAX, U64_MAX, M64), 4959809447704153900ULL);
    CHECK_EQ(powmod(U64_MAX - 2, M64 - 2, M64), 14164464199455548517ULL);
    CHECK_EQ(powmod(10, U64_MAX, P61), 1000000000000000ULL);
    CHECK_EQ(powmod(2, 1023, 2047), 1u);                      // L14 §4.5: 2 miente
    CHECK_EQ(powmod(3, 1023, 2047), 1565u);
    CHECK_EQ(powmod(2, 35, 561), 263u);                       // L14 §4.4
    algotest::Lcg rng(144);
    for (int q = 0; q < 300; ++q) {
        u64 a = 1 + u64_aleatorio(rng) % (M64 - 1);
        CHECK_EQ(powmod(a, M64 - 1, M64), 1u);                // Fermat
        CHECK_EQ(powmod(a, P61 - 1, P61), a % P61 ? 1u : 0u);
        u64 e1 = u64_aleatorio(rng) >> 2, e2 = u64_aleatorio(rng) >> 2, n = u64_aleatorio(rng) | 1;
        CHECK_EQ(powmod(a, e1 + e2, n), mulmod_lento(powmod(a, e1, n), powmod(a, e2, n), n));
    }
}

// ---------- is_prime_u64 ----------

TEST(is_prime_chicos) {
    // 0 y 1 no son primos, 2 sí; todo n <= 10^5 contra la criba simple.
    CHECK(!is_prime_u64(0));
    CHECK(!is_prime_u64(1));
    CHECK(is_prime_u64(2));
    CHECK(is_prime_u64(3));
    CHECK(!is_prime_u64(4));
    const u64 lim = 100000;
    auto es_p = criba_ingenua(lim);
    for (u64 n = 0; n <= lim; ++n) CHECK_EQ(is_prime_u64(n), es_p[n] != 0);
}

TEST(carmichael) {
    // Pasan Fermat con base 2 (2^(n−1) ≡ 1), pero Miller–Rabin los delata.
    for (u64 n : {561, 1105, 1729, 2465, 2821, 6601, 8911}) {
        CHECK_EQ(powmod(2, n - 1, n), 1u);
        CHECK(!is_prime_u64(n));
    }
}

TEST(pseudoprimos_fuertes_base_2) {
    // Engañan a Miller–Rabin con la base 2 sola: hace falta más de una base.
    for (u64 n : {2047, 3277, 4033, 4681, 8321}) CHECK(!is_prime_u64(n));
}

TEST(pseudoprimos_fuertes_k_bases) {
    // El menor compuesto que engaña a las primeras 2, 3, 4, 5, 6, 8 y 11 bases primas;
    // 3825123056546413051 solo lo delata el 37 (L14 §4.6): no te saltes bases.
    for (u64 n : {1373653ULL, 25326001ULL, 3215031751ULL, 2152302898747ULL, 3474749660383ULL,
                  341550071728321ULL, 3825123056546413051ULL})
        CHECK(!is_prime_u64(n));
}

TEST(primos_grandes) {
    // Primos y compuestos de 64 bits: mulmod de 128 bits obligatorio.
    CHECK(is_prime_u64(P61));
    CHECK(is_prime_u64(M64));
    CHECK(is_prime_u64(U64_MAX - 82));                        // 2^64 − 83
    CHECK(is_prime_u64(P61 + 16));                            // 2^61 + 15
    const u64 p = 4294967291ULL, q = 4294967279ULL;           // 2^32 − 5, 2^32 − 17
    CHECK(is_prime_u64(p));
    CHECK(is_prime_u64(q));
    CHECK(!is_prime_u64(p * q));                              // < 2^64
    CHECK(!is_prime_u64(p * p));
    CHECK(!is_prime_u64(U64_MAX));                            // 3·5·17·257·641·65537·6700417
    for (u64 n = M64 + 1; n != 0; ++n) CHECK(!is_prime_u64(n));  // 2^64 − 58 .. 2^64 − 1
}

// ---------- next_prime ----------

TEST(next_prime_casos) {
    // x <= 2 da 2; x primo se devuelve a sí mismo; arriba de 2^64 − 59 no hay.
    // Antes de cada llamada se exige que is_prime_u64 acierte en [x, r]: así un is_prime_u64
    // roto da FAIL aquí en lugar de dejar a next_prime buscando para siempre.
    const u64 casos[][2] = {{0, 2}, {1, 2}, {2, 2}, {3, 3}, {4, 5}, {14, 17},
                            {u64{1} << 61, P61 + 16},         // 2^61 + 15
                            {M64 - 1, M64}, {U64_MAX - 81, M64}, {M64, M64}};
    for (auto& c : casos) {
        exige_primo(c[1]);
        for (u64 y = c[0]; y < c[1]; ++y)
            if (is_prime_u64(y))
                algotest::fail(__FILE__, __LINE__, "arregla primero is_prime_u64: un compuesto pasó por primo");
        auto r = next_prime(c[0]);
        CHECK(r.has_value());
        CHECK_EQ(*r, c[1]);
    }
    CHECK(!next_prime(M64 + 1).has_value());
    CHECK(!next_prime(U64_MAX).has_value());                  // x += 2 daría la vuelta
}

TEST(next_prime_vs_criba) {
    // Todo x <= 10^4 contra la criba simple.
    auto es_p = criba_ingenua(10100);
    for (u64 x = 0; x <= 10000; ++x) {
        u64 esperado = x;
        while (!es_p[esperado]) ++esperado;
        auto r = next_prime(x);
        CHECK(r.has_value());
        CHECK_EQ(*r, esperado);
    }
}

TEST(next_prime_aleatorio) {
    // x al azar (de 64 bits y junto al tope): r primo, r >= x y ningún primo en [x, r).
    // Primero, is_prime_u64 debe reconocer primos de 64 bits: si no, next_prime no termina.
    exige_primo(M64);
    exige_primo(P61);
    exige_primo(U64_MAX - 82);
    algotest::Lcg rng(145);
    for (int q = 0; q < 200; ++q) {
        u64 x = q % 2 ? u64_aleatorio(rng) : M64 - rng.below(1000000);
        auto r = next_prime(x);
        CHECK(r.has_value());
        CHECK(*r >= x);
        CHECK(is_prime_u64(*r));
        CHECK(*r - x <= 2000);  // el mayor hueco bajo 2^64 es 1550
        for (u64 y = x; y < *r; ++y) CHECK(!is_prime_u64(y));
    }
}
