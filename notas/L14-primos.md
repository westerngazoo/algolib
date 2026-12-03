# Lección 14 — Números primos: cribas y Miller–Rabin

> **Prerrequisitos:** Lección 0 (§2.3 los primos son infinitos, §3.6 todo $n\ge2$ es producto de primos, §4.4 desbordamiento), Lección 3 (§7 localidad y caché) y Lección 4 (§4.2 hashing universal con un primo $p$).
>
> **Cómo estudiar esta lección:** haz a mano cada ejemplo con números chicos antes de leer la demostración. Para las potencias módulo $n$, usa `pow(a, e, n)` de Python como calculadora: es exactamente el `powmod` del lab.
>
> **Lab asociado:** `lab14`: `primes_up_to`, `segmented_primes`, `mulmod`, `powmod`, `is_prime_u64` y `next_prime` (C, C++ y Rust).

## Objetivos de aprendizaje

Al terminar esta lección deberías poder:
1. Implementar la **criba de Eratóstenes** con un bit por impar y demostrar su corrección con un invariante.
2. Explicar por qué la criba cuesta $O(n\log\log n)$.
3. Implementar la **criba segmentada** y demostrar dónde empieza a tachar cada primo en un segmento.
4. Demostrar el lema "$x^2\equiv1\pmod p\Rightarrow x\equiv\pm1$" y, con él, la prueba de **Miller–Rabin**.
5. Escribir `mulmod` y `powmod` de 64 bits **sin desbordamiento** en C, C++ y Rust.
6. Decir qué cambiaría si la **hipótesis de Riemann** es cierta, y qué no.

## Mapa de la lección

![Mapa de la lección 14](diagramas/mapa-l14.svg)

---

## 1. Motivación

En L04 §4.2, el hashing universal necesita un primo $p$ mayor que toda clave, y el problem set usa $p=2^{61}-1$. Nunca dijimos **de dónde sale** ese primo. Si mañana necesitas otro primo de 61 bits, ¿cómo lo encuentras?

Hay dos problemas distintos:

- **Listar** todos los primos $\le n$. Sirve cuando $n$ cabe en memoria ($n\approx10^9$). Lo resuelve una **criba** (§2 y §3).
- **Decidir** si **un** número grande $n$ es primo. Con $n\approx2^{61}$ no se puede listar nada antes. Lo resuelve una **prueba de primalidad** (§4).

Con la prueba, buscar un primo es fácil: probar $x, x+1, x+2,\dots$ hasta acertar (§5).

---

## 2. La criba de Eratóstenes

### 2.1 Ejemplo con $n=30$

Escribo los números de 2 a 30. Tomo el primer número sin tachar, 2: es primo. Tacho sus múltiplos **desde $2^2=4$**. El siguiente sin tachar es 3: tacho desde $3^2=9$. Luego 5: tacho desde $5^2=25$. El siguiente sin tachar es 7, y $7^2=49>30$: me detengo.

| primo $p$ | tacha (desde $p^2$, de $p$ en $p$) | tachados **nuevos** |
|---|---|---|
| 2 | 4, 6, 8, …, 30 | los 14 pares |
| 3 | 9, 12, 15, 18, 21, 24, 27, 30 | 9, 15, 21, 27 |
| 5 | 25, 30 | 25 |

Quedan sin tachar: 2, 3, 5, 7, 11, 13, 17, 19, 23, 29. Son los 10 primos $\le30$.

Dos preguntas que hay que responder: ¿por qué basta llegar a $\sqrt{30}\approx5.5$? ¿Y por qué se puede empezar en $p^2$?

### 2.2 El algoritmo

```
criba(n):
    compuesto[0..n] ← falso
    para p = 2, 3, … mientras p·p ≤ n:
        si no compuesto[p]:
            para m = p², p² + p, p² + 2p, … mientras m ≤ n:
                compuesto[m] ← verdadero
    devolver los i en [2, n] con compuesto[i] = falso
```

### 2.3 Dos hechos

> **Hecho A.** Si $m\ge2$ es compuesto, tiene un factor primo $q\le\sqrt m$.

*Con números:* $91=7\cdot13$ y $\sqrt{91}\approx9.5$; el factor 7 cumple $7\le9.5$.

**Paso 1. Parto $m$ en dos.** Como $m$ es compuesto, $m=a\cdot b$ con $a$ y $b$ entre 2 y $m-1$. Los ordeno para que $a\le b$:
$$m=a\cdot b,\qquad 2\le a\le b$$

**Paso 2. Cambio $b$ por $a$, que es menor o igual.** Como $a>0$, multiplicar por $a$ no voltea la desigualdad:
$$a\cdot a\le a\cdot b=m$$

**Paso 3. Saco raíz.** Los dos lados son positivos y la raíz es creciente:
$$a\le\sqrt m$$

**Paso 4. Tomo un primo de $a$.** Por L00 §3.6, $a\ge2$ es producto de primos; sea $q$ uno de ellos. $q$ divide a $a$, y $a$ divide a $m$, así que $q$ divide a $m$, y además:
$$q\le a\le\sqrt m\qquad\blacksquare$$

> **Hecho B.** Si $p$ es primo y $2\le k<p$, entonces $kp$ tiene un factor primo $q<p$.

*Con números:* con $p=5$, los múltiplos $10, 15, 20$ tienen los factores $2, 3, 2$, todos menores que 5.

**Paso 1. Tomo un primo de $k$.** $k\ge2$, así que por L00 §3.6 tiene un factor primo $q$. Un divisor no pasa del número:
$$q\le k<p$$

**Paso 2. $q$ también divide a $kp$**, porque divide a $k$. $\blacksquare$

### 2.4 Corrección

> **Teorema 1.** Al terminar, `compuesto[i]` es falso exactamente para los primos $i\in[2,n]$.

*Demostración.* El invariante, al comenzar la vuelta de $p$:
$$\boxed{\begin{aligned}&\text{(I1) ningún primo está tachado;}\\&\text{(I2) todo compuesto}\le n\text{ con un factor primo}<p\text{ está tachado.}\end{aligned}}$$

**Paso 1. Inicio ($p=2$).** No hay nada tachado: (I1) vale. No hay primos menores que 2: (I2) no pide nada.

**Paso 2. Si $p$ está sin tachar, es primo.** Si fuera compuesto, por el hecho A tendría un factor primo $q\le\sqrt p<p$, y por (I2) estaría tachado. No lo está, así que es primo.

**Paso 3. La vuelta conserva (I1).** Solo tacha $m=jp$ con $j\ge p\ge2$: números con el divisor $p$, distinto de 1 y de $m$. Son compuestos.

