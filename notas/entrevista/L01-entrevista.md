# L01 — Entrevista: Notación asintótica, pila y análisis amortizado

## Resumen

**Hoja de repaso para la noche antes.**

**Modelo de cómputo (Word-RAM):**

- Memoria de celdas de $w$ bits, con $w\ge\lg n$ (si no, no cabría ni la dirección del último elemento).
- En $O(1)$: aritmética entera, comparaciones, operaciones de bits y **leer o escribir la celda de cualquier dirección** (acceso aleatorio).
- Reservar un bloque de $k$ palabras cuesta $\Theta(k)$; liberarlo, $O(1)$.
- **Deja fuera** cachés, pipeline y paralelismo: una lista ligada y un arreglo pueden tener el mismo $O$ y diferir 10–100 veces en la práctica.

**Notación asintótica** (para $f,g\ge0$):

- $f\in O(g)$: existen $c>0$ y $n_0$ con $f(n)\le c\,g(n)$ para todo $n\ge n_0$. Es «a lo más» ($\le$).
- $f\in\Omega(g)$: lo mismo con $f(n)\ge c\,g(n)$. Es «al menos» ($\ge$).
- $f\in\Theta(g)$: $O$ **y** $\Omega$. Es «igual» ($=$).
- $f\in o(g)$: para **todo** $c>0$, $f(n)<c\,g(n)$ desde algún $n_0$. Es «estrictamente menor» ($<$).
- Para demostrar $O$ hay que **exhibir** $c$ y $n_0$ concretos, y probar la desigualdad para todo $n\ge n_0$.
- Atajo: si $\lim f/g=0$, entonces $f\in o(g)$; si el límite es una constante $>0$, $f\in\Theta(g)$.

**Jerarquía** (cada una crece más despacio que la siguiente):

```
1 < lg lg n < lg n < lg^a n < n^e < n < n lg n < n^2 < n^b < 2^n < n! < n^n
(a > 1, b > 2, 0 < e < 1)
```

**Interfaz vs. estructura de datos:**

- **Interfaz (TAD)** = *qué* operaciones hay y qué significan: Pila, Cola, Conjunto, Diccionario.
- **Estructura de datos** = *cómo* se representa y cuánto cuesta: arreglo dinámico, lista ligada, heap, tabla hash.
- Una interfaz admite muchas implementaciones. La Pila se puede hacer sobre arreglo dinámico o sobre lista ligada.
- Axiomas de la Pila: $\mathsf{top}(\mathsf{push}(S,x))=x$ y $\mathsf{pop}(\mathsf{push}(S,x))=S$. Eso **es** LIFO.
- `pop` y `top` en la pila vacía no están definidos: cada lenguaje lo resuelve distinto (`bool`/`NULL`, excepción, `Option`).

**Arreglo dinámico con duplicación** (capacidad $0,1,2,4,8,\dots$):

- Un `push` cuesta 1 si hay lugar; si está lleno ($k=m$) copia $m$ elementos y cuesta $m+1$.
- Una secuencia de $n$ `push`/`pop` desde vacío cuesta **menos de $3n$**: `push` es $O(1)$ **amortizado** (pero $\Theta(n)$ en el peor push individual).
- Costos acumulados que conviene recordar: 9 push cuestan 24, 17 cuestan 48, 33 cuestan 96.
- Factor de crecimiento $\alpha>1$: costo amortizado $\le1+\frac{\alpha}{\alpha-1}$ (con $\alpha=2$ da 3) y desperdicio $\le1-\frac1\alpha$ (50 %).
- **Sumar una constante $c$** en lugar de multiplicar: $n$ push cuestan $\Theta(n^2/c)$. Trampa.
- **Contraer a la mitad cuando $k=m/2$ es un error:** `push, pop, push, pop…` cuesta $\Theta(m)$ cada uno. Se contrae a $m/2$ solo cuando $k=m/4$ (histéresis).

**Amortizado** es una cota de **peor caso sobre secuencias completas**: $\sum c_i\le\sum\hat c_i$ para toda secuencia desde vacío. No hay azar, no es un promedio probabilístico.

Tres métodos, tres herramientas:

