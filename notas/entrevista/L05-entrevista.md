# L05 — Entrevista: Ordenamiento

## Resumen

**Definiciones**
- **Ordenar** = devolver una *permutación* de la entrada que esté en orden. Las dos condiciones importan.
- **Estable:** claves iguales conservan su orden relativo de entrada.
- **In-place:** $O(1)$ memoria extra (a veces se acepta $O(\lg n)$ de pila).
- **Inversión:** par $i<j$ con $a_i > a_j$. Ordenada: 0. Al revés: $\binom n2$.

**Complejidades para saber de memoria**

```
Algoritmo           Peor          Esperado/prom   Extra      Estable
Inserción           Θ(n²)         Θ(n²)           O(1)       sí   (Θ(n+I); Θ(n) si ya ordenado)
Mergesort           Θ(n lg n)     Θ(n lg n)       Θ(n)       sí
Quicksort aleat.    Θ(n²)         Θ(n lg n)       O(lg n)    no   (≈ 1.39 n lg n comparaciones)
Heapsort            Θ(n lg n)     Θ(n lg n)       O(1)       no
Counting            Θ(n+k)        Θ(n+k)          Θ(n+k)     sí   (claves en 0..k-1)
Radix LSD           Θ(d(n+b))     Θ(d(n+b))       Θ(n+b)     sí   (si cada pasada es estable)
```

**Hechos clave**
- Cota inferior: todo ordenamiento *por comparaciones* hace $\Omega(n\lg n)$ en el peor caso. Árbol de decisión: $n!$ hojas, altura $h \ge \lg(n!) \approx n\lg n - 1.44n$.
- Teorema maestro, $T(n)=aT(n/b)+f(n)$, compara $f$ con $n^{\log_b a}$: gana $f$ (caso 3), gana $n^{\log_b a}$ (caso 1) o empatan (caso 2, un $\lg$ extra). Mergesort: $a=b=2$, $f=n$, caso 2, $\Theta(n\lg n)$.
- Mergesort es estable solo si, en empate, `merge` toma de la **izquierda**.
- Partición en 3 vías (menores / iguales / mayores) evita el $\Theta(n^2)$ con muchos duplicados.
- Recursar en la parte **menor** y iterar en la mayor deja la pila en $\le\lg n$.
- `std::sort` de C++ es introsort (quicksort + heapsort de respaldo): $O(n\lg n)$ garantizado.

**Las 5 trampas clásicas**
1. Quicksort *no* es $O(n\lg n)$ en el peor caso: con pivote fijo y entrada ordenada es $\Theta(n^2)$.
2. Quicksort de 2 vías con todos los elementos iguales: $\Theta(n^2)$.
3. Heapsort y quicksort **no** son estables.
4. Counting y radix no violan la cota inferior: no comparan, usan las claves como índices. Pero solo sirven para claves enteras acotadas.
5. Radix con una pasada inestable da resultados incorrectos. Y en `merge`, `<=` contra `<` decide la estabilidad.

**Cómo lo dices en la entrevista**
«Por comparaciones no se puede mejorar $n\lg n$: hay $n!$ resultados posibles y cada comparación da un bit, así que el árbol de decisión necesita altura $\lg(n!)$. En la práctica uso quicksort con pivote aleatorio (rápido, poca memoria), mergesort si necesito estabilidad o garantía, y heapsort si necesito garantía sin memoria extra. Si las claves son enteros pequeños, counting o radix dan tiempo lineal.»

## Preguntas

### ¿Cuántas inversiones tiene $\langle 5, 2, 4, 6, 1, 3\rangle$? (Es también el número de corrimientos que hace inserción.)
Número: 9
Tolerancia: 0
Por qué: cuenta cada elemento contra los de su derecha que son menores. El 5 supera a 2, 4, 1 y 3: 4. El 2 supera al 1: 1. El 4 supera a 1 y 3: 2. El 6 supera a 1 y 3: 2. El 1 no supera a nadie. Total $4+1+2+2 = 9$. Inserción hace exactamente $I$ corrimientos, porque cada corrimiento elimina una inversión.

### ¿Cuál es el costo de ordenamiento por inserción si la entrada ya está ordenada?
- [ ] $\Theta(n^2)$, porque siempre hay dos ciclos anidados.
- [ ] $\Theta(n\lg n)$, como todo ordenamiento por comparaciones.
- [x] $\Theta(n)$: una comparación por elemento y ningún corrimiento.
- [ ] $\Theta(1)$, porque no hay nada que mover.
Por qué: el costo es $\Theta(n+I)$, con $I$ el número de inversiones. Ordenada significa $I=0$: el ciclo interno falla en su primera comparación, así que son $n-1$ comparaciones. Por eso inserción gana en entradas casi ordenadas y en arreglos pequeños. La cota $\Omega(n\lg n)$ es del peor caso, no de cada entrada.