**Paso 4. La vuelta deja (I2) listo para $p+1$.** Hay que ver los compuestos $m=kp$ con el **nuevo** factor $p$ (si $p$ no era primo, no hay factor nuevo y no hay nada que hacer).

- Si $k\ge p$: $m\ge p^2$, y esta vuelta lo tacha.
- Si $k<p$ ($k\ge2$, porque $m\ne p$): por el hecho B, $m$ tiene un factor primo $q<p$, y por (I2) ya estaba tachado.

Por eso se puede empezar en $p^2$.

**Paso 5. Salida.** El ciclo para con el primer $p$ tal que $p^2>n$, es decir, $p>\sqrt n$. Sea $m\le n$ compuesto. Por el hecho A tiene un factor primo $q\le\sqrt m\le\sqrt n<p$, y por (I2) está tachado. Junto con (I1): sin tachar quedan exactamente los primos.

**Paso 6. Compruebo con $n=30$.** El ciclo para en $p=6$ ($36>30$). El compuesto 25 tiene el factor $5<6$ y quedó tachado en la vuelta de 5; el 21 tiene el factor $3$ y quedó tachado en la vuelta de 3 ✓. $\blacksquare$

### 2.5 Costo

El primo $p$ tacha a lo más $n/p$ números. Sumando sobre los primos que hacen vuelta:
$$\text{tachaduras}\le\sum_{p\le\sqrt n}\frac np=n\sum_{p\le\sqrt n}\frac1p.$$

La suma de los inversos de los primos crece **muy** despacio. El **teorema de Mertens** (1874) dice, sin demostrarlo aquí:
$$\sum_{p\le x}\frac1p=\ln\ln x+M+o(1),\qquad M\approx0.2615.$$

Con $x=\sqrt n$, $\ln\ln\sqrt n=\ln\ln n-\ln2$. Entonces la criba cuesta $O(n\log\log n)$. *Con números:* para $n=10^6$, la suma sobre $p\le1000$ vale $2.198$ y la fórmula da $\ln\ln1000+0.2615\approx2.194$. La criba hace $2\,122\,048$ tachaduras: unas $2.1\,n$. En la práctica, $\log\log n$ es una constante: $\ln\ln10^9\approx3.03$.

### 2.6 Memoria: un bit por impar

El 2 es el único primo par. Guardo solo los impares $1, 3, 5,\dots$: el impar $i$ va en la posición $i/2$ (división entera). Y cada posición es **un bit**, no un byte: 64 posiciones por palabra `uint64_t`. Para $n=10^9$, un `bool` por número ocupa 1 GB; un bit por impar, $10^9/2/8$ bytes $=62.5$ MB.

Con solo impares, el primo $p$ tacha $p^2, p^2+2p, p^2+4p,\dots$: los múltiplos pares ya no existen en el arreglo.

---

## 3. La criba segmentada

### 3.1 La idea

¿Y si quiero los primos en $[10^{12}, 10^{12}+10^6)$? La criba de §2 necesitaría $10^{12}$ bits. Pero el hecho A dice que, para tachar los compuestos $<b$, **solo hacen falta los primos $\le\sqrt b$**. Entonces:

1. Criba normal hasta $\sqrt b$: son los **primos base**.
2. Un arreglo solo para la ventana $[a,b)$. Cada primo base tacha sus múltiplos **dentro** de la ventana.

Memoria: $O(\sqrt b+(b-a))$. Para la ventana de arriba: una criba de $10^6$ números, que da $78\,498$ primos base, y $10^6$ posiciones, en lugar de $10^{12}$. **Esta es la respuesta a "encontrar primos sin calcular todos los anteriores".**

Para listar todos los primos $<n$ también conviene: se recorre $[0,n)$ en segmentos del tamaño de la caché (L03 §7). Un segmento de 32 KiB, el tamaño típico de la caché L1 de datos, con un bit por impar cubre $32\cdot1024\cdot8\cdot2=524\,288$ números. Todas las tachaduras de un segmento caen en caché, en lugar de saltar por un arreglo de cientos de MB.

### 3.2 ¿Dónde empieza a tachar $p$?

Ejemplo: ventana $[100,130)$. Los primos base son los $\le\sqrt{129}\approx11.4$: 2, 3, 5, 7, 11.

- $p=7$: el primer múltiplo de 7 que es $\ge100$ es $7\cdot15=105$. Y $49<105$. Empieza en 105.
- $p=11$: el primer múltiplo de 11 que es $\ge100$ es $11\cdot10=110$. Pero $11^2=121$, y 110 ya lo tachan el 2 y el 5. Empieza en 121.

> **Lema 2.** El primer número que $p$ debe tachar en $[a,b)$ es $\max\big(p^2,\ \lceil a/p\rceil\cdot p\big)$.

**Paso 1. Lo que pido.** Busco el menor $m$ que cumpla tres cosas: $m$ es múltiplo de $p$, $m\ge a$ (está en la ventana) y $m\ge p^2$ (por el paso 4 del Teorema 1, antes de $p^2$ no hace falta tachar; y $p$ mismo **no** debe tacharse, porque es primo).

**Paso 2. Escribo los múltiplos.** Los múltiplos de $p$ son $jp$ con $j$ entero. Traduzco las dos condiciones a $j$:
$$jp\ge a\iff j\ge\frac ap\qquad\qquad jp\ge p^2\iff j\ge p$$
Dividir entre $p>0$ no voltea las desigualdades.

**Paso 3. Paso a enteros.** $j$ es entero, y el menor entero $\ge a/p$ es, por definición, $\lceil a/p\rceil$ (L00 §6.1):
$$j\ge\lceil a/p\rceil\quad\text{y}\quad j\ge p$$

**Paso 4. Junto las dos.** Un $j$ que es mayor o igual que dos números es mayor o igual que el mayor de ellos. El menor $j$ posible es:
$$j=\max\big(p,\ \lceil a/p\rceil\big)$$

**Paso 5. Multiplico por $p>0$**, que conserva el orden y entra al $\max$:
$$m=\max\big(p^2,\ \lceil a/p\rceil\cdot p\big)\qquad\blacksquare$$

**Paso 6. Compruebo.** $p=7$, $a=100$: $\lceil100/7\rceil=\lceil14.3\rceil=15$, $\max(49,105)=105$ ✓. $p=11$: $\lceil100/11\rceil=10$, $\max(121,110)=121$ ✓.

### 3.3 El programa

El programa saca los primos base con la criba de §2 y luego tacha la ventana de §3.2. (Usa un `bool` por número para que se lea fácil; el lab usa bits.)