- **Agregado:** cuenta todo y divide entre $n$.
- **Contable (banquero):** cada push paga 3 monedas; el banco nunca es negativo.
- **Potencial (físico):** $\hat c_i=c_i+\Phi(D_i)-\Phi(D_{i-1})$, con $\Phi(D_0)=0$ y $\Phi\ge0$. Aquí $\Phi=\max(0,2k-m)$.

**Cinco trampas clásicas:**

1. **$O$ no es «peor caso» ni $\Omega$ «mejor caso».** Son cotas sobre funciones: el peor caso de insertion sort es $\Theta(n^2)$ y el mejor es $\Theta(n)$, dos afirmaciones $\Theta$ sobre dos funciones.
2. **$f=O(g)$ no es simétrica:** $n=O(n^2)$ es cierto y $n^2=O(n)$ es falso.
3. **Amortizado $\ne$ esperado $\ne$ peor caso.** Esperado promedia sobre el azar del algoritmo (tablas hash, quicksort); amortizado no usa azar.
4. **Demostrar $O$ con $c$ que no sirve para $n_0$.** Verifica con un número concreto: $5n+3\le6n$ solo desde $n=3$.
5. **Decir «$O(n)$» cuando piden $\Theta$.** $O$ es una cota superior; si la cota es exacta, di $\Theta$.

**Cómo lo dices en la entrevista.** «Hablo de $\Theta$ cuando la cota es exacta y de $O$ cuando solo doy un máximo; el peor caso y la cota son cosas distintas. Un `push` en un arreglo dinámico cuesta $\Theta(n)$ en el peor caso, pero es $O(1)$ amortizado: $n$ push cuestan menos de $3n$ en total, porque las copias caras suman $1+2+4+\dots<2n$. Y no es un promedio al azar: es una garantía de peor caso sobre toda la secuencia. Por eso duplico la capacidad: sumar una constante daría $\Theta(n^2)$.»

## Preguntas

### Una de estas afirmaciones es **verdadera**. ¿Cuál?
- [ ] $n^2=O(n)$
- [x] $n=O(n^2)$
- [ ] $n^2\in\Theta(n)$
- [ ] $2^n\in O(n^{100})$
Por qué: $O(g)$ es un **conjunto** de funciones que crecen a lo más como $g$, y la «igualdad» es asimétrica. $n\le1\cdot n^2$ para $n\ge1$, así que $n\in O(n^2)$ con $c=1$ y $n_0=1$. En cambio $n^2$ no cabe en $O(n)$: para cualquier $c$, $n^2>c\,n$ en cuanto $n>c$. Y $2^n$ gana a cualquier polinomio, también a $n^{100}$ (aunque tarde en notarse: pasa desde algún $n$ grande).

### Un compañero dice: «$O$ es el peor caso y $\Omega$ es el mejor caso». ¿Es correcto?
- [ ] Sí: $O$ describe el peor caso y $\Omega$ el mejor caso del algoritmo.
- [x] No: $O$ y $\Omega$ son cotas superior e inferior de una **función**; cada caso (peor, mejor) es una función distinta, y cada una puede tener su propio $\Theta$.
- [ ] Sí, pero solo para algoritmos de ordenamiento.
- [ ] No: $\Omega$ es el promedio de $O$ y $\Theta$.
Por qué: «cuánto cuesta en el peor caso» define una función $T_{\text{peor}}(n)$, y «a lo más» es otra pregunta, sobre cómo se compara esa función con otra. Ejemplo: en insertion sort el peor caso es $\Theta(n^2)$ y el mejor caso es $\Theta(n)$. Puedes decir correctamente que el peor caso es $\Omega(n)$ (pues $n^2\ge n$) aunque sea una cota floja. Mezclar los dos ejes es el error número uno en entrevistas.

