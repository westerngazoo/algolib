# L14 — Entrevista: Números primos, cribas y Miller–Rabin

## Resumen

**Definiciones**
- **Primo:** entero $p\ge2$ cuyos únicos divisores positivos son 1 y $p$. El 0 y el 1 **no** son primos; el 2 **sí** lo es (y es el único par).
- **Hecho clave:** si $m$ es compuesto, tiene un factor primo $q\le\sqrt m$. De aquí salen la división de prueba y la criba.
- **Criba de Eratóstenes:** para cada primo $p$ con $p^2\le n$, tacha $p^2,p^2+p,\dots$ Lo que queda sin tachar son los primos.
- **Criba segmentada:** primos $\le\sqrt b$ (los *base*) y un arreglo solo para la ventana $[a,b)$. El primo $p$ empieza en $\max\big(p^2,\lceil a/p\rceil\cdot p\big)$.
- **Fermat:** si $p$ es primo y $p\nmid a$, entonces $a^{p-1}\equiv1\pmod p$. El recíproco es falso: los **números de Carmichael** (561) lo engañan.
- **Miller–Rabin:** con $n-1=2^s d$ ($d$ impar), un primo cumple $a^d\equiv1$ o $a^{2^rd}\equiv-1$ para algún $0\le r<s$. Si no, $a$ es un **testigo** y $n$ es compuesto. Se apoya en: $x^2\equiv1\pmod p\Rightarrow x\equiv\pm1$ (solo si $p$ es primo).

**Complejidades para saber de memoria**

```
Algoritmo                         Tiempo                  Memoria
División de prueba (un n)         O(√n) divisiones        O(1)   (exponencial en lg n)
Criba de Eratóstenes (hasta n)    O(n log log n)          O(n) bits; n/2 bits con solo impares
Criba segmentada [a,b)            O(n log log n) total    O(√b + (b-a))
powmod(a, e, n)                   O(lg e) mulmod          O(1)
Miller–Rabin, k bases             O(k · lg n) mulmod      O(1)
next_prime(x), 64 bits            ~ln(x)/2 candidatos     O(1)   (≈21 impares cerca de 2^61)
```

```
Datos numéricos
π(10^6) = 78 498           primos hasta 10^6 (criba: ~2.1·n tachaduras)
n = 10^9, un bit por impar: 62.5 MB   (un bool por número: 1 GB)
64 bits: bases 2,3,5,7,11,13,17,19,23,29,31,37 => determinista
Mayor primo de 64 bits: 2^64 − 59
```

**Cómo funciona**
- Criba: el ciclo externo para en $p\le\sqrt n$. Se empieza en $p^2$ porque $kp$ con $k<p$ ya lo tachó un primo menor.
- `powmod`: recorre los bits de $e$; eleva al cuadrado en cada paso y multiplica si el bit es 1. Resultado inicial: `1 % n`.
- `mulmod`: con $n$ de 64 bits el producto llega a $2^{128}$. Se hace en `unsigned __int128` (C/C++) o `u128` (Rust).
- `is_prime_u64`: descarta pares y los 12 primos chicos por división; luego una prueba fuerte por cada una de las 12 bases.

**Las 5 trampas clásicas**
1. Tachar desde $p$ en vez de $p^2$ (o desde $2p$ sin el límite): desde $p$ **se tacha al primo mismo**. Desde $2p$ es correcto, pero más lento.
2. `a * b % n` en 64 bits: se desborda en silencio cuando $n>2^{32}$. Hace falta 128 bits.
3. Decir que Fermat basta: 561 es compuesto y pasa Fermat con toda base coprima. Miller–Rabin sí lo atrapa.
4. «Miller–Rabin es probabilístico, así que no sirve para producción»: con las 12 bases fijas es **determinista** para todo $n<2^{64}$. Con bases aleatorias, el error es $\le4^{-k}$.
5. Olvidar los casos borde: $n<2$, $n$ par, $n=1$ en `powmod` (todo da 0) y `next_prime` cerca de $2^{64}$ (el ciclo da la vuelta).