::: {.tabs}
```c
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

/* compuesto[i] = 1 si i quedó tachado; criba de 0..n */
static void criba(uint64_t n, unsigned char *compuesto) {
    memset(compuesto, 0, n + 1);
    for (uint64_t p = 2; p * p <= n; p++)
        if (!compuesto[p])
            for (uint64_t m = p * p; m <= n; m += p) compuesto[m] = 1;
}

int main(void) {
    const uint64_t a = 100, b = 130;
    uint64_t raiz = 0;
    while ((raiz + 1) * (raiz + 1) < b) raiz++;   /* piso de la raíz de b - 1 */
    unsigned char base[64], seg[30] = {0};        /* seg[i] es el número a + i */
    criba(raiz, base);
    printf("ventana [%" PRIu64 ", %" PRIu64 "), primos base <= %" PRIu64 ":\n", a, b, raiz);
    for (uint64_t p = 2; p <= raiz; p++) {
        if (base[p]) continue;
        uint64_t primero = (a / p + (a % p != 0)) * p;   /* techo(a/p)·p */
        if (primero < p * p) primero = p * p;
        printf("  p = %" PRIu64 ": empieza en %" PRIu64 "\n", p, primero);
        for (uint64_t m = primero; m < b; m += p) seg[m - a] = 1;
    }
    printf("primos en [%" PRIu64 ", %" PRIu64 "):", a, b);
    for (uint64_t i = 0; i < b - a; i++) if (!seg[i] && a + i >= 2) printf(" %" PRIu64, a + i);
    printf("\n");
    return 0;
}
```

```cpp
#include <cstdint>
#include <iostream>
#include <vector>

using u64 = std::uint64_t;

// compuesto[i] = true si i quedó tachado; criba de 0..n
std::vector<bool> criba(u64 n) {
    std::vector<bool> compuesto(n + 1, false);
    for (u64 p = 2; p * p <= n; ++p)
        if (!compuesto[p])
            for (u64 m = p * p; m <= n; m += p) compuesto[m] = true;
    return compuesto;
}

int main() {
    const u64 a = 100, b = 130;
    u64 raiz = 0;
    while ((raiz + 1) * (raiz + 1) < b) ++raiz;   // piso de la raíz de b - 1
    auto base = criba(raiz);
    std::vector<bool> seg(b - a, false);           // seg[i] es el número a + i
    std::cout << "ventana [" << a << ", " << b << "), primos base <= " << raiz << ":\n";
    for (u64 p = 2; p <= raiz; ++p) {
        if (base[p]) continue;
        u64 primero = (a / p + (a % p != 0)) * p;   // techo(a/p)·p
        if (primero < p * p) primero = p * p;
        std::cout << "  p = " << p << ": empieza en " << primero << '\n';
        for (u64 m = primero; m < b; m += p) seg[m - a] = true;
    }
    std::cout << "primos en [" << a << ", " << b << "):";
    for (u64 i = 0; i < b - a; ++i) if (!seg[i] && a + i >= 2) std::cout << ' ' << a + i;
    std::cout << '\n';
}
```

```rust
// compuesto[i] = true si i quedó tachado; criba de 0..n
fn criba(n: u64) -> Vec<bool> {
    let mut compuesto = vec![false; (n + 1) as usize];
    let mut p = 2;
    while p * p <= n {
        if !compuesto[p as usize] {
            let mut m = p * p;
            while m <= n { compuesto[m as usize] = true; m += p; }
        }
        p += 1;
    }
    compuesto
}

fn main() {
    let (a, b) = (100u64, 130u64);
    let mut raiz = 0u64;
    while (raiz + 1) * (raiz + 1) < b { raiz += 1; } // piso de la raíz de b - 1
    let base = criba(raiz);
    let mut seg = vec![false; (b - a) as usize]; // seg[i] es el número a + i
    println!("ventana [{a}, {b}), primos base <= {raiz}:");
    for p in 2..=raiz {
        if base[p as usize] { continue; }
        let primero = (a.div_ceil(p) * p).max(p * p); // max(techo(a/p)·p, p²)
        println!("  p = {p}: empieza en {primero}");
        let mut m = primero;
        while m < b { seg[(m - a) as usize] = true; m += p; }
    }
    print!("primos en [{a}, {b}):");
    for i in 0..b - a { if !seg[i as usize] && a + i >= 2 { print!(" {}", a + i); } }
    println!();
}
```
:::

```{.text .salida}
ventana [100, 130), primos base <= 11:
  p = 2: empieza en 100
  p = 3: empieza en 102
  p = 5: empieza en 100
  p = 7: empieza en 105
  p = 11: empieza en 121
primos en [100, 130): 101 103 107 109 113 127
```

---

## 4. Primalidad sin criba

### 4.1 División de prueba

Por el hecho A, basta probar los divisores $d=2,3,\dots,\lfloor\sqrt n\rfloor$: $O(\sqrt n)$ divisiones. Para $n\approx2^{61}$ son $\sqrt{2^{61}}\approx1.5\cdot10^9$ divisiones de 64 bits: segundos **por número**. Y el tamaño de la entrada es $\lg n=61$ bits, así que $\sqrt n=2^{\lg n/2}$ es **exponencial** en el tamaño. Necesitamos algo polinomial en $\lg n$.

### 4.2 Aritmética modular y el pequeño teorema de Fermat

Escribo $a\equiv b\pmod n$ cuando $n$ divide a $a-b$; en código, `a % n == b % n`. Las sumas y los productos se pueden reducir módulo $n$ en cualquier momento sin cambiar el resultado. Y $-1\equiv n-1$.

> **Teorema 3 (pequeño teorema de Fermat).** Si $p$ es primo y $p$ no divide a $a$, entonces $a^{p-1}\equiv1\pmod p$.

*Con números:* $p=7$, $a=3$: $3^6=729=7\cdot104+1$ ✓. *Idea de la prueba* (CLRS cap. 31): con $p=7$ y $a=3$, los productos $3\cdot1,\dots,3\cdot6$ módulo 7 dan $3,6,2,5,1,4$, los mismos $1,\dots,6$ **reordenados**; multiplicándolos todos, $3^6\cdot6!\equiv6!$, y al cancelar $6!$ queda $3^6\equiv1$.

**La prueba de Fermat:** elijo $a$; si $a^{n-1}\not\equiv1\pmod n$, entonces $n$ es compuesto, seguro. Si da 1, $n$ "probablemente" es primo.

### 4.3 Los números de Carmichael