### Quieres probar que $5n+3\in O(n)$. ¿Qué par de testigos $(c,n_0)$ sirve?
- [ ] $c=5$, $n_0=1$
- [ ] $c=6$, $n_0=1$
- [x] $c=8$, $n_0=1$
- [ ] $c=4$, $n_0=100$
Por qué: hay que verificar $5n+3\le c\,n$ para todo $n\ge n_0$. Con $c=8$: para $n\ge1$, $3\le3n$, así que $5n+3\le5n+3n=8n$ ✓. Con $c=5$ nunca sirve: $5n+3>5n$ siempre. Con $c=6$ hace falta $n\ge3$ ($n=1$: $8>6$; $n=2$: $13>12$), así que con $n_0=1$ falla; $c=6$ y $n_0=3$ sí servirían. Con $c=4<5$ nunca sirve, por grande que sea $n_0$. Siempre prueba con un número concreto.

### ¿Es cierto que $n^2-10n\in\Theta(n^2)$, aunque para $1\le n\le9$ la expresión sea negativa?
- [x] Sí: $O$ y $\Omega$ solo exigen la desigualdad a partir de algún $n_0$; por ejemplo $\frac12n^2\le n^2-10n\le n^2$ para $n\ge20$.
- [ ] No: una función negativa en algún punto no puede estar en $\Theta$.
- [ ] No: el término $-10n$ la hace $\Theta(n)$.
- [ ] Sí, pero solo para $n_0=1$.
Por qué: la definición ignora lo que pasa antes de $n_0$. Para la cota superior se quita el término negativo: $n^2-10n\le n^2$ (con $n\ge0$). Para la inferior el término negativo no se puede quitar (haría la expresión más grande, la dirección equivocada), así que se «paga» con una parte de $n^2$: $n^2-10n\ge\frac12n^2\iff\frac12n^2\ge10n\iff n\ge20$. Con números: $n=20$ da $400-200=200=\frac12\cdot400$ ✓; $n=19$ da $361-190=171<180.5$, no alcanza.

### ¿Cuál es el orden correcto, de menor a mayor crecimiento?
- [ ] $n\lg n\prec\ n\ \prec\ n^2\ \prec\ \lg n\ \prec\ 2^n$
- [x] $\lg n\ \prec\ \sqrt n\ \prec\ n\lg n\ \prec\ n^2\ \prec\ 2^n\ \prec\ n!$
- [ ] $\lg n\ \prec\ n\ \prec\ 2^n\ \prec\ n^2\ \prec\ n!$
- [ ] $\sqrt n\ \prec\ \lg n\ \prec\ n\ \prec\ n\lg n\ \prec\ n^2$
Por qué: la jerarquía es $1\prec\lg n\prec n^{\varepsilon}\prec n\prec n\lg n\prec n^2\prec2^n\prec n!$. Cualquier potencia de $\lg n$ crece más despacio que cualquier $n^{\varepsilon}$, aunque $\varepsilon$ sea chico (el $\sqrt n$ le gana al $\lg n$: con $n=10^6$, $\lg n\approx20$ y $\sqrt n=1000$). Cualquier polinomio crece más despacio que $2^n$, y $2^n$ más despacio que $n!$. Las otras opciones mezclan: $n^2$ después de $n\lg n$ ✓, pero $2^n$ **antes** de $n^2$ ✗, o $\lg n$ después de $n^2$ ✗.

### ¿Cuál es el **mayor** entero $n\ge1$ para el que todavía se cumple $2^n\le n^3$?
Número: 9
Tolerancia: 0
Por qué: el exponencial arranca debajo del polinomio (con $n=2$ a $9$, $2^n\le n^3$) pero lo alcanza pronto. Con $n=9$: $2^9=512\le9^3=729$ ✓. Con $n=10$: $2^{10}=1024>10^3=1000$, y de ahí en adelante $2^n$ queda por encima para siempre. (Con $n=1$ también falla: $2>1$.) La moraleja es que «$2^n$ es más grande que cualquier polinomio» es verdad **desde un $n_0$**, que puede ser chico o muy grande según el polinomio.