**Cómo lo dices en la entrevista**
«Para listar los primos hasta $n$ uso la criba de Eratóstenes: $O(n\log\log n)$ tiempo y $O(n)$ memoria, y empiezo a tachar en $p^2$ porque los múltiplos menores ya los tachó un primo menor. Si solo necesito una ventana lejana, la criba segmentada gasta $O(\sqrt b + (b-a))$ de memoria. Para saber si **un** número de 64 bits es primo, división de prueba es exponencial en los bits; uso Miller–Rabin con las 12 primeras bases primas, que es determinista en 64 bits, con `powmod` y productos en 128 bits.»

## Preguntas

### Quieres saber si un solo número $n\approx2^{61}$ es primo con división de prueba hasta $\sqrt n$. ¿Qué pasa?
- [ ] Es polinomial: $\sqrt n$ es menor que $n$, así que es rápido.
- [x] Son unas $1.5\cdot10^9$ divisiones por número: tarda segundos, y es exponencial en el tamaño de la entrada ($\lg n=61$ bits).
- [ ] Es $O(\log n)$, porque se hace una división por bit.
- [ ] Es $O(n\log\log n)$, igual que la criba.
Por qué: el costo $O(\sqrt n)$ se mide contra el **valor** de $n$, pero el tamaño de la entrada es su número de bits $\lg n$. Como $\sqrt n=2^{\lg n/2}$, el costo es exponencial en el tamaño. Con $\sqrt{2^{61}}\approx1.5\cdot10^9$ divisiones, un solo número tarda segundos. Por eso para primos grandes se usa Miller–Rabin, polinomial en $\lg n$. La cota $O(n\log\log n)$ es de la criba, que resuelve otro problema: listar todos los primos.

### ¿Cuántos primos hay **menores que** 100? (El problema clásico «contar primos menores que $n$», con la criba.)
Número: 25
Tolerancia: 0
Por qué: son 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97: 25 primos. Como 100 no es primo, «menores que 100» y «hasta 100» dan lo mismo. Cuidado con el borde en la entrevista: si piden «menores que $n$» con $n$ primo, no se cuenta a $n$. Con la criba, se crea el arreglo de tamaño $n$ (no $n+1$) y se cuentan los que quedan sin tachar desde el 2.

### ¿Por qué la criba de Eratóstenes puede empezar a tachar los múltiplos de $p$ desde $p^2$ y no desde $2p$?
- [ ] Porque los múltiplos de $p$ menores que $p^2$ son todos pares.
- [ ] Porque $p^2$ es el primer compuesto que aparece después de $p$.
- [x] Porque un múltiplo $kp$ con $2\le k<p$ tiene un factor primo menor que $p$ (el de $k$), y ese primo ya lo tachó.
- [ ] Porque tachar desde $2p$ daría un resultado incorrecto.
Por qué: ejemplo con $p=5$: los múltiplos $10,15,20$ valen $2\cdot5$, $3\cdot5$, $4\cdot5$. Los factores menores de 5 son 2, 3 y 2, y esos primos ya tacharon los tres números. Desde $2p$ el resultado también sería correcto (la última opción es falsa), pero se harían tachaduras repetidas. Y la primera opción es falsa: 15 es múltiplo de 5 y es impar. Empezar en $p^2$ ahorra trabajo y justifica que el ciclo externo pare en $p\le\sqrt n$.

