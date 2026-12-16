# L06 — Entrevista: Colas de prioridad y heaps

## Resumen

**Definiciones**
- **Cola de prioridad:** TAD con `push(x)`, `top()` (el mejor, sin quitarlo), `pop()` (quita el mejor) y `build(a)`. En el curso, el mejor es el **mínimo**.
- **Heap binario:** árbol binario *casi completo* guardado en un arreglo $a[0..n)$. Niveles llenos salvo quizá el último, que se llena de izquierda a derecha.
- **Índices (base 0):** $\text{padre}(i)=\lfloor (i-1)/2\rfloor$, $\text{izq}(i)=2i+1$, $\text{der}(i)=2i+2$.
- **Invariante (min-heap):** para todo $i>0$, $a[\text{padre}(i)] \le a[i]$. No hay orden entre hermanos.
- **Altura** con $n$ nodos: $\lfloor\lg n\rfloor$. Hojas: los índices $\ge\lfloor n/2\rfloor$.

**Complejidades para saber de memoria**

```
Estructura            push        top      pop         build
Arreglo sin ordenar   O(1) am.    Θ(n)     Θ(n)        O(n)
Arreglo ordenado      Θ(n)        O(1)     O(1)        O(n lg n)
Heap binario          O(lg n)     O(1)     O(lg n)     O(n)
Heapsort              Θ(n lg n) peor caso, O(1) extra, no estable
```

```
Problema con heap                    Costo        Memoria
top-k de n elementos (min-heap k)    O(n lg k)    O(k)
mezclar k listas, N en total         O(N lg k)    O(k)
mediana en línea (2 heaps)           O(lg n) por inserción, O(1) por consulta
decrease_key (heap indexado)         O(lg n)  (necesita pos[id])
```

**Cómo funciona**
- `sift_up(i)`: mientras $a[i] < a[\text{padre}]$, intercambia y sube. $\le\lfloor\lg n\rfloor$ pasos.
- `sift_down(i)`: intercambia con el hijo **menor** mientras sea menor que $a[i]$. Hasta 2 comparaciones por nivel.
- `push`: agrega al final y `sift_up`. `pop`: mueve el último a la raíz y `sift_down(0)`.
- **build-heap:** `sift_down(i)` para $i=\lfloor n/2\rfloor-1,\dots,0$. Cuesta $\le 2n$ comparaciones: $O(n)$. Un nodo de altura $h$ cuesta $O(h)$, y la mitad de los nodos son hojas.

**Las 5 trampas clásicas**
1. Build-heap es $O(n)$, **no** $O(n\lg n)$. En cambio, $n$ `push` sí cuestan $\Theta(n\lg n)$ en el peor caso.
2. En `sift_down`, hay que bajar con el hijo **menor** (en un min-heap), y revisar que el hijo derecho exista.
3. Top-$k$ **mayores** se hace con un **min**-heap de tamaño $k$, no con un max-heap.
4. El máximo de un min-heap no está en la raíz ni en un lugar fijo: está en alguna hoja y encontrarlo cuesta $\Theta(n)$.
5. `std::priority_queue` (C++), `BinaryHeap` (Rust) son **max**-heaps; `heapq` de Python es **min**-heap. Para invertir: `greater<T>`, `Reverse<T>` o negar el valor.

**Cómo lo dices en la entrevista**
«Un heap binario es un árbol casi completo guardado en un arreglo, con padre menor que hijos. Da $O(1)$ para el mínimo y $O(\lg n)$ para insertar y extraer; construirlo de golpe es $O(n)$ porque la mayoría de los nodos están cerca de las hojas. Para los $k$ mayores de un flujo uso un min-heap de tamaño $k$ y gasto $O(n\lg k)$ con $O(k)$ de memoria; para la mediana en línea, un max-heap con la mitad baja y un min-heap con la alta.»

## Preguntas