La prueba de Fermat tiene un agujero que ninguna base tapa. $561=3\cdot11\cdot17$ es compuesto, pero cumple $a^{560}\equiv1\pmod{561}$ para **todo** $a$ que no comparte factores con 561 (un programa lo comprueba para los 320 valores). Se llama **número de Carmichael** (el ej. 4 del problem set explica por qué). Hay infinitos números de Carmichael (Alford, Granville y Pomerance, 1994).

### 4.4 El lema que lo arregla

> **Lema 4.** Si $p$ es primo y $x^2\equiv1\pmod p$, entonces $x\equiv1$ o $x\equiv-1\pmod p$.

*Con números:* módulo 13, los $x$ entre 0 y 12 con $x^2\equiv1$ son solo $1$ y $12\equiv-1$ ✓. Módulo 8, que no es primo, son $1,3,5,7$: $3^2=9\equiv1$, pero $3\not\equiv\pm1$. El lema **necesita** que $p$ sea primo.

**Paso 1. Traduzco la congruencia.** $x^2\equiv1$ significa que $p$ divide a $x^2-1$:
$$p\mid x^2-1$$

**Paso 2. Factorizo** con la diferencia de cuadrados, $x^2-1=(x-1)(x+1)$:
$$p\mid(x-1)(x+1)$$

**Paso 3. Uso que $p$ es primo.** El **lema de Euclides** dice: si un primo divide un producto, divide a uno de los factores (se demuestra con el algoritmo de Euclides; CLRS cap. 31). Entonces:
$$p\mid x-1\quad\text{o}\quad p\mid x+1$$
Aquí se usa que $p$ es primo: $8$ divide a $(3-1)(3+1)=8$ sin dividir a $2$ ni a $4$.

**Paso 4. Traduzco de vuelta.** $p\mid x-1$ es $x\equiv1$; $p\mid x+1$ es $x\equiv-1$. $\blacksquare$

**La consecuencia:** si encuentro un $x$ con $x^2\equiv1\pmod n$ pero $x\not\equiv\pm1$, entonces $n$ **no** es primo. Con 561 y $a=2$: $560=2^4\cdot35$, y elevando al cuadrado desde $2^{35}$:
$$2^{35}\equiv263,\quad263^2\equiv166,\quad166^2\equiv67,\quad67^2\equiv1\pmod{561}.$$
$67^2\equiv1$ pero $67\not\equiv\pm1$: 561 es compuesto. Fermat solo veía el 1 final; Miller–Rabin mira la cadena.

### 4.5 Miller–Rabin

Sea $n$ impar. Escribo $n-1=2^s\cdot d$ con $d$ impar (quito factores 2 mientras se pueda). Con $n=13$: $12=2^2\cdot3$, así que $s=2$, $d=3$.

> **Teorema 5.** Si $n$ es un primo impar y $1\le a\le n-1$, entonces
> $$a^d\equiv1\pmod n\quad\text{o}\quad a^{2^rd}\equiv-1\pmod n\ \text{ para algún } r \text{ con } 0\le r<s.$$

*Con números:* $n=13$, $a=5$: $5^3\equiv8$, $8^2=64\equiv12\equiv-1$ con $r=1$ ✓. $a=3$: $3^3=27\equiv1$ ✓.

*Demostración.* La hipótesis:
$$\boxed{\,n\text{ es primo impar},\quad 1\le a\le n-1\,}$$

**Paso 1. Escribo la cadena de cuadrados.** $x_0=a^d$ y cada término es el cuadrado del anterior. El último es $a^{2^sd}=a^{n-1}$:
$$x_0=a^d,\quad x_1=x_0^2,\quad\dots,\quad x_s=a^{n-1}$$

**Paso 2. El último es 1 (Fermat).** $n$ es primo y no divide a $a$, porque $1\le a\le n-1$. El Teorema 3 da:
$$x_s\equiv1\pmod n$$

**Paso 3. Caso fácil.** Si $x_0\equiv1$, ya se cumple la primera opción. Si no, sigo.

**Paso 4. Tomo el primer 1 de la cadena.** Por el paso 2 hay al menos uno, y por el paso 3 no es $x_0$. Sea $j\ge1$ el primer índice con $x_j\equiv1$:
$$x_j=x_{j-1}^2\equiv1,\qquad x_{j-1}\not\equiv1$$

**Paso 5. Uso el Lema 4** con $x=x_{j-1}$ ($n$ es primo): $x_{j-1}\equiv\pm1$. No es $+1$ por el paso 4, así que:
$$x_{j-1}\equiv-1$$

**Paso 6. Leo el índice.** $x_{j-1}=a^{2^{j-1}d}$, y $r=j-1$ cumple $0\le r<s$ porque $1\le j\le s$. Es la segunda opción. $\blacksquare$

**Paso 7. Compruebo con 561 y $a=2$.** Ahí $s=4$ y la cadena es $263,166,67,1,1$. $x_0=263\not\equiv1$ y ningún término antes del primer 1 es $560\equiv-1$. El teorema falla, así que 561 no es primo ✓.

**La prueba (contrapositiva del Teorema 5):** si para una base $a$ no pasa ninguna de las dos cosas, $n$ es compuesto y $a$ es un **testigo**. Si pasa, $n$ es un **primo probable fuerte** para la base $a$.

*Un mentiroso:* $2047=23\cdot89$. Aquí $2046=2\cdot1023$ ($s=1$) y $2^{1023}\equiv1\pmod{2047}$: la base 2 no lo delata. La base 3 sí: $3^{1023}\equiv1565$, que no es $1$ ni $2046$.

El programa imprime las cadenas $x_0,\dots,x_s$ de estos ejemplos. Los números son chicos ($n<2^{16}$), así que un producto de 64 bits no se desborda; con $n$ de 64 bits hace falta el truco de §4.7.

::: {.tabs}
```c
#include <inttypes.h>
#include <stdio.h>

/* b^e mod n, multiplicando e veces: solo para números chicos */
static uint64_t potencia_lenta(uint64_t b, uint64_t e, uint64_t n) {
    uint64_t r = 1;
    for (uint64_t i = 0; i < e; i++) r = r * b % n;
    return r;
}

/* imprime la cadena a^d, a^(2d), ..., a^(n-1) y si n pasa con la base a */
static void cadena(uint64_t n, uint64_t a) {
    uint64_t d = n - 1, s = 0;
    while (d % 2 == 0) { d /= 2; s++; }
    printf("n = %" PRIu64 ", a = %" PRIu64 " (s = %" PRIu64 ", d = %" PRIu64 "):", n, a, s, d);
    uint64_t x = potencia_lenta(a, d, n);
    int pasa = (x == 1);
    for (uint64_t r = 0; r <= s; r++) {
        printf(" %" PRIu64, x);
        if (r < s && x == n - 1) pasa = 1;
        x = x * x % n;
    }
    printf(" -> %s\n", pasa ? "pasa" : "testigo");
}

int main(void) {
    printf("Fermat, n = 561: 2^560 = %" PRIu64 ", 5^560 = %" PRIu64 ", 7^560 = %" PRIu64 " (mod 561)\n",
           potencia_lenta(2, 560, 561), potencia_lenta(5, 560, 561), potencia_lenta(7, 560, 561));
    cadena(13, 5);
    cadena(561, 2);
    cadena(2047, 2);
    cadena(2047, 3);
    return 0;
}
```

