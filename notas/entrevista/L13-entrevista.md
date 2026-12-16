# L13 — Entrevista: Tries y árboles de rangos

## Resumen

**Definiciones**
- **Trie:** árbol donde **cada nodo es un prefijo**. La raíz es la cadena vacía; el hijo por la letra $c$ es el prefijo más $c$. Un nodo se marca *fin* si su prefijo es una palabra.
- **Contador por nodo:** `cuenta` = cuántas palabras tienen ese prefijo. Da `count_with_prefix` en $O(\lvert p\rvert)$. Se mantiene sumando 1 al insertar y restando 1 al borrar, y al borrar se **poda** lo que queda en 0.
- **Consulta de rango:** un arreglo $a[0..n)$ que cambia y preguntas sobre $[l,r)$ (suma, mínimo…). El compromiso es consulta contra actualización.
- **Operación invertible:** la suma lo es (`P[r] - P[l]`); el mínimo no. Esa diferencia decide entre Fenwick y árbol de segmentos.
- **Fenwick (BIT):** arreglo `bit[1..n]`, índices **desde 1**. `bit[j]` guarda la suma del bloque $(j-\text{lowbit}(j),\,j]$. $\text{lowbit}(j)$ es el bit encendido más bajo: $\text{lowbit}(12)=\text{lowbit}(1100_2)=4$, en código `j & -j`.
- **Árbol de segmentos:** cada nodo guarda $f$ de un segmento $[l,r)$, con $f$ **asociativa**. Versión iterativa: arreglo de $2n$ celdas, hojas en $t[n..2n)$, $t[i]=f(t[2i],t[2i+1])$. Sirve para cualquier $n$.

**Complejidades para saber de memoria**

```
Estructura / operación                   Costo
Trie: insert, contains, erase, prefijo   O(L)            (no depende de n)
Trie: contar con prefijo p               O(|p|)          (con contador)
Trie: listar k palabras con prefijo p    O(|p| + subárbol)
Trie: memoria con arreglo de |Σ| hijos   Θ(|Σ|) por nodo
Sumas prefijas: consulta / actualizar    O(1) / O(n)
Fenwick: prefix_sum, add                 O(lg n) cada una
Fenwick: memoria / construir             n+1 enteros / O(n lg n) (O(n) con truco)
Árbol de segmentos: construir            O(n)
Árbol de segmentos: consulta, update     O(lg n)  (a lo más 2⌈lg n⌉ nodos)
```

```
Problema de entrevista                         Herramienta
autocompletar, palabras con prefijo            trie (+ DFS desde el nodo del prefijo)
range sum query con updates (LC 307)           Fenwick o árbol de segmentos
count of smaller numbers after self (LC 315)   Fenwick sobre valores, recorrer de derecha a izquierda
prefijo común más largo de n cadenas           escaneo vertical O(S); trie solo si hay muchas consultas
mínimo/máximo de rango con updates             árbol de segmentos
```

**Cómo funciona**
- **Fenwick, prefijo:** `j ← i; mientras j > 0: s += bit[j]; j -= lowbit(j)`. Cada paso apaga un bit de $j$, así que son tantas vueltas como unos tiene $i$.
- **Fenwick, actualizar:** `j ← i+1; mientras j ≤ n: bit[j] += δ; j += lowbit(j)`. El lowbit al menos se duplica en cada paso: $\le\lg n+1$ celdas.
- **Segmentos, consulta:** `l += n; r += n`; mientras `l < r`: si `l` es impar, toma `t[l]` y `l++`; si `r` es impar, `r--` y toma `t[r]`; luego `l/=2; r/=2`. Un hijo derecho en el borde izquierdo no se puede cubrir por su padre, por eso se toma solo.
- **Segmentos, actualizar:** cambia la hoja $n+i$ y recalcula los ancestros hasta la raíz.

