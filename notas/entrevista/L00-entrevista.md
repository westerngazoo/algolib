# L00 — Entrevista: Inducción, invariantes, logaritmos y sumas

## Resumen

**Hoja de repaso para la noche antes.** Todo lo de aquí se usa para *leer el costo de un código* y para *justificar que es correcto*.

**Inducción** (probar algo para todo $n\ge n_0$):

- **Base:** compruebas el primer caso.
- **Paso:** supones la afirmación para $k$ (la hipótesis de inducción, HI) y demuestras que vale para $k+1$.
- **Inducción fuerte:** en el paso supones todos los casos hasta $k$, no solo $k$.

**Invariante de ciclo** (inducción para `for` y `while`):

- **Inicialización:** es cierto antes de la primera vuelta.
- **Mantenimiento:** si es cierto al empezar una vuelta, sigue cierto al terminarla.
- **Terminación:** al salir, invariante + condición de salida dan la respuesta. Además hay que mostrar que el ciclo para (algo entero que baja estrictamente y no es negativo).

**Búsqueda binaria** (`lower_bound`, primer $i$ con `a[i] >= x`):

- Invariante: `a[0..lo) < x` y `a[hi..n) >= x`.
- `mid = lo + (hi - lo) / 2`. Nunca `(lo + hi) / 2`: `lo + hi` puede desbordar.
- Si `a[mid] < x` haces `lo = mid + 1`; si no, `hi = mid`. Con `lo = mid` puede no terminar.
- Costo: a lo más $\lfloor\lg n\rfloor+1$ vueltas, o sea $O(\lg n)$.

**Potencias y logaritmos para saber de memoria:**

- $2^{10}=1024\approx10^3$, $2^{20}\approx10^6$, $2^{30}\approx10^9$, $2^{32}\approx4.3\times10^9$.
- $\lg(xy)=\lg x+\lg y$ y $\lg(x/y)=\lg x-\lg y$.
- $\lg(x^k)=k\lg x$.
- $\log_b x=\lg x/\lg b$: la base solo cambia una constante, por eso se escribe $O(\log n)$ sin base.
- $a^{\lg n}=n^{\lg a}$; por ejemplo $4^{\lg n}=n^2$ y $2^{\lg n}=n$.
- $\lg^2 n=(\lg n)^2$, que **no** es $\lg\lg n$.

**Sumas:**

- $1+2+\dots+n=\dfrac{n(n+1)}{2}=\Theta(n^2)$. El ciclo doble `for i<n: for j<i` hace $\frac{n(n-1)}2$ vueltas.
- $1+r+\dots+r^k=\dfrac{r^{k+1}-1}{r-1}$ con $r\ne1$.
- $1+2+4+\dots+2^k=2^{k+1}-1$: menos que el doble del último término.
- $1+\frac12+\frac14+\dots<2$: menos que el doble del primero. **En una geométrica manda el término más grande.**
- $1+\frac12+\dots+\frac1n=H_n=\Theta(\lg n)$ (la armónica **no** converge, crece muy lento).
- $\sum_{k\ge1}k/2^k=2$ (sirve para construir un heap en $O(n)$).

**Contar:** pares ordenados $n^2$; pares sin orden $\binom n2=\frac{n(n-1)}2$; subconjuntos $2^n$; permutaciones $n!$. Además $\lg(n!)=\Theta(n\lg n)$.

**Pisos y techos:**

- $\lfloor3.7\rfloor=3$, $\lceil3.2\rceil=4$.
- En C, C++ y Rust `/` trunca hacia cero: `-7 / 2` da `-3`, no $\lfloor-3.5\rfloor=-4$.
- $\lceil a/b\rceil=$ `(a + b - 1) / b` para $a\ge0$, $b>0$.
- Un entero $n\ge1$ usa $\lfloor\lg n\rfloor+1$ bits.

**Escala** (con $10^9$ operaciones por segundo y $n=10^6$): $n\lg n\approx0.02$ s, $n^2\approx17$ minutos, $2^n$ nunca termina.

**Cinco trampas clásicas:**

1. **Inducción sin base.** El paso solo no prueba nada: «si $k=k+1$ entonces $k+1=k+2$» tiene paso válido y base falsa.
2. **Suponer lo que quieres probar.** La HI es para $k$, no para $k+1$.
3. **Un paso que falla para el primer $k$.** «Todos los caballos son del mismo color» se rompe al pasar de 1 a 2.
4. **`(lo + hi) / 2`.** Desborda; en C/C++ con `int` es comportamiento indefinido, en Rust (debug) un *panic*.
5. **Confundir $\lg^2 n$ con $\lg\lg n$**, o creer que $\log_{10}$ y $\lg$ son de crecimiento distinto: solo difieren en una constante.