```cpp
#include <cstdint>
#include <iostream>

using u64 = std::uint64_t;

// b^e mod n, multiplicando e veces: solo para números chicos
u64 potencia_lenta(u64 b, u64 e, u64 n) {
    u64 r = 1;
    for (u64 i = 0; i < e; ++i) r = r * b % n;
    return r;
}

// imprime la cadena a^d, a^(2d), ..., a^(n-1) y si n pasa con la base a
void cadena(u64 n, u64 a) {
    u64 d = n - 1, s = 0;
    while (d % 2 == 0) { d /= 2; ++s; }
    std::cout << "n = " << n << ", a = " << a << " (s = " << s << ", d = " << d << "):";
    u64 x = potencia_lenta(a, d, n);
    bool pasa = (x == 1);
    for (u64 r = 0; r <= s; ++r) {
        std::cout << ' ' << x;
        if (r < s && x == n - 1) pasa = true;
        x = x * x % n;
    }
    std::cout << " -> " << (pasa ? "pasa" : "testigo") << '\n';
}

int main() {
    std::cout << "Fermat, n = 561: 2^560 = " << potencia_lenta(2, 560, 561)
              << ", 5^560 = " << potencia_lenta(5, 560, 561)
              << ", 7^560 = " << potencia_lenta(7, 560, 561) << " (mod 561)\n";
    cadena(13, 5);
    cadena(561, 2);
    cadena(2047, 2);
    cadena(2047, 3);
}
```

```rust
/// b^e mod n, multiplicando e veces: solo para números chicos
fn potencia_lenta(b: u64, e: u64, n: u64) -> u64 {
    (0..e).fold(1, |r, _| r * b % n)
}

/// imprime la cadena a^d, a^(2d), ..., a^(n-1) y si n pasa con la base a
fn cadena(n: u64, a: u64) {
    let (mut d, mut s) = (n - 1, 0u64);
    while d % 2 == 0 { d /= 2; s += 1; }
    print!("n = {n}, a = {a} (s = {s}, d = {d}):");
    let mut x = potencia_lenta(a, d, n);
    let mut pasa = x == 1;
    for r in 0..=s {
        print!(" {x}");
        if r < s && x == n - 1 { pasa = true; }
        x = x * x % n;
    }
    println!(" -> {}", if pasa { "pasa" } else { "testigo" });
}

fn main() {
    println!("Fermat, n = 561: 2^560 = {}, 5^560 = {}, 7^560 = {} (mod 561)",
             potencia_lenta(2, 560, 561), potencia_lenta(5, 560, 561), potencia_lenta(7, 560, 561));
    cadena(13, 5);
    cadena(561, 2);
    cadena(2047, 2);
    cadena(2047, 3);
}
```
:::

```{.text .salida}
Fermat, n = 561: 2^560 = 1, 5^560 = 1, 7^560 = 1 (mod 561)
n = 13, a = 5 (s = 2, d = 3): 8 12 1 -> pasa
n = 561, a = 2 (s = 4, d = 35): 263 166 67 1 1 -> testigo
n = 2047, a = 2 (s = 1, d = 1023): 1 1 -> pasa
n = 2047, a = 3 (s = 1, d = 1023): 1565 1013 -> testigo
```

Fermat ve solo el último número de cada cadena: con 561 da 1 y no lo delata. La prueba fuerte ve el 67 antes del 1. Con 2047, la base 2 miente y la 3 no.

### 4.6 ¿Cuántas bases?

- **Aleatorias.** Si $n$ es compuesto impar, a lo más $(n-1)/4$ de las bases en $[1,n-1]$ mienten (Rabin, 1980; Monier, 1980). Con $k$ bases al azar, la probabilidad de declarar primo un compuesto es $\le4^{-k}$. (No lo demostramos.)
- **Fijas, para $n<2^{64}$.** Basta con los 12 primeros primos: $2,3,5,7,11,13,17,19,23,29,31,37$. El menor compuesto que engaña a esas 12 bases es $318\,665\,857\,834\,031\,151\,167\,461>2^{64}$ (Sorenson y Webster, 2017).
- **¿Por qué no menos primos?** $3\,825\,123\,056\,546\,413\,051<2^{64}$ es compuesto ($149491\cdot747451\cdot34233211$) y engaña a las **11** bases $2,\dots,31$. Solo la 37 lo delata. (Con bases que no son primos chicos hay conjuntos de 7 que bastan para $n<2^{64}$, encontrados por J. Sinclair por búsqueda en computadora.)

### 4.7 `mulmod` y `powmod` sin desbordamiento

**`powmod` por cuadrados repetidos.** Para calcular $a^e\bmod n$ no se multiplica $e$ veces. Se escribe $e$ en binario: $13=1101_2$, así que $a^{13}=a^8\cdot a^4\cdot a^1$. Se va elevando $a$ al cuadrado y se multiplica al resultado cuando el bit es 1. Con $3^{13}\bmod7$:

| bit de $e$ (de abajo hacia arriba) | potencia $a^{2^i}\bmod7$ | resultado |
|---|---|---|
| 1 | 3 | 3 |
| 0 | 2 | 3 |
| 1 | 4 | $3\cdot4=12\equiv5$ |
| 1 | 2 | $5\cdot2=10\equiv3$ |

$3^{13}\equiv3\pmod7$ con 7 multiplicaciones (4 cuadrados y 3 productos) en lugar de 12: $O(\lg e)$. Una prueba con 12 bases de un $n$ de 64 bits hace unas $1\,500$ multiplicaciones modulares: microsegundos.

**`mulmod` sin desbordamiento.** Si $a,b<n<2^{64}$, el producto $a\cdot b$ llega hasta casi $2^{128}$. Un producto de `uint64_t` guarda solo los 64 bits de abajo (L00 §4.4) y el residuo sale mal. La solución: multiplicar en **128 bits** y reducir.