**Las 5 trampas clásicas**
1. **Fenwick con índices desde 0:** $\text{lowbit}(0)=0$, el ciclo de `add` no avanza y no termina. Por eso el índice interno es $i+1$.
2. **Fenwick para el mínimo:** no sirve para consultar un rango, porque necesita restar y el mínimo no tiene inverso.
3. **`prefix_sum(i)` es semiabierta:** suma $a[0..i)$, sin $a_i$. Revisa `prefix_sum(0) == 0`.
4. **Suponer $n$ potencia de 2** en el árbol de segmentos iterativo: con $2n$ celdas funciona para cualquier $n$.
5. **Trie: borrar sin podar** deja nodos inútiles, y **contar recorriendo el subárbol** en vez de usar el contador cuesta mucho más que $O(\lvert p\rvert)$.

**Cómo lo dices en la entrevista**
«Para prefijos uso un trie: insertar y buscar cuestan $O(L)$, la longitud de la palabra, sin importar cuántas palabras haya. Para sumas de rango con actualizaciones puntuales uso un árbol de Fenwick: consulta y actualización en $O(\lg n)$, con poco código. Si la operación no es invertible, como el mínimo, uso un árbol de segmentos, que acepta cualquier operación asociativa en $O(\lg n)$. Y si el arreglo no cambia, un arreglo de sumas prefijas responde en $O(1)$.»

## Preguntas

### Un trie guarda $n$ palabras. ¿Cuánto cuesta `contains(w)`, con $L=\lvert w\rvert$?
- [ ] $O(\lg n)$
- [ ] $O(L\lg n)$
- [x] $O(L)$
- [ ] $O(n)$
Por qué: se baja una letra por vez, y cada paso es $O(1)$ si los hijos están en un arreglo. El costo no depende de $n$. $O(L\lg n)$ es el costo de un AVL de cadenas: hace $\lg n$ comparaciones y cada una cuesta hasta $O(L)$. $O(n)$ sería recorrer todas las palabras. Además, recorrer los hijos en orden alfabético lista las palabras en orden lexicográfico.

### Insertas en un trie vacío las palabras `tren`, `trece`, `tres`, `tela` y `sol`. ¿Cuántos nodos tiene, contando la raíz?
Número: 14
Tolerancia: 0
Por qué: cuenta prefijos distintos, y la raíz (cadena vacía) también. De `t`: `t`, `tr`, `tre`, `tren`, `trec`, `trece`, `tres`, `te`, `tel`, `tela` son 10. De `s`: `s`, `so`, `sol` son 3. Más la raíz: $10+3+1=14$. Las palabras que comparten prefijo (`tren`, `trece`, `tres` comparten `tre`) comparten nodos: por eso el trie ahorra espacio cuando hay prefijos repetidos.

### Un trie con arreglo de 26 punteros por nodo guarda un millón de palabras aleatorias. ¿Cuál es el problema principal y cuál es la salida?
- [ ] Buscar es lento, $O(n)$; la salida es un árbol balanceado.
- [x] Memoria: cada nodo paga $\Theta(\lvert\Sigma\rvert)$ aunque tenga un solo hijo; la salida es un trie comprimido (radix) o hijos en lista o hash.
- [ ] Insertar es $O(n)$ porque hay que mover los punteros; la salida es una lista enlazada.
- [ ] Las palabras salen desordenadas; la salida es ordenarlas antes.
Por qué: un nodo con 26 punteros ocupa unos 216 bytes en 64 bits. Con palabras aleatorias de largo 10 casi no hay prefijos compartidos: hasta $10^7$ nodos, cerca de 2 GB. El tiempo no es el problema ($O(L)$). Las salidas: lista o tabla hash por nodo, $\Theta(\text{hijos})$ de memoria, o un **trie comprimido** que funde las cadenas de nodos con un solo hijo en una arista (tablas de rutas IP, autocompletado).