### Calculas $\lim_{n\to\infty}\dfrac{f(n)}{g(n)}$ con $f(n)=n\lg n$ y $g(n)=n^2$ y obtienes $0$. ¿Qué concluyes?
- [ ] $f\in\Theta(g)$, porque el límite existe.
- [ ] $f\in\Omega(g)$, porque el límite es menor que $1$.
- [x] $f\in o(g)$, y por tanto $f\in O(g)$, pero $f\notin\Theta(g)$.
- [ ] No se puede concluir nada: el criterio del límite solo sirve si el límite es infinito.
Por qué: el criterio del límite dice que si $f/g\to0$ entonces $f\in o(g)$ (estrictamente más lenta); si $f/g\to L$ con $0<L<\infty$, entonces $f\in\Theta(g)$; si $f/g\to\infty$, entonces $f\in\omega(g)$. Aquí $\frac{n\lg n}{n^2}=\frac{\lg n}{n}\to0$ (con $n=10^6$ vale $20/10^6=0.00002$). $o(g)\subseteq O(g)$ pero $o$ es incompatible con $\Omega$: una función no puede ser estrictamente más lenta y también al menos igual de rápida.

### Un arreglo dinámico que duplica su capacidad (vacío → 1 → 2 → 4 → …) recibe 9 `push`. Cuenta 1 por escribir un elemento y 1 por copiar un elemento. ¿Cuánto cuestan los 9 `push` en total?
Número: 24
Tolerancia: 0
Por qué: son 9 escrituras más las copias de las ampliaciones. Se copia en los push #2 (1 elemento), #3 (2), #5 (4) y #9 (8): $1+2+4+8=15=2^4-1$. Total: $9+15=24$. Fíjate que $24<3\cdot9=27$, como dice el teorema (menos de $3n$). El costo acumulado dividido entre $n$ se queda debajo de 3: eso es «$O(1)$ amortizado».

### Con el mismo arreglo dinámico (duplica la capacidad, desde vacío), ¿cuánto cuestan 33 `push` en total?
Número: 96
Tolerancia: 0
Por qué: 33 escrituras más las copias en los push #2, #3, #5, #9, #17 y #33, que copian $1,2,4,8,16,32$ elementos. La suma es $1+2+\dots+32=2^6-1=63$. Total: $33+63=96$. Compruébalo contra la cota: $96<3\cdot33=99$. Fíjate en el push #33, que solo él cuesta $32+1=33$: es $\Theta(n)$ en el peor caso, pero eso pasa cada vez menos seguido.

### «El `push` de un arreglo dinámico que duplica es $O(1)$ amortizado.» ¿Qué significa **exactamente**?
- [ ] Cada `push` individual cuesta $O(1)$.
- [ ] En promedio, sobre entradas aleatorias, un `push` cuesta $O(1)$.
- [x] Cualquier secuencia de $n$ operaciones desde vacío cuesta $O(n)$ en total (menos de $3n$), aunque algún `push` suelto cueste $\Theta(n)$.
- [ ] El `push` es $O(1)$ en el mejor caso y $O(n)$ en el peor, y en promedio da $O(\lg n)$.
Por qué: amortizado es una cota de **peor caso sobre secuencias**, no un promedio probabilístico: ningún adversario puede elegir $n$ operaciones que cuesten más de $3n$. No es «cada push es $O(1)$»: el push #9 cuesta 9. Y no es esperado: ahí se promedia sobre el azar del algoritmo (tablas hash, quicksort) y aquí no hay azar. Si tu sistema tiene requisitos de latencia (p99), amortizado puede no bastar.

### Un arreglo dinámico crece sumando una constante: capacidades $c,2c,3c,\dots$ (no duplica). Con $c=10$ y $n=10^6$ push, ¿qué pasa con el costo total?
- [ ] Sigue siendo $O(n)$: sumar $c$ también es crecer.
- [x] Pasa a $\Theta(n^2/c)$, unos $5\times10^{10}$ copias, más de 25 000 veces más que duplicando.
- [ ] Pasa a $\Theta(n\lg n)$.
- [ ] Es $\Theta(n)$ pero con una constante mayor.
Por qué: las copias son $c+2c+\dots+qc=c\frac{q(q+1)}2$ con $q\approx n/c$ ampliaciones: la suma de algo **lineal** es **cuadrática**. Con $n=10^6$ y $c=10$ son unas $\frac{10^{12}}{2\cdot10}=5\times10^{10}$ copias. Duplicando, las copias crecen **geométricamente** ($1,2,4,\dots$) y la suma la domina el último término: menos de $2n=2\times10^6$. Para tener $O(1)$ amortizado hay que **multiplicar** la capacidad por un factor $>1$.