- **C y C++:** `unsigned __int128`. **No es estándar**: es una extensión de GCC y Clang (MSVC no la tiene).
- **Rust:** `u128` es un tipo del lenguaje. En modo debug, un producto `u64` que se desborda hace *panic*; en `u128` no se desborda.

Con eso, la prueba completa cabe en cinco rutinas cortas:

```
mulmod(a, b, n):            -- (a·b) mod n, con n ≥ 1
    devolver (a·b calculado en 128 bits) mod n

powmod(a, e, n):            -- a^e mod n por cuadrados repetidos
    r ← 1 mod n;  a ← a mod n           -- con n = 1, todo es 0
    mientras e > 0:
        si e es impar:  r ← mulmod(r, a, n)
        a ← mulmod(a, a, n);  e ← ⌊e/2⌋
    devolver r

prueba_fuerte(n, a):        -- n impar, 1 < a < n: ¿n pasa con la base a? (Teorema 5)
    escribir n − 1 = 2^s · d con d impar
    x ← powmod(a, d, n)
    si x = 1 o x = n − 1:  devolver verdadero
    repetir s − 1 veces:
        x ← mulmod(x, x, n)
        si x = n − 1:  devolver verdadero
    devolver falso

is_prime_u64(n):
    si n < 2:  devolver falso
    para cada p en (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        si n = p:  devolver verdadero
        si p divide a n:  devolver falso      -- de aquí en adelante, n es impar y n > 37
    devolver verdadero si prueba_fuerte(n, p) para las 12 bases p; si no, falso

next_prime(x):              -- menor primo ≥ x, o "nada"
    si x ≤ 2:  devolver 2
    si x > 2^64 − 59:  devolver nada          -- antes del ciclo: x + 2 daría la vuelta
    si x es par:  x ← x + 1
    mientras no is_prime_u64(x):  x ← x + 2
    devolver x
```

El ciclo de `next_prime` termina sin desbordarse porque $2^{64}-59$ es el **mayor primo de 64 bits**: ninguno de $2^{64}-58,\dots,2^{64}-1$ es primo, y con $x\le2^{64}-59$ el ciclo se detiene, a más tardar, en él.

---

## 5. El siguiente primo

`next_prime(x)` devuelve el menor primo $\ge x$: prueba $x, x+1,\dots$ (solo impares después del 2) con `is_prime_u64`. ¿Cuántos candidatos?

> **Teorema de los números primos** (Hadamard y de la Vallée Poussin, 1896). Si $\pi(x)$ es la cantidad de primos $\le x$, entonces $\pi(x)\sim\dfrac{x}{\ln x}$.

*Con números:* $\pi(10^6)=78\,498$ y $10^6/\ln10^6\approx72\,382$. La razón tiende a 1, despacio.

Cerca de $x$, la **densidad** de primos es $\approx1/\ln x$: uno de cada $\ln x$ números. Para $x\approx2^{61}$, $\ln x=61\ln2\approx42.3$. Saltando los pares, uno de cada $42.3/2\approx21$ impares es primo. Por ejemplo, el siguiente primo después de $2^{61}$ es $2^{61}+15=2\,305\,843\,009\,213\,693\,967$: hubo que probar 8 impares.

**Costo.** Unos $21$ candidatos en promedio. Casi todos los compuestos caen en la división por los 12 primos chicos o en la primera base; solo el primo paga las 12 bases. Total: del orden de $10^3$ multiplicaciones modulares, microsegundos.

**Sin resultado.** Si $x>2^{64}-59$, ningún primo $\ge x$ cabe en 64 bits: `next_prime` devuelve "nada" (§8).

---

## 6. ¿Qué cambia si la hipótesis de Riemann es cierta?

La **función zeta** es $\zeta(s)=\sum_{n\ge1}1/n^s$, extendida a los números complejos $s$. La **hipótesis de Riemann** (RH, 1859) dice: *todos los ceros no triviales de $\zeta$ tienen parte real $1/2$*. Esos ceros controlan cuánto se desvía $\pi(x)$ de su aproximación. La **hipótesis generalizada** (GRH) dice lo mismo para las funciones $L$ de Dirichlet, que cuentan primos en progresiones aritméticas.

Aquí $\operatorname{li}(x)=\int_0^x\frac{dt}{\ln t}$ (valor principal) es la integral logarítmica, que se comporta como $x/\ln x$ pero aproxima mejor a $\pi(x)$.

| Pregunta | Sin supuestos | Con RH o GRH |
|---|---|---|
| Error de $\pi(x)$ | $O\big(x\,e^{-c\sqrt{\ln x}}\big)$ (de la Vallée Poussin, 1899) | (RH) $\lvert\pi(x)-\operatorname{li}(x)\rvert<\frac{1}{8\pi}\sqrt x\ln x$ para $x\ge2657$ (Schoenfeld, 1976) |
| Hueco hasta el siguiente primo después de $x$ | $\le x^{0.525}$ para $x$ grande (Baker, Harman y Pintz, 2001) | (RH) $O(\sqrt x\log x)$ (Cramér, 1920) |
| Primalidad determinista en tiempo polinomial | AKS (Agrawal, Kayal y Saxena, 2004): $\tilde O(\log^6n)$ con la mejora de Lenstra y Pomerance | (**GRH**, no basta RH) Miller: basta probar las bases $a\le2(\ln n)^2$ (Miller, 1976; Bach, 1990) |
| Listar los primos $\le n$ | criba, $O(n\log\log n)$ | nada cambia |

*Con números:* con $x=10^6$, $\operatorname{li}(x)-\pi(x)\approx78\,627.5-78\,498=129.5$, y la cota de Schoenfeld da $\approx549.7$ ✓.

Tres aclaraciones:

- **La conjetura de Cramér es otra cosa.** Dice que los huecos son $O(\log^2x)$, es mucho más fuerte y **no** se sabe deducir de RH.
- **Las constantes importan.** Para $x=2^{61}$, $x^{0.525}\approx4.4\cdot10^9$ y $\sqrt x\ln x\approx6.4\cdot10^{10}$: la cota con RH solo gana para $x$ enormes. Los huecos reales son mucho menores: en promedio, $\ln x\approx42$.
- **La criba no cambia.** Listar los primos $\le n$ tiene que escribir unos $n/\ln n$ números; ninguna hipótesis reduce eso. Y para $n<2^{64}$, las 12 bases de §4.6 están **verificadas por computadora**: no dependen de RH ni de GRH. La cota de Miller pediría $2(\ln2^{64})^2\approx3936$ bases.