### En un árbol de Fenwick, ¿qué guarda `bit[12]`? (índices desde 1, $12=1100_2$)
- [ ] $a_{12}$, solo ese elemento.
- [ ] La suma de $a_1+\dots+a_{12}$.
- [x] La suma del bloque $(8,12]$, de largo $\text{lowbit}(12)=4$.
- [ ] La suma del bloque $(0,4]$, porque $\text{lowbit}(12)=4$.
Por qué: `bit[j]` guarda un bloque que **termina en $j$** y mide $\text{lowbit}(j)$. Aquí $\text{lowbit}(12)=4$, así que el bloque es $(12-4,\,12]=(8,12]$: las posiciones 9, 10, 11 y 12. El bloque no empieza en 0 (eso pasa solo con las potencias de 2: `bit[8]` cubre $(0,8]$). Para obtener la suma de $(0,12]$ se suman `bit[12]` y `bit[8]`.

### Con un árbol de Fenwick, ¿cuántas celdas visita `prefix_sum(15)`?
Número: 4
Tolerancia: 0
Por qué: $15=1111_2$. El ciclo hace $j\leftarrow j-\text{lowbit}(j)$ hasta 0: $15\to14\to12\to8\to0$. Visita las celdas 15, 14, 12 y 8: son 4, tantas como unos tiene 15 en binario. Los bloques son $(14,15]$, $(12,14]$, $(8,12]$, $(0,8]$: forman una partición de $(0,15]$. El peor caso para $n=16$ es justo $\lfloor\lg 15\rfloor+1=4$.

### Con $n=16$, llamas `add(5, δ)`, es decir, sumas a $a[5]$. ¿Cuántas celdas de `bit` se modifican?
Número: 3
Tolerancia: 0
Por qué: la posición interna es $5+1=6=110_2$. El ciclo hace $j\leftarrow j+\text{lowbit}(j)$ mientras $j\le16$: $6\to8\to16\to32$. Se modifican las celdas 6, 8 y 16, y con 32 se sale porque $32>16$. Son exactamente las celdas cuyo bloque contiene la posición 6: $(4,6]$, $(0,8]$ y $(0,16]$. Trampa: si olvidas el $+1$ y empiezas en $j=5$, visitas $5\to6\to8\to16$ (4 celdas), una de más y además equivocada.

### ¿Qué hace este código de Fenwick si lo llamas con `i = 0`?
```python
def add(bit, n, i, delta):          # a[i] += delta, con índices de a desde 0
    j = i                           # <- falta el +1
    while j <= n:
        bit[j] += delta
        j += j & -j
```
- [ ] Suma `delta` a `bit[0]` y termina normalmente.
- [ ] Lanza un error por índice fuera de rango.
- [x] Nunca termina: $0 \mathbin{\&} -0 = 0$, así que `j` no avanza.
- [ ] Suma `delta` a todas las celdas, de 0 a $n$.
Por qué: $\text{lowbit}(0)=0$ porque 0 no tiene ningún bit encendido. Entonces `j += 0` y el ciclo se repite con el mismo `j`, siempre $\le n$: bucle infinito. Por eso Fenwick trabaja con índices **desde 1** y se llama con `j = i + 1`. Para $i>0$ el código parece funcionar, pero actualiza bloques desplazados una posición: los resultados salen mal sin avisar.

### Quieres el **mínimo** de un rango $[l,r)$ con actualizaciones puntuales. ¿Por qué un Fenwick no es la herramienta, y qué usas?
- [ ] Porque el Fenwick es $O(n)$ por consulta; uso un árbol de segmentos.
- [ ] Porque el Fenwick no soporta actualizaciones; uso sumas prefijas.
- [x] Porque calcula rangos como `prefix(r) - prefix(l)` y el mínimo no se puede restar; uso un árbol de segmentos.
- [ ] Porque el Fenwick solo funciona si $n$ es potencia de 2; uso un árbol de segmentos.
Por qué: la suma es **invertible**: la suma de $[l,r)$ es la de $[0,r)$ menos la de $[0,l)$. Del mínimo de $[0,r)$ y del de $[0,l)$ no se deduce el de $[l,r)$: no hay «anti-mínimo». El Fenwick sí es $O(\lg n)$ y sí actualiza. El árbol de segmentos, en cambio, solo pide que la operación sea **asociativa**: sirve para mínimo, máximo, mcd, suma. Hay una salvedad: un Fenwick sí puede dar el mínimo de **prefijos** si las actualizaciones solo bajan valores, pero no de rangos cualesquiera.