### Esta criba tiene un error. Para $n=30$, ¿qué lista devuelve?
```python
def criba(n):
    compuesto = [False] * (n + 1)
    p = 2
    while p * p <= n:
        if not compuesto[p]:
            for m in range(p, n + 1, p):
                compuesto[m] = True
        p += 1
    return [i for i in range(2, n + 1) if not compuesto[i]]
```
- [ ] La lista correcta: 2, 3, 5, 7, 11, 13, 17, 19, 23, 29.
- [ ] Una lista vacía.
- [x] Solo los primos mayores que $\sqrt{30}$: 7, 11, 13, 17, 19, 23, 29.
- [ ] Incluye algunos compuestos, como 25.
Por qué: el ciclo interno empieza en `m = p` y no en `p*p`, así que **tacha al primo mismo**. Los primos $p\le\sqrt{30}$ (2, 3 y 5) quedan tachados y desaparecen del resultado. Los primos mayores que $\sqrt{30}\approx5.5$ nunca son el $p$ del ciclo externo y se salvan. Los compuestos sí se tachan bien (25 lo tacha el 5), así que la última opción es falsa. La corrección es `range(p * p, n + 1, p)`: con $p^2$ el primo queda a salvo.

### ¿Cuál es el costo de tiempo de la criba de Eratóstenes hasta $n$?
- [ ] $O(n)$ exacto, porque cada número se tacha una sola vez.
- [x] $O(n\log\log n)$.
- [ ] $O(n\log n)$.
- [ ] $O(n\sqrt n)$, porque hay $\sqrt n$ primos que tachan hasta $n$.
Por qué: el primo $p$ tacha a lo más $n/p$ números, así que el total es $n\sum_{p\le\sqrt n}1/p$. Por el teorema de Mertens, esa suma es $\ln\ln\sqrt n+O(1)$, es decir, $O(\log\log n)$. Con $n=10^6$ hace unas $2.1\,n$ tachaduras. No es $O(n)$ exacto: un número como 30 se tacha tres veces (por 2, 3 y 5). La criba lineal de Euler sí es $O(n)$. Y $O(n\sqrt n)$ es una cota demasiado floja: la mayoría de los primos tachan muy pocos números.

### Criba hasta $n=10^9$ guardando **un bit por número impar**. ¿Cuántos MB de memoria usa? (Usa $1\text{ MB}=10^6$ bytes.)
Número: 62.5
Tolerancia: 0.1
Por qué: se guardan solo los impares ($10^9/2=5\cdot10^8$ posiciones, porque el 2 es el único primo par) y cada una es un bit: $5\cdot10^8/8=6.25\cdot10^7$ bytes, es decir, 62.5 MB. Con un `bool` por número serían $10^9$ bytes: 1 GB. Con un byte por impar, 500 MB. El impar $i$ va en la posición $i/2$. Un arreglo de 62.5 MB todavía es mucho para la caché; por eso conviene la versión segmentada.

### Criba segmentada: buscas primos en la ventana $[1000,1100)$. ¿En qué número empieza a tachar el primo 37?
Número: 1369
Tolerancia: 0
Por qué: el primer múltiplo de 37 que es $\ge1000$ es $\lceil1000/37\rceil\cdot37=28\cdot37=1036$. Pero el Lema 2 pide $\max(p^2,\lceil a/p\rceil p)$, y $37^2=1369$. Como $1369>1036$, el máximo es 1369, que **está fuera** de la ventana ($1369>1099$): el 37 no tacha nada aquí. Los múltiplos de 37 menores que 1369 ya tienen un factor primo menor que 37. Esta es la trampa: si olvidas el $\max$ con $p^2$, tachas 1036 (que ya estaba tachado por el 2) y, en otras ventanas, puedes tachar al primo mismo.

### Quieres los primos en $[10^{12},10^{12}+10^6)$. ¿Qué memoria necesita la criba segmentada, aproximadamente?
- [ ] $O(10^{12})$ bits: hay que cribar desde 0.
- [x] $O(\sqrt b+(b-a))$: una criba de unos $10^6$ números para los primos base y $10^6$ posiciones para la ventana.
- [ ] $O(\log b)$: no se guarda nada.
- [ ] $O(b-a)$ solamente: los primos base no hacen falta.
Por qué: para tachar los compuestos menores que $b$ solo hacen falta los primos $\le\sqrt b$ (el hecho A). Aquí $\sqrt{10^{12}}=10^6$, que da 78 498 primos base. Se criban esos números para obtener los primos base y luego se tacha solo la ventana. Los primos base sí hacen falta: sin ellos no sabes qué tachar. Esta es la respuesta a «encuentra primos sin calcular todos los anteriores». También se usa para listar todos los primos en segmentos del tamaño de la caché L1.