> **Actualidad (noviembre de 2026).** El 20 de noviembre de 2026, Levent Alpöge anunció una demostración de la hipótesis de Riemann formalizada en **Lean**, un lenguaje en el que un programa pequeño (el *núcleo*) comprueba cada paso de una demostración. Son unos 17 millones de líneas de Lean.
>
> Al día siguiente, el Lean FRO y la iniciativa Mathlib informaron que pasa la verificación por máquina y que el enunciado demostrado coincide con el `RiemannHypothesis` de Mathlib. La certificación cubre solo RH. Hay reportes de que el mismo código demuestra también la GRH para funciones $L$ de Dirichlet (la que usa Miller), pero eso no está certificado.
>
> Según los reportes, todavía no hay una versión que una persona pueda leer y entender.
>
> La tabla no cambia: cada fila dice "si RH (o GRH) es cierta, entonces…", y eso vale con o sin la noticia.

---

## 7. Resumen de paradigmas en este lab

| Aspecto | C | C++ | Rust |
|---|---|---|---|
| Arreglo de bits de la criba | `uint64_t *` con `calloc`; el bit $i$ es `(w[i / 64] >> (i % 64)) & 1` | `std::vector<std::uint64_t>` (o `std::vector<bool>`, que ya empaqueta bits) | `Vec<u64>` (un `Vec<bool>` usa un byte por elemento) |
| Lista de primos | devuelve `bool`; `*out` con `malloc` y `*count`; el llamador hace `free` | `std::vector<std::uint64_t>` | `Vec<u64>` |
| Producto de 128 bits | `unsigned __int128` (extensión de GCC/Clang) | `unsigned __int128` (extensión de GCC/Clang) | `u128` (del lenguaje) |
| Desbordamiento de `u64` | da la vuelta (definido para sin signo) | da la vuelta | *panic* en debug; `wrapping_mul`, `checked_add` cuando se quiere otra cosa |
| `next_prime` sin resultado | `false` | `std::nullopt` | `None` |

---

## 8. Guía del Lab 14

**Archivos:** `c/src/lab14/primes.c` (con el encabezado `c/include/algolib/lab14/primes.h`), `cpp/include/algolib/lab14/primes.hpp`, `rust/src/lab14/mod.rs`.

**La API.** La ventana de `segmented_primes` es $[a,b)$ y las listas salen en orden creciente.

```c
/* C */
bool primes_up_to(uint64_t n, uint64_t **out, size_t *count);                /* primos <= n */
bool segmented_primes(uint64_t a, uint64_t b, uint64_t **out, size_t *count); /* en [a, b) */
uint64_t mulmod(uint64_t a, uint64_t b, uint64_t n);             /* (a·b) mod n */
uint64_t powmod(uint64_t a, uint64_t e, uint64_t n);             /* a^e mod n */
bool is_prime_u64(uint64_t n);
bool next_prime(uint64_t x, uint64_t *out);                      /* menor primo >= x */
```

```cpp
// C++ (namespace algolib)
std::vector<std::uint64_t> primes_up_to(std::uint64_t n);
std::vector<std::uint64_t> segmented_primes(std::uint64_t a, std::uint64_t b);
std::uint64_t mulmod(std::uint64_t a, std::uint64_t b, std::uint64_t n);
std::uint64_t powmod(std::uint64_t a, std::uint64_t e, std::uint64_t n);
bool is_prime_u64(std::uint64_t n);
std::optional<std::uint64_t> next_prime(std::uint64_t x);
```

```rust
// Rust
pub fn primes_up_to(n: u64) -> Vec<u64>
pub fn segmented_primes(a: u64, b: u64) -> Vec<u64>
pub fn mulmod(a: u64, b: u64, n: u64) -> u64
pub fn powmod(a: u64, e: u64, n: u64) -> u64
pub fn is_prime_u64(n: u64) -> bool
pub fn next_prime(x: u64) -> Option<u64>
```

**Contratos:**
- `primes_up_to(n)`: precondición $n<2^{32}$. Con $n<2$, lista vacía.
- `segmented_primes(a, b)`: con $a\ge b$, lista vacía. Si $a<b$, precondición $b\le2^{40}$ y $b-a\le2^{24}$. Así los primos base son $\le2^{20}$, $p^2\le2^{40}$ cabe holgado en 64 bits y el cálculo de la raíz no se desborda.
- Fuera de esas precondiciones, C y C++ tienen comportamiento indefinido y Rust puede hacer *panic*.
- **Listas en C.** Siguen la convención del curso (L01: "las funciones que pueden fallar devuelven `bool`, `false` = sin memoria"). Con `true`, `*out` es un arreglo nuevo de `malloc` con `*count` primos, que el llamador libera con `free`; si la lista es vacía, `*out = NULL` y `*count = 0`. Con `false` (sin memoria), también `*out = NULL` y `*count = 0`. `out` y `count` no pueden ser `NULL`.
- `mulmod` y `powmod`: cualquier `a`, `b`, `e`; precondición $n\ge1$. Con $n=0$, Rust hace *panic* (división entre cero) y en C/C++ es comportamiento indefinido. `powmod(a, 0, n)` es `1 % n`, así que con $n=1$ todo da 0.
- `is_prime_u64`: determinista para todo `u64` (§4.6).
- `next_prime(x)`: con $x\le2$ da 2. Si $x>2^{64}-59$ no hay resultado: `false` / `std::nullopt` / `None`. En C, `out` no puede ser `NULL`, y con `false` deja `*out` sin tocar.

**Orden sugerido:** `mulmod` → `powmod` → `is_prime_u64` → `next_prime` → `primes_up_to` (primero con un byte por número, luego con bits) → `segmented_primes`.

**Errores frecuentes:**
- Decir que 0 o 1 son primos, o que 2 no lo es por ser par.
- Correr Miller–Rabin con $n$ par: $n-1$ es impar, $s=0$ y la prueba no tiene sentido. Los pares se filtran antes.
- `mulmod` con `a * b % n` en 64 bits: funciona con números chicos y falla con los grandes. El test usa $n=2^{64}-59$.
- `powmod` que empieza con `r = 1` en vez de `1 % n`: con $n=1$ devuelve 1 en lugar de 0.
- Ventana: trabaja con **desplazamientos** dentro de la ventana, no con valores absolutos. El primer desplazamiento de $p$ (el Lema 2 escrito como $m-a$) es `off = (a % p == 0) ? 0 : p - a % p`; si `p * p > a`, entonces `off = p * p - a`; si `off >= b - a`, ese primo no tacha nada. Luego `off += p` mientras `off < b - a`.
- Ventana: olvidar el $\max$ con $p^2$. Si la ventana contiene a $p$ (por ejemplo $a=0$), se tacha a $p$ mismo.
- Criba con un bit por impar: el impar $i$ va en la posición $i/2$; el 2 se agrega aparte.
- `next_prime` con `x += 2` cerca de $2^{64}$: `x` da la vuelta ($2^{64}-1+2=1$) y el ciclo sigue con números chicos. Revisa `x > UINT64_MAX - 58` (es decir, $x>2^{64}-59$) **antes** del ciclo.