### En el árbol de segmentos iterativo con $n=8$ (hojas en $t[8..16)$), ¿cuántos nodos examina `range_min(1, 7)`?
Número: 4
Tolerancia: 0
Por qué: empieza con $l=9$, $r=15$. $l$ es impar: toma $t[9]$ y $l=10$. $r$ es impar: $r=14$, toma $t[14]$. Sube: $l=5$, $r=7$. $l=5$ es impar: toma $t[5]$, $l=6$. $r=7$ es impar: $r=6$, toma $t[6]$. Sube: $l=3$, $r=3$ y termina. Nodos: $t[9], t[14], t[5], t[6]$, es decir, $a_1$, $a_6$, $[2,4)$ y $[4,6)$. La cota general es $2\lceil\lg n\rceil=6$.

### Este `update` de un árbol de segmentos de **suma** (hojas en $t[n+i]$) tiene un error. ¿Cuál?
```python
def update(t, n, i, v):
    i += n
    t[i] = v
    while i > 1:
        t[i // 2] = t[i] + t[i + 1]
        i //= 2
```
- [ ] Debería empezar en `i = 0` en lugar de `i += n`.
- [ ] Debería recalcular solo la raíz, no todos los ancestros.
- [x] El hermano de `i` es `i + 1` solo si `i` es par; si es impar es `i - 1`, y debe usarse `t[2*p] + t[2*p+1]`.
- [ ] El ciclo debería ser `while i > 0`, o nunca llega a la raíz.
Por qué: los hijos del nodo $p$ son $2p$ y $2p+1$. Si `i` es hijo derecho (impar), su hermano es `i - 1`, y `t[i] + t[i+1]` suma un vecino que no es su hermano, y el padre queda mal. Lo correcto: `p = i // 2; t[p] = t[2*p] + t[2*p+1]` (o `t[i] + t[i ^ 1]`). Hay que recalcular **todos** los ancestros: $O(\lg n)$. Y `while i > 1` es correcto: el nodo 1 es la raíz; $t[0]$ no se usa.

### «Range Sum Query – Mutable» (LC 307): un arreglo con `update(i, v)` y `sumRange(l, r)` muchas veces. ¿Cuál es la solución estándar y su costo?
- [ ] Sumas prefijas: `update` en $O(1)$ y `sumRange` en $O(1)$.
- [ ] Recalcular las sumas prefijas en cada `update`: `update` $O(n)$, `sumRange` $O(\lg n)$.
- [x] Fenwick o árbol de segmentos: `update` y `sumRange` en $O(\lg n)$ cada una.
- [ ] Un trie sobre los índices: $O(L)$ por operación, con $L$ = dígitos.
Por qué: con sumas prefijas, un `update` cambia hasta $n$ entradas: $O(n)$ (y la consulta sería $O(1)$, no $O(\lg n)$). Fenwick lo resuelve con `add(i, v - a[i])` (hay que guardar el arreglo para conocer el viejo valor) y `prefix_sum(r+1) - prefix_sum(l)`. El árbol de segmentos hace lo mismo con un poco más de código. Si en la entrevista piden «también el máximo», cambias a árbol de segmentos.