### ¿Cuál es la altura de un heap binario con $n=1000$ nodos?
Número: 9
Tolerancia: 0
Por qué: la altura de un árbol casi completo de $n$ nodos es $\lfloor\lg n\rfloor$. Con $\lg 1000 \approx 9.97$, la altura es 9. Comprobación: los niveles $0..8$ tienen $2^9-1 = 511$ nodos, y los $489$ restantes caben en el nivel 9, que admite hasta $512$. Por eso `push` y `pop` hacen a lo más unos 10 pasos con mil elementos.

### Min-heap $\langle 1,3,2,7,4,5,6\rangle$. Haces `pop()`: el último (6) pasa a la raíz y se hace `sift_down(0)`. ¿Cuántos intercambios se hacen?
Número: 2
Tolerancia: 0
Por qué: tras mover el 6, el arreglo es $\langle 6,3,2,7,4,5\rangle$. La raíz 6 tiene hijos 3 y 2; baja con el menor (2) y queda $\langle 2,3,6,7,4,5\rangle$. Ahora el 6 está en el índice 2, que tiene un único hijo, el índice 5 (valor 5; el índice 6 ya no existe): $5<6$, intercambio. Queda $\langle 2,3,5,7,4,6\rangle$. El 6 ya es hoja. Total: 2 intercambios.

### Al min-heap $\langle 1,3,2,7,4,5,6\rangle$ le haces `push(0)`. ¿Cuántos intercambios hace `sift_up`?
Número: 3
Tolerancia: 0
Por qué: el 0 entra en el índice 7, con padre $\lfloor 6/2\rfloor = 3$ (valor 7): intercambio. Pasa al índice 3, con padre 1 (valor 3): intercambio. Pasa al índice 1, con padre 0 (valor 1): intercambio. Queda como raíz: $\langle 0,1,2,3,4,5,6,7\rangle$. Son 3 intercambios, que es la altura del heap resultante ($\lfloor\lg 8\rfloor = 3$): el peor caso de `sift_up`.

### Para construir un heap con `build-heap` sobre un arreglo de $n=10$ elementos, ¿con qué índice empieza el ciclo (el primero en el que se llama `sift_down`)?
Número: 4
Tolerancia: 0
Por qué: empieza en $\lfloor n/2\rfloor - 1 = 5-1 = 4$ y baja hasta 0. Los índices $5..9$ son hojas (el hijo izquierdo de 5 sería 11, fuera del arreglo): ya son heaps y `sift_down` no haría nada. Empezar en $n-1$ solo desperdicia llamadas. Empezar en 0 hacia arriba es incorrecto: `sift_down` exige que los subárboles de los hijos ya sean heaps.

### ¿Cuánto cuesta construir un heap a partir de un arreglo de $n$ elementos con `build-heap` (sift-down desde $\lfloor n/2\rfloor-1$ hasta 0)?
- [ ] $\Theta(n\lg n)$: $n/2$ llamadas a `sift_down` de $O(\lg n)$ cada una.
- [x] $\Theta(n)$: a lo más $2n$ comparaciones.
- [ ] $\Theta(\lg n)$: solo hay que arreglar la raíz.
- [ ] $\Theta(n^2)$ en el peor caso.
Por qué: la cuenta «$n/2\times\lg n$» es una cota válida pero floja. Un `sift_down` desde un nodo de altura $h$ cuesta $O(h)$, y hay a lo más $\lceil n/2^{h+1}\rceil$ nodos de altura $h$. La suma $\sum_h \frac{n}{2^{h+1}}h = O(n)$, porque $\sum h/2^h = 2$. Intuición: la mitad de los nodos son hojas y no cuestan nada, un cuarto cuesta 1 nivel, y solo la raíz paga $\lg n$. Con $n$ `push` el costo sí es $\Theta(n\lg n)$, porque los últimos $n/2$ nodos se insertan abajo y pueden subir $\lg n$ niveles.