### Quicksort con el primer elemento como pivote recibe un arreglo ya ordenado. ¿Qué pasa?
- [ ] $\Theta(n\lg n)$: el pivote siempre queda en medio.
- [x] $\Theta(n^2)$: cada partición separa 0 y $n-1$ elementos.
- [ ] $\Theta(n)$: no hay nada que reordenar.
- [ ] Se queda en un ciclo infinito.
Por qué: el primer elemento es el mínimo, así que la partición deja 0 a un lado y $n-1$ al otro: $T(n) = T(n-1)+\Theta(n) = \Theta(n^2)$. Lo mismo ocurre con cualquier regla determinista de pivote: existe una entrada que la hace cuadrática. La defensa es el pivote aleatorio, cuyo costo esperado es $2n\ln n + O(n)$ en cualquier entrada.

### ¿Cuál de estos algoritmos es estable en su versión estándar?
- [ ] Heapsort.
- [ ] Quicksort con partición en 3 vías.
- [x] Mergesort, tomando de la izquierda en empate.
- [ ] Ninguno: la estabilidad solo se logra con memoria $O(1)$.
Por qué: `merge` coloca primero el elemento de la mitad izquierda cuando hay empate, y las mitades conservan su orden original, así que el orden relativo de iguales se mantiene. Heapsort y quicksort intercambian elementos lejanos y pueden cruzar iguales. Ejemplo con heapsort: $\langle 1_a, 1_b, 0\rangle$ termina como $\langle 0, 1_b, 1_a\rangle$. La estabilidad no está reñida con la memoria: inserción es estable y usa $O(1)$.

### Resuelve con el teorema maestro: $T(n) = 4\,T(n/2) + n$.
- [ ] $\Theta(n)$
- [ ] $\Theta(n\lg n)$
- [x] $\Theta(n^2)$
- [ ] $\Theta(n^2\lg n)$
Por qué: aquí $a=4$, $b=2$, así que $n^{\log_b a} = n^{\log_2 4} = n^2$. Como $f(n)=n$ es polinomialmente menor que $n^2$, caso 1: dominan las hojas, $\Theta(n^2)$. Truco para recordar: compara el exponente $\log_b a$ con el de $f$. Si $f$ es menor, gana el árbol; si empatan, se agrega un $\lg n$; si $f$ es mayor, gana la raíz.

### ¿Cuántas comparaciones, como mínimo, necesita en el peor caso cualquier algoritmo por comparaciones para ordenar 5 elementos distintos?
Número: 7
Tolerancia: 0
Por qué: hay $5! = 120$ permutaciones y cada una necesita su hoja. Un árbol binario de altura $h$ tiene a lo más $2^h$ hojas, así que $2^h \ge 120$, es decir $h \ge \lg 120 \approx 6.9$. Como $h$ es entero, $h \ge 7$. (Con $2^6 = 64 < 120$, seis comparaciones no alcanzan.)

### ¿Cuántas comparaciones hace `merge` al mezclar $\langle 1,2,3,4\rangle$ con $\langle 5,6,7,8\rangle$?
Número: 4
Tolerancia: 0
Por qué: cada comparación coloca un elemento. Aquí todos los de la izquierda son menores, así que se colocan los 4 con 4 comparaciones. Al vaciarse la izquierda, el resto de la derecha se copia sin comparar. El máximo de $n-1 = 7$ comparaciones ocurre cuando las mitades se alternan, como $\langle 1,3,5,7\rangle$ con $\langle 2,4,6,8\rangle$. Por eso «$\le n-1$» es una cota superior, no un valor fijo.

### ¿Por qué un quicksort con partición en 2 vías ($\le p$ y $> p$) es un problema con muchos elementos repetidos?
- [ ] Porque deja de ser correcto.
- [ ] Porque el pivote aleatorio se repite y se cicla.
- [x] Porque con todos iguales parte $n$ en $n-1$ y $0$: $\Theta(n^2)$.
- [ ] Porque necesita memoria extra $\Theta(n)$.
Por qué: si todos son iguales a $p$, todos caen en el lado «$\le p$», y cada nivel solo quita un elemento. La partición en 3 vías (bandera holandesa) pone los iguales en el centro y no recursa sobre ellos: con $n$ elementos iguales termina en una pasada, $\Theta(n)$. Es la razón por la que las implementaciones serias usan 3 vías o equivalentes.

### Mira este `merge` (mezcla de dos listas ordenadas `izq` y `der`):

```python
def merge(izq, der):
    out, i, j = [], 0, 0
    while i < len(izq) and j < len(der):
        if der[j] < izq[i]:
            out.append(der[j]); j += 1
        else:
            out.append(izq[i]); i += 1
    return out + izq[i:] + der[j:]
```

¿Qué cambio lo hace **inestable**?
- [ ] Cambiar `out + izq[i:] + der[j:]` por `out + der[j:] + izq[i:]`.
- [ ] Mezclar las listas de la derecha hacia la izquierda.
- [x] Cambiar la condición a `der[j] <= izq[i]`.
- [ ] Ninguno: mergesort siempre es estable.
Por qué: con `der[j] <= izq[i]`, en un empate se toma primero el de la derecha, y los iguales de la izquierda quedan detrás de los de la derecha: se invierte su orden. Con `<` estricto, en empate sale el de la izquierda. El cambio de la cola no importa: al terminar el ciclo, uno de los dos restos está vacío. Es una pregunta de entrevista muy común: la estabilidad depende de un solo operador.