### «Longest Common Prefix» (LC 14): dadas $n$ cadenas con $S$ letras en total, quieres su prefijo común más largo, una sola vez. ¿Qué dices?
- [ ] Uso un trie: es la única forma de hacerlo en menos de $O(S\lg n)$.
- [ ] Ordeno las cadenas y comparo todas contra todas: $O(n^2)$.
- [x] Comparo letra por letra todas las cadenas (escaneo vertical): $O(S)$ y sin estructura. Con un trie sería lo mismo: bajar mientras el nodo tenga un solo hijo y no sea fin de palabra.
- [ ] Uso un árbol de segmentos con el mínimo de las longitudes.
Por qué: el escaneo vertical recorre a lo más $S$ letras: óptimo, y con $O(1)$ de memoria extra. El trie también da $O(S)$ al construirlo, pero gasta memoria y no mejora el tiempo. El trie conviene cuando hay **muchas consultas** sobre el mismo conjunto. Cuidado con la condición de parada: el prefijo común termina cuando un nodo tiene más de un hijo **o** es fin de una palabra (por ejemplo, con `a` y `ab`, el prefijo es `a`).

### Explica cómo implementarías un autocompletado (las $k$ palabras que empiezan con un prefijo $p$) con un trie, y cuánto cuesta.
Respuesta modelo: inserto todas las palabras en el trie, marcando el nodo final de cada una. Para una consulta bajo por las letras de $p$ hasta su nodo, en $O(\lvert p\rvert)$; si en algún punto falta el hijo, no hay palabras con ese prefijo. Desde ese nodo hago un DFS visitando los hijos en orden alfabético, y voy anotando cada nodo marcado como fin; paro cuando llevo $k$. Como el orden de los hijos es el alfabético, salen en orden lexicográfico. El costo es $O(\lvert p\rvert+\text{lo que recorro})$, que es $O(\lvert p\rvert + k\cdot L)$ si cada palabra tiene a lo más $L$ letras. Si hay que ordenar por popularidad, guardo en cada nodo las mejores $k$ palabras de su subárbol, a cambio de más memoria.

### «Count of Smaller Numbers After Self» (LC 315): para cada $a_i$, cuenta cuántos $a_j$ con $j>i$ cumplen $a_j<a_i$. Explica una solución en $O(n\lg n)$ y por qué funciona.
Respuesta modelo: comprimo los valores a rangos $0..m-1$ (por ejemplo, ordenándolos y quitando repetidos) y uso un árbol de Fenwick **indexado por valor**, que guarda cuántas veces ha aparecido cada valor. Recorro el arreglo de **derecha a izquierda**. Para cada $a_i$, el número de menores a su derecha es `prefix_sum(rango(a_i))`, es decir, cuántos valores menores ya insertados hay; luego hago `add(rango(a_i), 1)`. Cuando proceso $i$, el Fenwick contiene justo los elementos de la derecha, por eso va de derecha a izquierda. Cada elemento cuesta dos operaciones de $O(\lg n)$, y la compresión es $O(n\lg n)$: total $O(n\lg n)$. Un árbol de segmentos o un merge sort que cuenta inversiones dan el mismo costo.

### Un compañero dice: «Para todo uso un árbol de segmentos, el Fenwick sobra». ¿Qué le respondes? Da un argumento a favor del Fenwick y un caso donde el árbol de segmentos es obligatorio.
Respuesta modelo: el árbol de segmentos es más general, pero el Fenwick es mejor cuando basta: usa exactamente $n+1$ enteros contra $2n$, son unas 5 líneas de código y la constante es menor, así que hay menos lugares donde equivocarse en una entrevista. Mientras la operación sea **invertible** (suma, xor) y las actualizaciones sean puntuales, Fenwick gana. El árbol de segmentos es obligatorio cuando la operación **no** es invertible: mínimo, máximo, mcd, porque no se puede calcular `prefix(r) - prefix(l)`. También cuando hay actualizaciones de **intervalos** completos: ahí uso propagación perezosa, que el Fenwick simple no hace. Mi regla: suma con updates puntuales, Fenwick; cualquier otra operación asociativa, árbol de segmentos; sin updates y suma, sumas prefijas.
