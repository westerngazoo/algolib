#include <algolib/lab14/primes.h>

#include "algotest.h"

#include <inttypes.h>
#include <stdlib.h>

/* CHECK_EQ compara e imprime como long long: un uint64_t >= 2^63 se vería negativo
 * en el mensaje. Este imprime los dos lados como uint64_t. */
#define CHECK_EQ_U64(a, b)                                                   \
    do {                                                                     \
        uint64_t va_ = (a), vb_ = (b);                                       \
        if (va_ != vb_) {                                                    \
            char m_[300];                                                    \
            snprintf(m_, sizeof m_, "CHECK_EQ_U64(%s, %s)  →  %" PRIu64 " != %" PRIu64, #a, #b, va_, vb_); \
            algotest_fail(__FILE__, __LINE__, m_);                           \
        }                                                                    \
    } while (0)

#define U64_MAX UINT64_MAX
#define M64 (UINT64_MAX - 58)              /* 2^64 − 59, el mayor primo de 64 bits */
#define P61 ((UINT64_C(1) << 61) - 1)      /* primo de Mersenne 2^61 − 1 */
#define T40 (UINT64_C(1) << 40)

/* ---------- oráculos (independientes de tu código) ---------- */

/* División de prueba, O(√n). */
static bool primo_lento(uint64_t n) {
    if (n < 2) return false;
    for (uint64_t d = 2; d * d <= n; d++)
        if (n % d == 0) return false;
    return true;
}

/* Criba de un byte por número: es_p[i] para 0 <= i <= lim. */
static bool *criba_ingenua(uint64_t lim) {
    bool *es_p = malloc((size_t)(lim + 1) * sizeof *es_p);
    CHECK(es_p != NULL);
    for (uint64_t i = 0; i <= lim; i++) es_p[i] = i >= 2;
    for (uint64_t p = 2; p * p <= lim; p++)
        if (es_p[p])
            for (uint64_t m = p * p; m <= lim; m += p) es_p[m] = false;
    return es_p;
}

/* División de prueba por una lista de primos (que llegue al menos hasta √n). */
static bool primo_por_division(uint64_t n, const uint64_t *primos, size_t k) {
    if (n < 2) return false;
    for (size_t i = 0; i < k && primos[i] * primos[i] <= n; i++)
        if (n % primos[i] == 0) return false;
    return true;
}

/* Antes de llamar a next_prime con x grande: si is_prime_u64 dice que r no es primo, el
 * ciclo de next_prime no se detiene en r y probaría ~2^64 candidatos. Mejor fallar ya. */
static void exige_primo(uint64_t r) {
    if (!is_prime_u64(r)) {
        char m[160];
        snprintf(m, sizeof m, "arregla primero is_prime_u64: dice que %" PRIu64 " no es primo", r);
        algotest_fail(__FILE__, __LINE__, m);
    }
}

/* (a·b) mod n sumando y duplicando, sin 128 bits: O(64) sumas. */
static uint64_t sumamod(uint64_t x, uint64_t y, uint64_t n) { /* x, y < n */
    return x >= n - y ? x - (n - y) : x + y;
}
static uint64_t mulmod_lento(uint64_t a, uint64_t b, uint64_t n) {
    uint64_t r = 0;
    a %= n;
    for (; b > 0; b >>= 1) {
        if (b & 1) r = sumamod(r, a, n);
        a = sumamod(a, a, n);
    }
    return r;
}

/* lcg_next da 31 bits; tres llamadas cubren los 64. */
static uint64_t u64_aleatorio(Lcg *r) {
    uint64_t x = lcg_next(r) << 42;
    x ^= lcg_next(r) << 21;
    return x ^ lcg_next(r);
}

typedef struct {
    uint64_t *p;
    size_t k;
} Lista;

/* Contrato de las listas: k == 0 si y solo si p == NULL. */
static Lista hasta(uint64_t n) {
    Lista l = {NULL, 0};
    CHECK(primes_up_to(n, &l.p, &l.k));
    CHECK((l.k == 0) == (l.p == NULL));
    return l;
}

static Lista ventana(uint64_t a, uint64_t b) {
    Lista l = {NULL, 0};
    CHECK(segmented_primes(a, b, &l.p, &l.k));
    CHECK((l.k == 0) == (l.p == NULL));
    return l;
}

/* La lista son exactamente los i en [a, b) con es_p[i], en orden creciente. */
static void igual_a_oraculo(Lista l, const bool *es_p, uint64_t a, uint64_t b) {
    size_t j = 0;
    for (uint64_t i = a; i < b; i++) {
        if (!es_p[i]) continue;
        CHECK(j < l.k);
        CHECK_EQ_U64(l.p[j], i);
        j++;
    }
    CHECK_EQ(l.k, j);
}

/* Creciente, primera, última y suma: una huella de una lista larga. */
static void huella(Lista l, size_t k, uint64_t primero, uint64_t ultimo, uint64_t suma) {
    CHECK_EQ(l.k, k);
    CHECK_EQ_U64(l.p[0], primero);
    CHECK_EQ_U64(l.p[l.k - 1], ultimo);
    uint64_t s = 0;
    for (size_t i = 0; i < l.k; i++) {
        if (i > 0) CHECK(l.p[i - 1] < l.p[i]);
        s += l.p[i];
    }
    CHECK_EQ_U64(s, suma);
}

/* ---------- primes_up_to ---------- */

static void primos_chicos(void) {
    /* n < 2 da la lista vacía con *out = NULL; el 2 entra aunque sea par; n se incluye. */
    static uint64_t basura;
    uint64_t *ps = &basura;
    size_t k = 99;
    CHECK(primes_up_to(0, &ps, &k));
    CHECK(ps == NULL);
    CHECK_EQ(k, 0);
    ps = &basura;
    k = 99;
    CHECK(primes_up_to(1, &ps, &k));
    CHECK(ps == NULL);
    CHECK_EQ(k, 0);

    Lista l = hasta(2);
    CHECK_EQ(l.k, 1);
    CHECK_EQ(l.p[0], 2);
    free(l.p);
    l = hasta(3);
    CHECK_EQ(l.k, 2);
    CHECK_EQ(l.p[0], 2);
    CHECK_EQ(l.p[1], 3);
    free(l.p);

    const uint64_t p30[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29};
    l = hasta(30);
    CHECK_EQ(l.k, 10);
    for (size_t i = 0; i < 10; i++) CHECK_EQ(l.p[i], p30[i]);
    free(l.p);
    l = hasta(25);                               /* 25 = 5²: p·p == n debe tacharse */
    CHECK_EQ(l.k, 9);
    CHECK_EQ(l.p[8], 23);
    free(l.p);
    l = hasta(29);                               /* n primo: se incluye */
    CHECK_EQ(l.k, 10);
    CHECK_EQ(l.p[9], 29);
    free(l.p);
}

static void primos_vs_division(void) {
    /* Cada n <= 300 (pares, impares, cuadrados de primos) y n = 10^5, contra división de prueba. */
    enum { LIM = 100000 };
    bool *es_p = malloc((LIM + 1) * sizeof *es_p);
    CHECK(es_p != NULL);
    for (uint64_t i = 0; i <= LIM; i++) es_p[i] = primo_lento(i);
    for (uint64_t n = 0; n <= 300; n++) {
        Lista l = hasta(n);
        igual_a_oraculo(l, es_p, 0, n + 1);
        free(l.p);
    }
    Lista l = hasta(LIM);
    igual_a_oraculo(l, es_p, 0, LIM + 1);
    CHECK_EQ(l.k, 9592);
    free(l.p);
    free(es_p);
}

static void pi_de_un_millon(void) {
    /* π(10^6) = 78 498 (L14 §5); el último es 999 983. */
    Lista l = hasta(1000000);
    huella(l, 78498, 2, 999983, UINT64_C(37550402023));
    free(l.p);
}

/* ---------- segmented_primes ---------- */

static void ventana_vacia(void) {
    /* a >= b: lista vacía sin mirar las precondiciones (b puede ser enorme). */
    const uint64_t casos[][2] = {{0, 0}, {5, 5}, {130, 100}, {U64_MAX, U64_MAX}, {U64_MAX, 0}, {T40, 2}};
    for (size_t i = 0; i < sizeof casos / sizeof casos[0]; i++) {
        static uint64_t basura;
        uint64_t *ps = &basura;
        size_t k = 99;
        CHECK(segmented_primes(casos[i][0], casos[i][1], &ps, &k));
        CHECK(ps == NULL);
        CHECK_EQ(k, 0);
    }
}

static void ventanas_chicas(void) {
    /* Todas las [a, b) con 0 <= a <= b <= 120, incluidas las que empiezan en 0, 1 y 2:
     * el 0 y el 1 no son primos, y sin el max con p² el primo p se tacha a sí mismo. */
    enum { LIM = 100000 };
    bool *es_p = criba_ingenua(LIM);
    for (uint64_t a = 0; a <= 120; a++)
        for (uint64_t b = a; b <= 120; b++) {
            Lista l = ventana(a, b);
            igual_a_oraculo(l, es_p, a, b);
            free(l.p);
        }
    for (uint64_t a = 0; a <= 2; a++) {
        Lista l = ventana(a, LIM + 1);
        igual_a_oraculo(l, es_p, a, LIM + 1);
        free(l.p);
    }
    free(es_p);
}

static void ventana_100_130(void) {
    /* El ejemplo de L14 §3.2: el 7 empieza en 105 y el 11 en 121, no en 110. */
    const uint64_t esperado[] = {101, 103, 107, 109, 113, 127};
    Lista l = ventana(100, 130);
    CHECK_EQ(l.k, 6);
    for (size_t i = 0; i < 6; i++) CHECK_EQ(l.p[i], esperado[i]);
    free(l.p);
}

static void ventanas_aleatorias(void) {
    /* 300 ventanas al azar en [0, 2·10^6), anchos 0..5000, contra la criba simple. */
    enum { LIM = 2000000 };
    bool *es_p = criba_ingenua(LIM);
    Lcg rng = {141};
    for (int q = 0; q < 300; q++) {
        uint64_t a = lcg_below(&rng, LIM), b = a + lcg_below(&rng, 5001);
        if (b > LIM) b = LIM;
        Lista l = ventana(a, b);
        igual_a_oraculo(l, es_p, a, b);
        free(l.p);
    }
    free(es_p);
}

static void ventana_10_12(void) {
    /* La ventana de L14 §3.1: [10^12, 10^12 + 10^6) sin cribar los 10^12 anteriores. */
    const uint64_t a = UINT64_C(1000000000000);
    Lista l = ventana(a, a + 1000000);
    huella(l, 36249, UINT64_C(1000000000039), UINT64_C(1000000999999), UINT64_C(36249018122131905));
    free(l.p);
}

static void ventana_tope_2_40(void) {
    /* [2^40 − 1000, 2^40): b en el límite de la precondición; 26 primos. */
    Lista l = ventana(T40 - 1000, T40);
    huella(l, 26, UINT64_C(1099511626781), UINT64_C(1099511627689), UINT64_C(28587302309106));
    free(l.p);
}

static void ventanas_grandes_vs_division(void) {
    /* 10 ventanas al azar cerca de 2^40 contra la división de prueba por los primos <= 2^20. */
    enum { RAIZ = 1 << 20 };
    bool *es_p = criba_ingenua(RAIZ);
    uint64_t *primos = malloc(RAIZ * sizeof *primos);
    CHECK(primos != NULL);
    size_t k = 0;
    for (uint64_t i = 0; i <= RAIZ; i++)
        if (es_p[i]) primos[k++] = i;
    free(es_p);
    Lcg rng = {142};
    for (int q = 0; q < 10; q++) {
        uint64_t a = T40 - 1 - lcg_below(&rng, 1u << 24), b = a + lcg_below(&rng, 301);
        if (b > T40) b = T40;
        Lista l = ventana(a, b);
        size_t j = 0;
        for (uint64_t x = a; x < b; x++) {
            if (!primo_por_division(x, primos, k)) continue;
            CHECK(j < l.k);
            CHECK_EQ_U64(l.p[j], x);
            j++;
        }
        CHECK_EQ(l.k, j);
        free(l.p);
    }
    free(primos);
}

static void ventana_ancha(void) {
    /* Ventana de 2^20 números que termina en b = 2^40 (primos base hasta 2^20): la
     * criba segmentada sin cribar los 2^40 anteriores. */
    Lista l = ventana(T40 - (UINT64_C(1) << 20), T40);
    huella(l, 37798, UINT64_C(1099510579247), UINT64_C(1099511627689), UINT64_C(41559320701046562));
    free(l.p);
}

/* ---------- mulmod y powmod ---------- */

static void mulmod_cerca_de_2_64(void) {
    /* Productos de casi 128 bits: `a * b % n` en 64 bits da basura. Valores de Python. */
    CHECK_EQ_U64(mulmod(U64_MAX, U64_MAX, M64), 3364);
    CHECK_EQ_U64(mulmod(M64 - 1, M64 - 1, M64), 1);                /* (−1)² = 1 */
    CHECK_EQ_U64(mulmod(UINT64_C(1) << 63, 2, U64_MAX), 1);        /* 2^64 ≡ 1 */
    CHECK_EQ_U64(mulmod(U64_MAX, U64_MAX, U64_MAX), 0);
    CHECK_EQ_U64(mulmod(UINT64_C(123456789123456789), UINT64_C(987654321987654321), M64),
                 UINT64_C(14759604945044498069));
    CHECK_EQ_U64(mulmod(U64_MAX, U64_MAX - 1, 1000000007), 532600269);  /* a, b >= n */
    CHECK_EQ_U64(mulmod((UINT64_C(1) << 62) + 1, (UINT64_C(1) << 62) + 3, (UINT64_C(1) << 63) + 5),
                 UINT64_C(6917529027641081859));
    CHECK_EQ_U64(mulmod(U64_MAX, U64_MAX, 1), 0);                  /* n = 1: todo es 0 */
    CHECK_EQ_U64(mulmod(0, U64_MAX, M64), 0);
    CHECK_EQ_U64(mulmod(7, 6, 5), 2);
}

static void mulmod_aleatorio(void) {
    /* 2000 ternas al azar (la mitad con n >= 2^63) contra sumar y duplicar. */
    Lcg rng = {143};
    for (int q = 0; q < 2000; q++) {
        uint64_t a = u64_aleatorio(&rng), b = u64_aleatorio(&rng), n = u64_aleatorio(&rng);
        if (q % 2) n |= UINT64_C(1) << 63;
        if (n == 0) n = 1;
        CHECK_EQ_U64(mulmod(a, b, n), mulmod_lento(a, b, n));
    }
}

static void powmod_casos_borde(void) {
    /* e = 0 da 1 % n (con n = 1, 0, no 1); a >= n se reduce; 0^0 = 1. */
    CHECK_EQ_U64(powmod(5, 0, 1), 0);
    CHECK_EQ_U64(powmod(0, 0, 1), 0);
    CHECK_EQ_U64(powmod(U64_MAX, U64_MAX, 1), 0);
    CHECK_EQ_U64(powmod(5, 1, 1), 0);
    CHECK_EQ_U64(powmod(0, 0, 7), 1);
    CHECK_EQ_U64(powmod(10, 0, U64_MAX), 1);
    CHECK_EQ_U64(powmod(0, 5, 7), 0);
    CHECK_EQ_U64(powmod(U64_MAX, 1, M64), 58);
    CHECK_EQ_U64(powmod(3, 13, 7), 3);                             /* la tabla de L14 §4.7 */
}

static void powmod_constantes(void) {
    /* Exponentes y módulos de 64 bits (valores de pow(a, e, n) de Python) y Fermat. */
    CHECK_EQ_U64(powmod(2, 64, U64_MAX), 1);
    CHECK_EQ_U64(powmod(3, UINT64_C(1000000000000000000), M64), UINT64_C(4014180641660839766));
    CHECK_EQ_U64(powmod(U64_MAX, U64_MAX, M64), UINT64_C(4959809447704153900));
    CHECK_EQ_U64(powmod(U64_MAX - 2, M64 - 2, M64), UINT64_C(14164464199455548517));
    CHECK_EQ_U64(powmod(10, U64_MAX, P61), UINT64_C(1000000000000000));
    CHECK_EQ_U64(powmod(2, 1023, 2047), 1);                        /* L14 §4.5: 2 miente */
    CHECK_EQ_U64(powmod(3, 1023, 2047), 1565);
    CHECK_EQ_U64(powmod(2, 35, 561), 263);                         /* L14 §4.4 */
    Lcg rng = {144};
    for (int q = 0; q < 300; q++) {
        uint64_t a = 1 + u64_aleatorio(&rng) % (M64 - 1);
        CHECK_EQ_U64(powmod(a, M64 - 1, M64), 1);                  /* Fermat */
        CHECK_EQ_U64(powmod(a, P61 - 1, P61), a % P61 ? 1 : 0);
        uint64_t e1 = u64_aleatorio(&rng) >> 2, e2 = u64_aleatorio(&rng) >> 2, n = u64_aleatorio(&rng) | 1;
        CHECK_EQ_U64(powmod(a, e1 + e2, n), mulmod_lento(powmod(a, e1, n), powmod(a, e2, n), n));
    }
}

/* ---------- is_prime_u64 ---------- */

static void is_prime_chicos(void) {
    /* 0 y 1 no son primos, 2 sí; todo n <= 10^5 contra la criba simple. */
    CHECK(!is_prime_u64(0));
    CHECK(!is_prime_u64(1));
    CHECK(is_prime_u64(2));
    CHECK(is_prime_u64(3));
    CHECK(!is_prime_u64(4));
    enum { LIM = 100000 };
    bool *es_p = criba_ingenua(LIM);
    for (uint64_t n = 0; n <= LIM; n++) CHECK_EQ(is_prime_u64(n), es_p[n]);
    free(es_p);
}

static void carmichael(void) {
    /* Pasan Fermat con base 2 (2^(n−1) ≡ 1), pero Miller–Rabin los delata. */
    const uint64_t ns[] = {561, 1105, 1729, 2465, 2821, 6601, 8911};
    for (size_t i = 0; i < sizeof ns / sizeof ns[0]; i++) {
        CHECK_EQ_U64(powmod(2, ns[i] - 1, ns[i]), 1);
        CHECK(!is_prime_u64(ns[i]));
    }
}

static void pseudoprimos_fuertes_base_2(void) {
    /* Engañan a Miller–Rabin con la base 2 sola: hace falta más de una base. */
    const uint64_t ns[] = {2047, 3277, 4033, 4681, 8321};
    for (size_t i = 0; i < sizeof ns / sizeof ns[0]; i++) CHECK(!is_prime_u64(ns[i]));
}

static void pseudoprimos_fuertes_k_bases(void) {
    /* El menor compuesto que engaña a las primeras 2, 3, 4, 5, 6, 8 y 11 bases primas;
     * 3825123056546413051 solo lo delata el 37 (L14 §4.6): no te saltes bases. */
    const uint64_t ns[] = {UINT64_C(1373653), UINT64_C(25326001), UINT64_C(3215031751),
                           UINT64_C(2152302898747), UINT64_C(3474749660383),
                           UINT64_C(341550071728321), UINT64_C(3825123056546413051)};
    for (size_t i = 0; i < sizeof ns / sizeof ns[0]; i++) CHECK(!is_prime_u64(ns[i]));
}

static void primos_grandes(void) {
    /* Primos y compuestos de 64 bits: mulmod de 128 bits obligatorio. */
    CHECK(is_prime_u64(P61));
    CHECK(is_prime_u64(M64));
    CHECK(is_prime_u64(U64_MAX - 82));                             /* 2^64 − 83 */
    CHECK(is_prime_u64(P61 + 16));                                 /* 2^61 + 15 */
    const uint64_t p = UINT64_C(4294967291), q = UINT64_C(4294967279);  /* 2^32 − 5, 2^32 − 17 */
    CHECK(is_prime_u64(p));
    CHECK(is_prime_u64(q));
    CHECK(!is_prime_u64(p * q));                                   /* < 2^64 */
    CHECK(!is_prime_u64(p * p));
    CHECK(!is_prime_u64(U64_MAX));                                 /* 3·5·17·257·641·65537·6700417 */
    for (uint64_t n = M64 + 1; n != 0; n++) CHECK(!is_prime_u64(n));  /* 2^64 − 58 .. 2^64 − 1 */
}

/* ---------- next_prime ---------- */

static void next_prime_casos(void) {
    /* x <= 2 da 2; x primo se devuelve a sí mismo; arriba de 2^64 − 59 no hay y *out no cambia.
     * Antes de cada llamada se exige que is_prime_u64 acierte en [x, r]: así un is_prime_u64
     * roto da FAIL aquí en lugar de dejar a next_prime buscando para siempre. */
    const uint64_t casos[][2] = {{0, 2}, {1, 2}, {2, 2}, {3, 3}, {4, 5}, {14, 17},
                                 {UINT64_C(1) << 61, P61 + 16},     /* 2^61 + 15 */
                                 {M64 - 1, M64}, {U64_MAX - 81, M64}, {M64, M64}};
    for (size_t i = 0; i < sizeof casos / sizeof casos[0]; i++) {
        uint64_t r = 0;
        exige_primo(casos[i][1]);
        for (uint64_t y = casos[i][0]; y < casos[i][1]; y++)
            if (is_prime_u64(y)) algotest_fail(__FILE__, __LINE__, "arregla primero is_prime_u64: un compuesto pasó por primo");
        CHECK(next_prime(casos[i][0], &r));
        CHECK_EQ_U64(r, casos[i][1]);
    }
    uint64_t r = 12345;
    CHECK(!next_prime(M64 + 1, &r));
    CHECK(!next_prime(U64_MAX, &r));                               /* x += 2 daría la vuelta */
    CHECK_EQ(r, 12345);
}

static void next_prime_vs_criba(void) {
    /* Todo x <= 10^4 contra la criba simple. */
    enum { LIM = 10100 };
    bool *es_p = criba_ingenua(LIM);
    for (uint64_t x = 0; x <= 10000; x++) {
        uint64_t esperado = x, r = 0;
        while (!es_p[esperado]) esperado++;
        CHECK(next_prime(x, &r));
        CHECK_EQ(r, esperado);
    }
    free(es_p);
}

static void next_prime_aleatorio(void) {
    /* x al azar (de 64 bits y junto al tope): r primo, r >= x y ningún primo en [x, r).
     * Primero, is_prime_u64 debe reconocer primos de 64 bits: si no, next_prime no termina. */
    exige_primo(M64);
    exige_primo(P61);
    exige_primo(U64_MAX - 82);
    Lcg rng = {145};
    for (int q = 0; q < 200; q++) {
        uint64_t x = q % 2 ? u64_aleatorio(&rng) : M64 - lcg_below(&rng, 1000000), r = 0;
        CHECK(next_prime(x, &r));
        CHECK(r >= x);
        CHECK(is_prime_u64(r));
        CHECK(r - x <= 2000);                                      /* el mayor hueco bajo 2^64 es 1550 */
        for (uint64_t y = x; y < r; y++) CHECK(!is_prime_u64(y));
    }
}

int main(void) {
    return algotest_run("lab14", (AlgoTest[]){
        T(primos_chicos), T(primos_vs_division), T(pi_de_un_millon),
        T(ventana_vacia), T(ventanas_chicas), T(ventana_100_130), T(ventanas_aleatorias),
        T(ventana_10_12), T(ventana_tope_2_40), T(ventanas_grandes_vs_division), T(ventana_ancha),
        T(mulmod_cerca_de_2_64), T(mulmod_aleatorio), T(powmod_casos_borde), T(powmod_constantes),
        T(is_prime_chicos), T(carmichael), T(pseudoprimos_fuertes_base_2), T(pseudoprimos_fuertes_k_bases),
        T(primos_grandes), T(next_prime_casos), T(next_prime_vs_criba), T(next_prime_aleatorio), {0}});
}