**Cómo lo dices en la entrevista.** «Para argumentar que un ciclo es correcto uso un invariante: lo verifico antes de empezar, muestro que cada vuelta lo conserva, y al salir, junto el invariante con la condición de parada para obtener la respuesta. Para el costo cuento vueltas: un ciclo doble donde el interno llega hasta $i$ suma $1+2+\dots+n$, que es $\Theta(n^2)$. Y si el problema se parte a la mitad en cada paso, hay a lo más $\lg n$ pasos, así que el costo es logarítmico.»

## Preguntas

### Alguien «demuestra» por inducción que $n=n+1$ para todo $n$. Dice: «si $k=k+1$, sumando 1 a ambos lados queda $k+1=k+2$», y el paso es correcto. ¿Qué falla?
- [ ] El paso inductivo: sumar 1 a ambos lados no está permitido.
- [x] No hay base: la afirmación es falsa para el primer valor, y sin base el paso no prueba nada.
- [ ] La hipótesis de inducción debe ser para $k+1$, no para $k$.
- [ ] Hay que usar inducción fuerte en lugar de inducción simple.
Por qué: el paso es válido, pero solo dice «si cae un dominó, cae el siguiente». Si ningún dominó cae al principio, no cae ninguno. Aquí la base ($1=2$) es falsa. Sumar a ambos lados sí está permitido, y la HI siempre es para $k$ (suponer la de $k+1$ es suponer lo que quieres probar).

### En la «prueba» de que todos los caballos son del mismo color (por inducción sobre el número de caballos), ¿dónde se rompe el argumento?
- [ ] En la base con $k=1$: un caballo no tiene color.
- [x] En el paso de $k=1$ a $k=2$: los dos grupos que se comparan no se traslapan, y el argumento los necesitaba traslapados.
- [ ] En el paso de $k=100$ a $k=101$, porque hay demasiados caballos.
- [ ] La inducción no sirve para afirmaciones sobre animales.
Por qué: con $k=1$ la base es verdadera (un caballo es de su propio color). El error está en un paso que no funciona para el primer $k$. Con 2 caballos, quitar uno y quitar el otro deja grupos de 1 que no comparten ningún caballo, así que no se puede concluir que los dos tienen el mismo color. Moraleja: verifica siempre que tu paso funciona para el $k$ más chico.

### ¿Cuánto vale $\displaystyle\sum_{i=0}^{10}2^i=1+2+4+\dots+1024$?
Número: 2047
Tolerancia: 0
Por qué: la fórmula es $\sum_{i=0}^{k}2^i=2^{k+1}-1$. Con $k=10$: $2^{11}-1=2048-1=2047$. En binario, $1+2+4+\dots+1024$ son once unos seguidos, $11111111111_2$, y sumarle 1 da $2^{11}=2048$. Fíjate: la suma es menor que el doble del último término ($2\cdot1024=2048$). Es la idea detrás del análisis del arreglo dinámico.

### En `lower_bound` (búsqueda binaria que devuelve el primer índice con `a[i] >= x`) el ciclo es `while lo < hi`. ¿Cuál es el invariante correcto?
- [ ] `a[lo] < x` y `a[hi] >= x`.
- [x] `a[0..lo) < x` y `a[hi..n) >= x`; lo que está entre `lo` y `hi` está sin decidir.
- [ ] `x` está en `a[lo..hi)`.
- [ ] `a[0..lo) <= x` y `a[hi..n) > x`.
Por qué: el invariante habla de **rangos** a los lados, no de una posición. Al inicio `lo = 0` y `hi = n`, y los dos rangos están vacíos, así que se cumple sin revisar nada. Al salir, `lo == hi`: todo antes de `lo` es $<x$ y todo desde `lo` es $\ge x$, o sea `lo` es la frontera que buscábamos. «`x` está en el rango» es falso en general (quizá `x` no está) y `<=` / `>` respondería otra pregunta (`upper_bound`).