### ¿Con qué entrada hacen $n$ `push` consecutivos el peor trabajo en un min-heap?
- [ ] Con la entrada ascendente: $1,2,3,\dots$
- [x] Con la entrada descendente: $n,n-1,\dots,1$
- [ ] Con todos los elementos iguales.
- [ ] Todas hacen lo mismo: $\Theta(n\lg n)$ siempre.
Por qué: con la entrada descendente cada elemento nuevo es el menor visto hasta ahora y sube hasta la raíz: $\lfloor\lg(k+1)\rfloor$ intercambios para el $k$-ésimo. Con la ascendente, cada nuevo elemento es mayor que su padre y no sube: $\Theta(n)$ en total. Con iguales, la comparación estricta tampoco sube. Moraleja: el costo de $n$ `push` depende de la entrada, de $\Theta(n)$ a $\Theta(n\lg n)$.

### ¿Cuál de estos arreglos es un min-heap válido?
- [ ] $\langle 1,3,2,2,4\rangle$
- [ ] $\langle 1,5,2,6,7,3,1\rangle$
- [x] $\langle 2,4,3,5,9,3,8\rangle$
- [ ] $\langle 9,7,8,3,4,1,2\rangle$
Por qué: se revisa cada nodo contra su padre. En $\langle 1,3,2,2,4\rangle$, el índice 3 (valor 2) tiene padre el índice 1 (valor 3): $3>2$, viola. En $\langle 1,5,2,6,7,3,1\rangle$, el índice 6 (valor 1) tiene padre el índice 2 (valor 2): viola, aunque la raíz sea la menor. El cuarto es un max-heap, no un min-heap. El tercero cumple todo (el índice 5 vale 3 con padre 2 de valor 3: se permite igual). No basta con mirar la raíz ni los hermanos.

### ¿Dónde puede estar el **máximo** de un min-heap, y cuánto cuesta encontrarlo?
- [ ] En la raíz; $O(1)$.
- [ ] En el último elemento del arreglo; $O(1)$.
- [x] En alguna hoja; $\Theta(n)$, porque no hay orden entre las hojas.
- [ ] En el hijo derecho de la raíz; $O(1)$.
Por qué: si un nodo tuviera un hijo, el hijo sería $\ge$ él, así que el máximo no puede tener hijos: es una hoja. Hay unas $n/2$ hojas, sin orden entre ellas, y el máximo puede ser cualquiera. El último elemento del arreglo es solo una hoja más. Si necesitas mínimo *y* máximo con rapidez, necesitas otra estructura (por ejemplo, un árbol balanceado).

### Quieres los 100 **mayores** de entre mil millones de números que llegan en un flujo. ¿Qué haces?
- [ ] Un max-heap con todos los números; sacar 100.
- [ ] Un max-heap de tamaño 100: se inserta cada número y se saca el máximo si pasa de 100.
- [x] Un min-heap de tamaño 100: si llega uno mayor que la cima, se saca la cima y se inserta el nuevo.
- [ ] Ordenar todos y tomar los últimos 100.
Por qué: los $k$ mayores vistos hasta ahora están en el heap, y la cima del min-heap es el menor de ellos: el umbral que hay que superar para entrar. Cada elemento cuesta $O(\lg k)$, total $O(n\lg k)$ y memoria $O(k)$. El max-heap de tamaño 100 haría lo contrario: expulsaría el mayor y se quedaría con los 100 menores. Ordenar cuesta $O(n\lg n)$ y guardar todo; con un flujo grande, ni cabe.

### Tienes $k$ listas ordenadas con $N$ elementos en total. Mezclarlas en una sola con un heap con el frente de cada lista cuesta…
- [ ] $O(N\lg N)$
- [x] $O(N\lg k)$
- [ ] $O(Nk)$
- [ ] $O(N + k)$
Por qué: el heap guarda a lo más un elemento por lista, así que tiene tamaño $\le k$. Cada uno de los $N$ elementos entra y sale una vez, a $O(\lg k)$ cada vez. Comparado con la mezcla de a dos listas, repetida $k-1$ veces, que cuesta $O(Nk)$ en el peor caso. Es la fase de mezcla del ordenamiento externo. Para $k=2$ se reduce al `merge` de mergesort.