### Radix sort LSD ordena enteros de 3 dígitos. En cada pasada usa un ordenamiento **no estable** por dígito. ¿Qué ocurre?
- [ ] Sigue correcto, porque cada pasada ordena por un dígito.
- [ ] Sigue correcto, pero más lento.
- [x] Puede dar un resultado incorrecto: se pierde el orden que dejaron las pasadas anteriores.
- [ ] Solo falla si hay dígitos repetidos en todas las posiciones.
Por qué: tras la pasada $t$, los elementos están ordenados por sus $t$ dígitos bajos. En la pasada siguiente, dos números con el mismo dígito nuevo deben conservar ese orden previo; eso es justamente estabilidad. Ejemplo: $\langle 22, 21\rangle$. La pasada por unidades los deja como $\langle 21, 22\rangle$; en la pasada por decenas ambos tienen decena 2, y una pasada inestable puede devolverlos como $\langle 22, 21\rangle$: mal. La demostración de radix por inducción se apoya en la estabilidad.

### ¿Cuál afirmación sobre heapsort es verdadera?
- [ ] Es $\Theta(n\lg n)$ en promedio pero $\Theta(n^2)$ en el peor caso.
- [ ] Es estable e in-place.
- [x] Es $\Theta(n\lg n)$ en el peor caso, in-place y no estable.
- [ ] Necesita $\Theta(n)$ de memoria extra, como mergesort.
Por qué: construir el heap cuesta $O(n)$, y luego hay $n-1$ extracciones de $O(\lg n)$ cada una, en el mismo arreglo. Es la única opción clásica con peor caso $\Theta(n\lg n)$ y $O(1)$ de memoria. El precio: no es estable y salta por la memoria ($i$ y $2i$), así que usa mal la caché y en la práctica suele perder contra quicksort.

### Counting sort ordena $n$ enteros con claves en $\{0,\dots,k-1\}$ en $\Theta(n+k)$. ¿Cuándo **no** conviene?
- [ ] Cuando hay muchas claves repetidas.
- [ ] Cuando la entrada ya está ordenada.
- [x] Cuando $k$ es mucho mayor que $n$, por ejemplo $k = n^2$.
- [ ] Cuando se necesita estabilidad.
Por qué: el arreglo de conteo tiene tamaño $k$ y las sumas prefijas lo recorren: pagas $\Theta(k)$ aunque solo tengas $n$ elementos. Con $k=n^2$ ya no es lineal, y gastas $n^2$ de memoria. Las claves repetidas lo favorecen, y es estable si recorres la entrada de atrás hacia adelante. Radix resuelve el caso de $k$ grande partiendo la clave en dígitos.

### Para radix sort LSD con claves de 6 dígitos en base 1000, ¿cuántas pasadas de counting sort necesitas?
Número: 2
Tolerancia: 0
Por qué: en base 1000, cada «dígito» agrupa 3 cifras decimales, así que 6 dígitos decimales son 2 dígitos de base 1000. El costo es $\Theta(d(n+b)) = \Theta(2(n+1000))$. Elegir la base es un compromiso: más grande, menos pasadas pero un arreglo de conteo más grande que puede no caber en la caché (por eso el lab usa $b=256$, $d=4$ para enteros de 32 bits).

### Explica por qué ningún algoritmo de ordenamiento por comparaciones puede ser mejor que $\Omega(n\lg n)$ en el peor caso.
Respuesta modelo: un algoritmo por comparaciones se puede ver como un árbol de decisión binario: cada nodo interno es una comparación y cada hoja es una permutación de salida. Con $n$ elementos distintos hay $n!$ entradas posibles, y cada una necesita una hoja distinta, porque requiere una permutación de salida distinta. Un árbol binario de altura $h$ tiene a lo más $2^h$ hojas, así que $2^h \ge n!$ y $h \ge \lg(n!)$. Como $n!$ tiene al menos $n/2$ factores $\ge n/2$, $\lg(n!) \ge \frac n2\lg\frac n2 = \Omega(n\lg n)$. La altura es el peor número de comparaciones. Counting y radix no contradicen esto porque no comparan: usan la clave como índice.

### ¿Cuándo usarías heapsort, quicksort o mergesort? Da un criterio para cada uno.
Respuesta modelo: quicksort (pivote aleatorio o mediana de 3, partición en 3 vías) cuando importa la velocidad media: es in-place, secuencial en memoria y con constantes pequeñas; su peor caso $\Theta(n^2)$ es muy improbable con pivote aleatorio. Mergesort cuando necesito estabilidad (ordenar registros por varias claves), una garantía de $\Theta(n\lg n)$, o ordenar listas enlazadas o datos externos que no caben en memoria; el costo es $\Theta(n)$ de memoria extra. Heapsort cuando necesito el peor caso $\Theta(n\lg n)$ con $O(1)$ de memoria (sistemas embebidos, tiempo real), aceptando que no es estable y que es más lento en la práctica. En la práctica las bibliotecas combinan: introsort (quicksort con respaldo de heapsort) y mezclas con inserción para tamaños pequeños.