### ¿Por qué se escribe `mid = lo + (hi - lo) / 2` y no `(lo + hi) / 2`?
- [ ] Porque `(lo + hi) / 2` redondea hacia arriba y se sale del rango.
- [ ] Porque es más rápido: se hace una división menos.
- [x] Porque `lo + hi` puede pasarse del máximo del tipo entero, mientras que `hi - lo` nunca se pasa.
- [ ] Porque los dos dan resultados distintos incluso sin desbordamiento.
Por qué: sin desbordamiento las dos fórmulas dan el mismo `mid`. Con `uint32_t`, `lo = 3 000 000 000` y `hi = 4 000 000 000`, la suma pasa de $2^{32}$ y da la vuelta: `(lo + hi) / 2` vale 1 352 516 352, menor que `lo`. Con `int` con signo en C/C++ es comportamiento indefinido; en Rust (debug) hace *panic*. Este error estuvo años en la búsqueda binaria de la biblioteca estándar de Java.

### Una búsqueda binaria `lower_bound` sobre un arreglo de $n=10^6$ elementos, ¿cuántas vueltas hace a lo más (cuenta $\lfloor\lg n\rfloor+1$)?
Número: 20
Tolerancia: 0
Por qué: el rango `[lo, hi)` se reduce a la mitad (o menos) en cada vuelta. Como $2^{19}=524\,288<10^6<2^{20}=1\,048\,576$, tenemos $\lfloor\lg10^6\rfloor=19$ y el máximo es $19+1=20$ vueltas. Un millón de elementos se resuelven con 20 comparaciones: eso es lo que significa $O(\lg n)$. Regla de bolsillo: $2^{10}\approx10^3$, así que $\lg10^6\approx20$.

### ¿Cuánto vale $4^{\lg n}$?
- [ ] $2n$
- [ ] $n^4$
- [x] $n^2$
- [ ] $\lg n^4$
Por qué: $a^{\lg n}=n^{\lg a}$. Con $a=4$, $\lg4=2$, así que $4^{\lg n}=n^2$. Con números: $n=8$, $\lg8=3$ y $4^3=64=8^2$ ✓. Otra forma: $4^{\lg n}=(2^2)^{\lg n}=(2^{\lg n})^2=n^2$. Por eso al ordenar funciones primero simplificas: $2^{\lg n}=n$ y $4^{\lg n}=n^2$.

### Un colega dice que un algoritmo es $O(\log_{10}n)$ y otro que el mismo algoritmo es $O(\lg n)$. ¿Cuál es la situación?
- [ ] Solo una es correcta: la base importa porque $\log_{10}n$ crece más lento.
- [x] Las dos son equivalentes: $\log_{10}n=\lg n/\lg10$ difiere de $\lg n$ solo en una constante, que $O(\cdot)$ ignora.
- [ ] Solo $\lg n$ es correcta porque en computación la base siempre es 2.
- [ ] Son equivalentes únicamente si $n$ es potencia de 10.
Por qué: el cambio de base dice $\log_b n=\lg n/\lg b$. Como $\lg b$ es una constante, $\log_{10}n\approx0.30\cdot\lg n$. Por eso se escribe simplemente $O(\log n)$. Ojo: esto vale para la **base** del logaritmo, no para el **exponente**: $n^2$ y $n^3$ no son equivalentes.

### Para $n=1024$, ¿cuánto vale $\lg^2 n$ (es decir, $(\lg n)^2$)?
Número: 100
Tolerancia: 0
Por qué: $\lg1024=10$ porque $2^{10}=1024$. Entonces $\lg^2n=(\lg n)^2=10^2=100$. Trampa clásica: $\lg^2n$ **no** es $\lg\lg n$. Aquí $\lg\lg1024=\lg10\approx3.3$. Ni es $\lg(n^2)=2\lg n=20$. Tres expresiones parecidas, tres valores distintos: 100, 3.3 y 20.

### En C, C++ o Rust, ¿cuánto da `-7 / 2` y por qué?
- [ ] `-4`, porque la división entera siempre es el piso.
- [x] `-3`, porque estos lenguajes truncan hacia cero.
- [ ] `-3.5`, porque la división entera conserva decimales.
- [ ] Depende de la plataforma.
Por qué: para números positivos `a / b` es $\lfloor a/b\rfloor$, pero para negativos trunca hacia cero: $-3.5$ pasa a $-3$, no a $\lfloor-3.5\rfloor=-4$. Además `-7 % 2` vale $-1$: el residuo toma el signo del dividendo. Si tu algoritmo parte un rango «a la mitad» con negativos, el piso matemático y `/` no coinciden.