### Una pila implementada con arreglo dinámico duplica cuando se llena y **contrae a la mitad cuando $k=m/2$**. ¿Cuál es el problema?
- [ ] Ninguno: contraer ahorra memoria y el costo amortizado sigue siendo 3.
- [ ] Contraer es imposible: la memoria libre no se puede devolver.
- [x] La secuencia `push, pop, push, pop…` en el umbral hace un realojamiento (costo $\Theta(m)$) en **cada** operación, así que $n$ operaciones cuestan $\Theta(n^2)$; se arregla contrayendo solo cuando $k=m/4$ (histéresis).
- [ ] El problema es que `pop` deja de ser $O(1)$ en el peor caso, pero el amortizado sigue bien.
Por qué: con $k=m/2$ el `pop` dispara una contracción a capacidad $m/2$; ahí el arreglo queda lleno, y el siguiente `push` vuelve a duplicar. Cada operación cuesta $\Theta(m)$ y no hay operaciones baratas entre dos realojamientos. Con histéresis (contraer a $m/2$ solo cuando $k=m/4$) quedan $\Omega(m)$ operaciones baratas entre un realojamiento y el siguiente, y el costo amortizado vuelve a ser constante.

### ¿Cuál de estas afirmaciones es **verdadera** en el modelo Word-RAM?
- [ ] Sumar dos números de un millón de dígitos cuesta $O(1)$, igual que sumar dos `int`.
- [x] Leer o escribir la celda de cualquier dirección dada cuesta $O(1)$: por eso `A[i]` es $O(1)$.
- [ ] Reservar un bloque de $k$ palabras cuesta $O(1)$.
- [ ] El modelo incluye cachés, por eso una lista ligada siempre es más lenta que un arreglo.
Por qué: el acceso aleatorio es el corazón del modelo, y se apoya en $w\ge\lg n$ (la palabra alcanza para escribir una dirección). Sumar números gigantes **no** es una operación primitiva: cuesta proporcional al número de palabras. Reservar $k$ palabras cuesta $\Theta(k)$ y liberarlo $O(1)$. Y el modelo deja **fuera** los cachés: una lista ligada y un arreglo pueden tener el mismo costo asintótico y diferir 10–100 veces por localidad.

### El método contable (del banquero) para el arreglo dinámico asigna 3 monedas a cada `push` y 1 a cada `pop`. Explica por qué eso alcanza para pagar las copias. ¿Qué es lo que hay que demostrar?
Respuesta modelo: de las 3 monedas del `push`, 1 paga la escritura, 1 se ahorra para la copia futura de ese mismo elemento y 1 para la copia futura de un elemento viejo que ya gastó su moneda en la duplicación anterior. Hay que demostrar un invariante: el banco nunca es negativo, por ejemplo $B\ge2\max(0,k-\frac m2)$, es decir, 2 monedas por cada elemento por encima de la mitad de la capacidad. Se verifica por inducción sobre las operaciones: en los casos baratos (`push` sin duplicar, `pop`) el invariante no se rompe; en el caso caro (`push` con $k=m$) el invariante da $B\ge m$, justo lo que cuestan las $m$ copias. Como el banco nunca es negativo, el costo real total es menor o igual que el total pagado, que es a lo más $3n$.

### Explica la diferencia entre una **interfaz** (TAD) y una **estructura de datos**. Da un ejemplo con la pila.
Respuesta modelo: la interfaz dice *qué* operaciones hay y qué significan, sin decir cómo se guardan los datos; la estructura de datos dice *cómo* se representan y cuánto cuestan. Una misma interfaz admite muchas estructuras. La Pila (`push`, `pop`, `top`, `isEmpty`) se define con axiomas, por ejemplo $\mathsf{top}(\mathsf{push}(S,x))=x$ y $\mathsf{pop}(\mathsf{push}(S,x))=S$, que son exactamente la disciplina LIFO. Se puede implementar con un arreglo dinámico, con `push` en $O(1)$ amortizado, o con una lista ligada, con `push` en $O(1)$ en el peor caso. Quien usa la pila (por ejemplo para revisar paréntesis balanceados) solo depende de la interfaz; el diseñador elige la estructura según los costos que necesite.