---

## 9. Comprueba tu comprensión

1. En la criba con $n=100$, ¿cuál es el último primo que tacha? ¿Cuál es el primer número que tacha ese primo?
2. En la ventana $[1000,1040)$, ¿dónde empieza a tachar el 31?
3. ¿Por qué la prueba de Fermat no basta, aunque se usen muchas bases?
4. Escribe $n-1=2^s d$ para $n=97$. ¿Cuántos cuadrados hace, a lo más, una base?
5. ¿Por qué en el Teorema 5 se pide $1\le a\le n-1$ y no cualquier $a$?
6. ¿Cuántos mentirosos fuertes tiene $91=7\cdot13$ entre $1$ y $90$? ¿Cumple la cota de Rabin?
7. Si mañana se demostrara la GRH, ¿cambiaría el código de `is_prime_u64`?

<details><summary>Respuestas</summary>

1. El 7: $7^2=49\le100$, y el siguiente primo cumple $11^2=121>100$. El 7 empieza en $49$.
2. $\lceil1000/31\rceil=33$ y $31\cdot33=1023$; $31^2=961<1023$. Empieza en 1023.
3. Por los números de Carmichael: 561 pasa para toda base que no comparte factores con él.
4. $96=2^5\cdot3$: $s=5$, $d=3$. Después de $a^3$, a lo más $s-1=4$ cuadrados.
5. Para que $n$ no divida a $a$ y se pueda usar Fermat (paso 2). Con $a=n$, $a^d\equiv0$.
6. 18 (incluye $1$ y $90$). La cota es $90/4=22.5$ ✓.
7. No: para $n<2^{64}$ las 12 bases ya están verificadas. La GRH haría determinista la prueba para $n$ de **cualquier** tamaño, con unas $2(\ln n)^2$ bases.
</details>

---

## 10. Problem Set 14

**Teoría** (escribe las demostraciones en pasos, como en §2.3)

1. Demuestra el invariante de la criba **con solo impares**: el primo impar $p$ tacha $p^2, p^2+2p,\dots$ y eso basta.
2. Demuestra que en la ventana $[a,b)$ el último múltiplo que tacha $p$ es $\le b-1$ y que el ciclo da $\lfloor (b-1-m_0)/p\rfloor+1$ vueltas, donde $m_0$ es el primer múltiplo del Lema 2 (supón $m_0<b$).
3. Variante del Lema 4: si $p$ es un primo impar, $x^2\equiv y^2\pmod p$ implica $x\equiv\pm y$. Da un contraejemplo con $n=15$.
4. **Korselt (una dirección).** Si $n$ es compuesto, sin factores primos repetidos, y $p-1\mid n-1$ para cada primo $p\mid n$, entonces $a^{n-1}\equiv1\pmod n$ para todo $a$ coprimo con $n$. Aplícalo a $561$. (Pista: Fermat módulo cada $p$, y luego que $3$, $11$ y $17$ dividan a $a^{560}-1$.)
5. Demuestra que, con $e\ge1$, `powmod` hace a lo más $2(\lfloor\lg e\rfloor+1)$ llamadas a `mulmod`.

**Cálculo**

6. Encuentra a mano la cadena $x_0,\dots,x_s$ de Miller–Rabin para $n=2047$ con $a=3$, y para $n=1105=5\cdot13\cdot17$ con $a=2$. ¿Quién delata a quién?

**Implementación (C, C++ y Rust)**

7. **Criba lineal de Euler** ($O(n)$): cada compuesto se tacha **una sola vez**, por su menor factor primo. Guarda `menor_factor[i]` y úsalo para factorizar cualquier $m\le n$ en $O(\log m)$. Compara su tiempo con el de `primes_up_to` para $n=10^8$.
8. Genera un primo aleatorio de 61 bits: elige $x$ al azar en $[2^{60},2^{61})$ y llama a `next_prime`. Repite $10^4$ veces y compara el promedio de candidatos probados con la estimación de §5.

---

## Referencias
- Crandall, R. y Pomerance, C. *Prime Numbers: A Computational Perspective*, 2ª ed. Springer, 2005.
- Knuth, D. E. *The Art of Computer Programming*, Vol. 2, 3ª ed., §4.5.4 (*Factoring into Primes*).
- Cormen, T. H. et al. *Introduction to Algorithms* (CLRS), 4ª ed., cap. 31 (*Number-Theoretic Algorithms*), §31.8 (pruebas de primalidad).
- Miller, G. L. (1976). *Riemann's hypothesis and tests for primality*. Journal of Computer and System Sciences 13(3).
- Rabin, M. O. (1980). *Probabilistic algorithm for testing primality*. Journal of Number Theory 12(1).
- Monier, L. (1980). *Evaluation and comparison of two efficient probabilistic primality testing algorithms*. Theoretical Computer Science 12(1).
- Bach, E. (1990). *Explicit bounds for primality testing and related problems*. Mathematics of Computation 55(191).
- Agrawal, M., Kayal, N. y Saxena, N. (2004). *PRIMES is in P*. Annals of Mathematics 160(2).
- Lenstra, H. W. y Pomerance, C. (2019). *Primality testing with Gaussian periods*. Journal of the European Mathematical Society 21(4).
- Sorenson, J. y Webster, J. (2017). *Strong pseudoprimes to twelve prime bases*. Mathematics of Computation 86(304).
- Schoenfeld, L. (1976). *Sharper bounds for the Chebyshev functions θ(x) and ψ(x). II*. Mathematics of Computation 30(134).
- Baker, R. C., Harman, G. y Pintz, J. (2001). *The difference between consecutive primes, II*. Proceedings of the London Mathematical Society 83(3).
- Cramér, H. (1920). *Some theorems concerning prime numbers*. Arkiv för Matematik, Astronomi och Fysik 15.
- Alford, W. R., Granville, A. y Pomerance, C. (1994). *There are infinitely many Carmichael numbers*. Annals of Mathematics 139(3).
- Lean FRO y Mathlib Initiative (21 de noviembre de 2026). *Lean verification of the Riemann Hypothesis*. Blog de la comunidad Lean, `leanprover-community.github.io/blog/posts/riemann-hypothesis/`.