### Quieres $\lceil a/b\rceil$ con enteros $a\ge0$ y $b>0$, usando la división entera. Con $a=17$ y $b=5$, `(a + b - 1) / b` da…
Número: 4
Tolerancia: 0
Por qué: $(17+5-1)/5=21/5=4$ con división entera. Y en efecto $\lceil17/5\rceil=\lceil3.4\rceil=4$. La razón: si $a=qb+r$, sumar $b-1$ no cambia el cociente cuando $r=0$ y lo sube en 1 cuando $r\ge1$, que es justo lo que hace el techo. Si $b$ divide a $a$ (por ejemplo $a=15$) da $19/5=3=\lceil3\rceil$ ✓.

### ¿Cuántas veces se ejecuta la línea interna en este código con $n=100$?
```
for i in 0..n:
    for j in 0..i:
        trabajo()
```
Número: 4950
Tolerancia: 0
Por qué: para cada $i$ el ciclo interno hace $i$ vueltas, así que el total es $0+1+\dots+(n-1)=\frac{n(n-1)}{2}$. Con $n=100$: $\frac{100\cdot99}{2}=4950$. Es $\Theta(n^2)$, no $\Theta(n\lg n)$ ni $\Theta(n)$: el truco de Gauss (sumar el renglón al derecho y al revés, $n$ columnas que suman $n-1$ cada una, entre 2). Es el costo de insertion sort en el peor caso. Con números chicos: $n=4$ da $0+1+2+3=6=\frac{4\cdot3}{2}$ ✓.

### ¿Cómo crece la suma armónica $H_n=1+\frac12+\frac13+\dots+\frac1n$?
- [ ] Converge a una constante, como $1+\frac12+\frac14+\dots<2$.
- [x] Como $\Theta(\lg n)$: crece sin parar, pero muy lento.
- [ ] Como $\Theta(n)$, porque tiene $n$ términos.
- [ ] Como $\Theta(n\lg n)$.
Por qué: es la trampa de confundirla con la geométrica. La geométrica $1+\frac12+\frac14+\dots$ suma menos de 2 porque cada término es la mitad del anterior. En la armónica los términos bajan mucho más despacio: cada bloque $\frac1{2^j},\dots,\frac1{2^{j+1}-1}$ tiene $2^j$ términos y suma entre $\frac12$ y $1$, y hay unos $\lg n$ bloques. Con números: $H_{1000}\approx7.5$, mientras que $\lg1000\approx10$. Aparece en el costo esperado de quicksort y en hashing.

### Explica con tus palabras cómo demuestras que un ciclo es correcto con un invariante. Usa de ejemplo la búsqueda binaria.
Respuesta modelo: un invariante es una afirmación que es cierta antes de cada vuelta. Se demuestra en tres partes, como una inducción. (1) Inicialización: es cierta antes de la primera vuelta; en `lower_bound`, `lo = 0` y `hi = n` y los rangos `a[0..lo)` y `a[hi..n)` están vacíos. (2) Mantenimiento: si es cierta al empezar una vuelta, lo sigue siendo al terminar; si `a[mid] < x`, como el arreglo está ordenado todo `a[0..mid]` es $<x$, y `lo = mid + 1` conserva el invariante; el otro caso es simétrico con `hi = mid`. (3) Terminación: el ciclo para porque `hi - lo` es un entero no negativo que baja al menos 1 en cada vuelta, y al salir `lo == hi`, así que el invariante dice que todo antes de `lo` es $<x$ y todo desde `lo` es $\ge x$: `lo` es la respuesta.

### Un entrevistador te da un ciclo doble y pregunta su costo. Explica cómo lo calculas con sumas y cuál es el error más común.
Respuesta modelo: cuento las vueltas del ciclo interno para cada valor del externo y las sumo. Si el interno va de 0 a $i$, la suma es $0+1+\dots+(n-1)=\frac{n(n-1)}2=\Theta(n^2)$; si el interno siempre hace $n$ vueltas, es $n\cdot n=n^2$ también. Si el ciclo se parte a la mitad en cada paso, hay $\lfloor\lg n\rfloor+1$ pasos. Si el trabajo por nivel va creciendo geométricamente (por ejemplo $1,2,4,\dots$), la suma la domina el último término. El error común es quedarse en «dos ciclos anidados, entonces $n^2$» sin mirar hasta dónde llega el interno, o ver un ciclo que divide por 2 y decir $O(n)$ en vez de $O(\lg n)$. Siempre compruebo con una $n$ chica, por ejemplo $n=4$, contando a mano.