### El número 561 cumple $a^{560}\equiv1\pmod{561}$ para toda base $a$ coprima con 561. ¿Qué concluyes?
- [ ] 561 es primo, porque pasa Fermat con todas las bases.
- [ ] 561 es primo, pero el teorema de Fermat solo funciona con $a=2$.
- [x] No se puede concluir nada: $561=3\cdot11\cdot17$ es compuesto, es un número de Carmichael, y Fermat no lo detecta.
- [ ] Fermat falla, así que con 561 hay que probar la base 561.
Por qué: el pequeño teorema de Fermat dice «primo $\Rightarrow$ pasa», no al revés. Los números de Carmichael (561, 1105, 1729, …) son compuestos que pasan para todas las bases coprimas, y hay infinitos. Por eso la prueba de Fermat nunca es suficiente, aunque pruebes muchas bases. Miller–Rabin sí lo atrapa: con $a=2$, la cadena de cuadrados es $263,166,67,1,1$; aparece $67^2\equiv1$ con $67\not\equiv\pm1$, y eso es imposible módulo un primo. La base 561 no sirve: $561\equiv0$.

### Para Miller–Rabin con $n=193$, escribes $n-1=2^s\cdot d$ con $d$ impar. ¿Cuánto vale $s$?
Número: 6
Tolerancia: 0
Por qué: $n-1=192=2^6\cdot3$, así que $s=6$ y $d=3$. Se obtiene quitando factores 2: $192\to96\to48\to24\to12\to6\to3$, seis divisiones. La prueba calcula $x_0=a^3\bmod193$ y luego hasta 5 cuadrados más (busca $-1$ en $x_0,\dots,x_{s-1}$; $x_s=a^{192}$ ya es 1 por Fermat). Si $n$ fuera par, $n-1$ sería impar, $s=0$ y la prueba no tendría sentido: por eso los pares se filtran antes.

### ¿Qué bases bastan para que Miller–Rabin sea **determinista** con todo $n<2^{64}$?
- [ ] Solo la base 2.
- [ ] Las bases 2, 3, 5 y 7.
- [x] Las 12 primeras bases primas: $2,3,5,\dots,37$.
- [ ] Ninguna: Miller–Rabin siempre es probabilístico.
Por qué: con las 12 primeras bases primas, el menor compuesto que las engaña es $318\,665\,857\,834\,031\,151\,167\,461>2^{64}$ (Sorenson y Webster, 2017), y eso está **verificado por computadora**, sin RH. Con 2, 3, 5 y 7 solo llegas hasta unos $3.2\cdot10^9$: $3\,215\,031\,751=151\cdot751\cdot28351$ es compuesto y pasa las cuatro. Y con 11 bases (hasta la 31) también hay un compuesto menor que $2^{64}$ que pasa. La base 2 sola falla en 2047. Con bases aleatorias sí es probabilístico: el error es $\le4^{-k}$.

### ¿Qué devuelve este `mulmod` para `a = b = 2^40` y `n = 2^61 - 1`, con `uint64_t`?
```c
uint64_t mulmod(uint64_t a, uint64_t b, uint64_t n) {
    return a * b % n;
}
```
- [ ] 524288, que es el resultado correcto ($2^{80}\bmod(2^{61}-1)=2^{19}$).
- [x] 0, porque $2^{80}$ da la vuelta módulo $2^{64}$ y queda 0.
- [ ] Un error en tiempo de ejecución: C detecta el desbordamiento.
- [ ] $2^{80}$, que cabe porque $n$ es de 61 bits.
Por qué: $a\cdot b=2^{80}$ no cabe en 64 bits. En C el desbordamiento de enteros **sin signo** está definido: da la vuelta módulo $2^{64}$, y $2^{80}\bmod2^{64}=0$. Sin aviso: el código devuelve 0 y el valor correcto es $2^{19}=524288$. Con números chicos (menores que $2^{32}$) el producto cabe y todo parece bien; por eso el bug aparece solo con entradas grandes. Se arregla con `unsigned __int128` en C/C++ (extensión de GCC y Clang) o `u128` en Rust, que además hace *panic* en debug si un `u64` se desborda.