### Un `sift_down` en un min-heap compara con el hijo izquierdo siempre y baja si es menor que $a[i]$. ¿Qué falla?
- [ ] Nada: el resultado es un heap igualmente.
- [ ] Solo es más lento, pero es correcto.
- [x] Puede dejar al hijo derecho menor que su nuevo padre: se viola el invariante.
- [ ] Se queda en un ciclo infinito.
Por qué: ejemplo con raíz 5, hijo izquierdo 4 y derecho 1. Comparar solo con el izquierdo baja el 5 al intercambiarlo con 4: el 4 sube y queda como padre del 1, con $4>1$. Hay que subir el **menor** de los dos hijos (aquí el 1), que es menor que el otro y que el viejo $a[i]$. Y si solo existe el hijo izquierdo, hay que verificar `c + 1 < n` antes de leer el derecho.

### Para la mediana de un flujo con dos heaps, ¿qué heaps se usan y cuánto cuesta consultar la mediana?
- [ ] Dos min-heaps; $O(\lg n)$ por consulta.
- [x] Un max-heap con la mitad menor y un min-heap con la mitad mayor; $O(1)$ por consulta.
- [ ] Un min-heap con la mitad menor y un max-heap con la mitad mayor; $O(1)$.
- [ ] Un solo heap con todos los números; $O(n)$ por consulta.
Por qué: la mediana está en la frontera entre las dos mitades. La cima del max-heap es el mayor de la mitad baja, y la del min-heap es el menor de la alta: justo los dos elementos centrales. Si los tamaños difieren en a lo más 1, la mediana es una de las cimas (o su promedio). Con la combinación invertida, las cimas serían los extremos y no el centro. Cada inserción cuesta $O(\lg n)$.

### Explica cómo encontrar los $k$ elementos más grandes de un flujo de $n$ números con un heap. ¿Qué heap usas, de qué tamaño y qué costo tiene?
Respuesta modelo: uso un **min**-heap de tamaño a lo más $k$. Para cada número $x$: si el heap tiene menos de $k$ elementos, lo inserto; si no, comparo con la cima (el menor de los $k$ guardados) y, si $x$ es mayor, saco la cima e inserto $x$. El invariante es que el heap contiene los $k$ mayores vistos hasta ahora, y su cima es el umbral para entrar. Cada elemento cuesta $O(\lg k)$: total $O(n\lg k)$ de tiempo y $O(k)$ de memoria, sin guardar todo el flujo. Ordenar costaría $O(n\lg n)$ y $\Theta(n)$ de memoria. Un max-heap sería incorrecto porque expulsaría justo los elementos que quiero conservar.

### Explica cómo mantener la mediana de un flujo de números y por qué funciona.
Respuesta modelo: uso dos heaps: un max-heap `bajos` con la mitad menor y un min-heap `altos` con la mitad mayor, manteniendo que los tamaños difieran en a lo más 1 y que todo elemento de `bajos` sea $\le$ todo elemento de `altos`. Para insertar $x$, lo meto en el heap que le corresponde según la cima, y si los tamaños se desbalancean paso la cima de uno al otro. La mediana es la cima del heap más grande, o el promedio de las dos cimas si tienen igual tamaño. Insertar cuesta $O(\lg n)$ y consultar $O(1)$. Funciona porque las cimas son los elementos centrales del orden.

### Explica con tus palabras por qué `build-heap` es $O(n)$ y no $O(n\lg n)$, y qué diferencia tiene con hacer $n$ `push`.
Respuesta modelo: `build-heap` recorre los nodos internos de abajo hacia arriba llamando a `sift_down`. El costo de `sift_down` es proporcional a la **altura** del nodo, no a la profundidad del árbol: la mitad de los nodos son hojas (costo 0), un cuarto tiene altura 1, un octavo altura 2, y así. La suma es $\sum_h \frac{n}{2^{h+1}}\,h = O(n)$ porque $\sum h/2^h = 2$; en concreto, a lo más $2n$ comparaciones. Con $n$ `push`, cada elemento sube desde su posición: los $n/2$ últimos están en el fondo y pueden subir $\lg n$ niveles, así que el peor caso es $\Theta(n\lg n)$. La diferencia es que `sift_down` paga poco donde hay muchos nodos, y `sift_up` paga mucho donde hay muchos nodos.