### Este `powmod` calcula $a^e\bmod n$ por cuadrados repetidos. ¿Qué devuelve `powmod(5, 0, 1)` y es correcto?
```c
uint64_t powmod(uint64_t a, uint64_t e, uint64_t n) {
    uint64_t r = 1;
    a %= n;
    while (e > 0) {
        if (e & 1) r = mulmod(r, a, n);
        a = mulmod(a, a, n);
        e >>= 1;
    }
    return r;
}
```
- [ ] Devuelve 1 y es correcto: toda potencia 0 vale 1.
- [x] Devuelve 1 y es incorrecto: módulo 1 todo vale 0, el resultado debía ser `1 % n = 0`.
- [ ] Devuelve 0 y es correcto.
- [ ] Se cuelga: con $e=0$ el ciclo no termina.
Por qué: con $e=0$ el ciclo no entra y se devuelve `r`, que empezó en 1. Pero $5^0\bmod1$ es $1\bmod1=0$: módulo 1, todos los enteros son congruentes a 0. La corrección es empezar con `r = 1 % n`. Es un caso borde que olvidan casi todos. El ciclo sí termina (`e` se divide entre 2 en cada vuelta) y el costo es $O(\lg e)$: a lo más $2(\lfloor\lg e\rfloor+1)$ llamadas a `mulmod`; por ejemplo, $3^{13}$ usa 7 multiplicaciones en vez de 12.

### Explica, con tus palabras, por qué Miller–Rabin detecta a 561 y la prueba de Fermat no.
Respuesta modelo: 561 es un número de Carmichael ($3\cdot11\cdot17$): es compuesto pero $a^{560}\equiv1\pmod{561}$ para toda base $a$ coprima con 561, así que Fermat siempre dice «probablemente primo». Miller–Rabin no mira solo el último valor: escribe $560=2^4\cdot35$ y revisa la cadena $a^{35},a^{70},a^{140},a^{280},a^{560}$. Con $a=2$ es $263,166,67,1,1$. El primer 1 aparece justo después de $67$, y $67\ne\pm1$ pero $67^2\equiv1\pmod{561}$. Eso es imposible módulo un primo, porque $x^2\equiv1\pmod p$ implica $x\equiv\pm1$ (lema de Euclides sobre $(x-1)(x+1)$). Entonces $a=2$ es un testigo y 561 es compuesto. Fermat solo veía el 1 final; Miller–Rabin ve de dónde viene.

### En una entrevista te piden «factoriza muchos números $m\le10^7$ rápido» (por ejemplo, un millón de consultas). ¿Qué propones y por qué es mejor que dividir cada número por separado?
Respuesta modelo: hago una criba que guarda el **menor factor primo** (`spf[i]`) de cada $i\le10^7$: una sola vez, $O(n\log\log n)$ tiempo y $O(n)$ memoria (unos 40 MB con `int`). En la criba, cuando el primo $p$ tacha a $m$ y `spf[m]` aún no está puesto, lo pongo en $p$ (los primos quedan con `spf[p]=p`). Luego cada consulta factoriza $m$ repitiendo: leo $p=\text{spf}[m]$, lo anoto y paso a $m/p$, hasta llegar a 1. Son a lo más $\lg m$ pasos, unos 23 para $10^7$. En cambio, la división de prueba cuesta $O(\sqrt m)$, unos 3 000 divisiones por consulta: con un millón de consultas serían miles de millones de operaciones. Si solo hubiera **un** número muy grande, la criba no sirve y habría que usar otra técnica (en este curso, Miller–Rabin decide primalidad pero no factoriza).
