# L08 — Entrevista: Árboles aumentados y estadísticos de orden

## Resumen

**Definiciones**
- **Aumentar** un árbol es guardar en cada nodo un campo extra $f(x)$ que resume su subárbol (tamaño, suma, mínimo, máximo…).
- **$k$-ésimo estadístico de orden** (`select(k)`): el $k$-ésimo menor elemento. En el curso es **0-indexado**: `select(0)` es el mínimo.
- **Rango** (`rank(c)`): el número de claves **estrictamente menores** que $c$. Funciona aunque $c$ no esté en el conjunto. Si $x$ está, `select(rank(x)) == x`.
- **`size(x)`**: número de nodos del subárbol de $x$ ($0$ para el vacío). Se recalcula con `size = 1 + size(izq) + size(der)`.
- **Teorema de aumentación:** si $f(x)$ se calcula en $O(1)$ desde `x.key`, $f(\text{izq})$ y $f(\text{der})$, se mantiene en un AVL o rojinegro sin cambiar el costo $O(\lg n)$ de `insert` y `erase`.
- **Treap:** BST por clave y heap (máximo) por prioridad aleatoria. Con claves y prioridades distintas, la forma es única.

**Complejidades para saber de memoria**

```
Estructura              insert      select(k)   rank(x)
Arreglo ordenado        Θ(n)        O(1)        O(lg n)
Arreglo sin ordenar     O(1)        O(n) esp.   Θ(n)
AVL sin aumentar        O(lg n)     Θ(n)        Θ(n)
AVL aumentado (size)    O(lg n)     O(lg n)     O(lg n)
```

```
Pregunta                               Cómo                      Costo
¿cuántas claves hay en [a, b)?         rank(b) - rank(a)         O(lg n)
mediana / percentil de un flujo        select(n/2), select(p·n)  O(lg n)
k-ésimo mayor (0-indexado: select)     select(n - k)             O(lg n)
inversiones de una secuencia           i - rank(x) por elemento  O(n lg n)
¿algún intervalo cruza [a, b]?         max_fin en cada nodo      O(lg n)
treap: altura esperada                 2 ln n por nodo           O(lg n) esp.
splay: cualquier m accesos             (m + n) lg n              amortizado
```

**Cómo funciona**
- `select(k)`: sea $r=\text{size}(\text{izq})$. Si $k<r$, a la izquierda. Si $k=r$, es este nodo. Si $k>r$, a la derecha con $k\leftarrow k-r-1$.
- `rank(c)`: baja acumulando. Si `x.key < c`, suma `size(izq) + 1` y va a la derecha; si no, va a la izquierda.
- **Rotación:** recalcula primero el nodo que **baja** y después el que **sube**. Los subárboles colgados no cambian por dentro.
- **Inserción y borrado:** recalcula cada nodo del camino **al volver** de la recursión, cuando sus hijos ya están actualizados.
- **Árbol de intervalos:** ordenado por el extremo izquierdo; cada nodo guarda `max_fin`. Si el subárbol izquierdo tiene `max_fin` $\ge a$, ve a la izquierda; si no, a la derecha.

**Las 5 trampas clásicas**
1. En `select`, al bajar a la derecha se resta $r+1$, **no** solo $r$.
2. En `rank`, las claves **iguales** no cuentan: la comparación es `<`, no `<=`.
3. Recalcular `size` en el padre **antes** que en el hijo durante una rotación: el padre suma un tamaño viejo.
4. No todo campo se puede aumentar. La **profundidad** depende de los ancestros, y el **rango guardado** en cada nodo cambia en todos si insertas un mínimo: $\Theta(n)$.
5. `select` y `rank` sobre un BST **sin balancear** no dan $O(\lg n)$: el costo es $O(h)$, y $h$ puede ser $n$.

**Cómo lo dices en la entrevista**
«Para el $k$-ésimo elemento con inserciones, aumento un árbol balanceado con el tamaño del subárbol en cada nodo. Ese campo se calcula con los dos hijos, así que lo mantengo en las rotaciones sin cambiar el $O(\lg n)$. Con él, `select` baja comparando $k$ con el tamaño del hijo izquierdo, y `rank` suma los tamaños de lo que deja atrás: ambos cuestan $O(\lg n)$. Contar claves en un rango es `rank(b) - rank(a)`.»

## Preguntas

### Un árbol balanceado tiene la raíz con `size` 15 y su subárbol izquierdo con `size` 7. Llamas `select(10)`. Al bajar al subárbol derecho, ¿con qué valor de $k$ sigues buscando?
Número: 2
Tolerancia: 0
Por qué: en la raíz, $r=\text{size}(\text{izq})=7$ y $k=10>7$, así que la respuesta está a la derecha. A la izquierda hay $7$ elementos y la raíz es uno más: $r+1=8$ elementos son menores que todo el subárbol derecho. Entonces el elemento buscado es el $10-7-1=2$ del subárbol derecho (0-indexado). Si solo restaras $r$, buscarías el 3 y devolverías el elemento siguiente: es la trampa más común.

### Las claves $0,10,20,\dots,140$ están en un árbol balanceado con `size`. ¿Cuánto devuelve `rank(135)`?
Número: 14
Tolerancia: 0
Por qué: `rank(c)` cuenta las claves estrictamente menores que $c$, y $c$ **no** tiene que estar en el árbol. Las claves menores que 135 son $0,10,\dots,130$: son 14. El algoritmo llega a ese resultado en $O(\lg n)$, sumando `size(izq) + 1` cada vez que baja a la derecha. Si $c$ fuera mayor que todas, devolvería $n=15$; si fuera menor que todas, $0$.

### Con las mismas claves $0,10,\dots,140$, ¿cuántas están en el rango $[30,100)$? Usa `rank(100) - rank(30)`.
Número: 7
Tolerancia: 0
Por qué: `rank(100)` es 10 (las claves $0,\dots,90$) y `rank(30)` es 3 (las claves $0,10,20$). La resta deja las claves $30,40,\dots,90$: son 7. Cada `rank` cuesta $O(\lg n)$, así que contar un rango cuesta $O(\lg n)$ y no $O(n)$. Ojo con los extremos: la resta cuenta $[a,b)$, que incluye $a$ y excluye $b$.

### Cuentas inversiones con un árbol de estadísticos de orden: para cada elemento $x$ de la secuencia, cuántos de los ya vistos son mayores, que es `i - (número de vistos ≤ x)`. En $\langle 5,2,6,1,3\rangle$, ¿cuántas inversiones hay en total?
Número: 6
Tolerancia: 0
Por qué: se recorre de izquierda a derecha. El 5 no tiene vistos: 0. El 2 tiene vistos $\{5\}$: 1 mayor. El 6 tiene vistos $\{5,2\}$: 0. El 1 tiene vistos $\{5,2,6\}$: 3 mayores. El 3 tiene vistos $\{5,2,6,1\}$: $5$ y $6$ son mayores, 2. Suma: $0+1+0+3+2=6$. Son los pares $(5,2),(5,1),(5,3),(2,1),(6,1),(6,3)$. Con un AVL aumentado cada elemento cuesta $O(\lg n)$ y el total es $O(n\lg n)$, igual que el método de mergesort.

### ¿Qué hace falta para que `select(k)` cueste $O(\lg n)$ en un árbol de búsqueda?
- [ ] Solo guardar `size` en cada nodo; el árbol puede ser cualquier BST.
- [x] Guardar `size` en cada nodo **y** que el árbol esté balanceado (AVL, rojinegro, treap).
- [ ] Guardar el rango de cada nodo en el nodo.
- [ ] Nada: el recorrido in-order ya lo hace en $O(\lg n)$.
Por qué: `select` baja un nivel por iteración, así que cuesta $O(h)$. Con `size` pero sin balance, $h$ puede ser $n$ (por ejemplo, claves insertadas en orden) y `select` sería $\Theta(n)$. El recorrido in-order es $\Theta(n)$ en el peor caso, no $O(\lg n)$. El rango explícito por nodo no sirve: insertar un mínimo lo cambia en todos los nodos. Las dos piezas van juntas: el campo da la guía y el balance da la altura.

### ¿Cuál de estos campos **no** se puede mantener en un AVL con el teorema de aumentación sin perder el $O(\lg n)$?
- [ ] La suma de las claves del subárbol.
- [ ] El mínimo de las claves del subárbol.
- [x] La profundidad del nodo (su distancia a la raíz).
- [ ] El tamaño del subárbol.
Por qué: el teorema exige que el campo se calcule desde `x.key` y los campos de los dos hijos. Suma, mínimo y tamaño cumplen: `suma = key + suma(izq) + suma(der)`. La profundidad depende de los **ancestros**, no del subárbol: una rotación arriba de un nodo cambia la profundidad de todos sus descendientes, que pueden ser $\Theta(n)$. Regla práctica: si el campo mira hacia arriba, no sirve; si resume hacia abajo, sí.

### Rotas a la derecha en $y$ (sube $x$, que era su hijo izquierdo). El campo `size` ya estaba bien antes de rotar. ¿En qué orden se recalculan?
- [ ] Primero $x$ (el que sube) y después $y$.
- [ ] Solo $x$: $y$ conserva su tamaño.
- [ ] Da igual el orden, mientras se recalculen los dos.
- [x] Primero $y$ (el que baja) y después $x$ (el que sube).
Por qué: después de la rotación, $y$ es hijo de $x$. El tamaño de $x$ suma el de $y$, así que $y$ debe estar listo antes. Si recalculas $x$ primero, suma un `size(y)` **viejo** y el campo queda mal, sin que nada falle de inmediato. Los subárboles colgados ($A$, $B$, $C$) no cambian por dentro, así que dos recálculos de $O(1)$ bastan. El tamaño de $y$ sí cambia: ya no incluye a $x$ ni al subárbol izquierdo de $x$.

### ¿Qué devuelve esta versión de `rank` con el árbol balanceado de las claves $0,10,\dots,140$ al llamarla con `c = 70`?
```c
int rank_malo(int x, int c) {
    int acum = 0;
    while (x >= 0) {
        if (clave[x] <= c) { acum += sz(izq[x]) + 1; x = der[x]; }
        else x = izq[x];
    }
    return acum;
}
```
- [ ] 7, el número de claves menores que 70.
- [x] 8: cuenta también la clave 70, porque usa `<=`.
- [ ] 15, el tamaño del árbol.
- [ ] 6: se salta la clave 70 y la anterior.
Por qué: el `rank` correcto usa `<` y devuelve 7 (las claves $0,\dots,60$). Con `<=`, el nodo 70 también suma `size(izq) + 1` y el resultado es 8: cuenta las claves $\le c$. Esa es otra función, y se usa a propósito en algunos problemas (como las inversiones con elementos repetidos), pero no es `rank` del curso. Con claves **distintas** y $c$ fuera del árbol las dos versiones coinciden, y por eso el error se esconde en las pruebas fáciles.

### Quieres contar cuántos números **estrictamente menores** que $x$ hay entre los que ya llegaron en un flujo, para cada $x$ que llega. ¿Cuál es la mejor opción?
- [ ] Un arreglo sin ordenar y un recorrido lineal por consulta: $O(n)$.
- [ ] Un arreglo ordenado con inserción en su lugar: $\Theta(n)$ por inserción.
- [x] Un árbol balanceado con `size`: `rank(x)` y luego `insert(x)`, $O(\lg n)$ cada uno.
- [ ] Un heap: la raíz cuenta cuántos son menores.
Por qué: es el problema «contar menores a la derecha», pregunta clásica de entrevista. El arreglo sin ordenar paga $O(n)$ por consulta ($O(n^2)$ en total). El ordenado hace la búsqueda en $O(\lg n)$, pero insertar mueve elementos: $\Theta(n)$. Un heap solo da el mínimo (o el máximo) y no cuenta nada. El árbol aumentado hace las dos operaciones en $O(\lg n)$; total $O(n\lg n)$. Con valores repetidos hay que definir si cuentan las claves iguales, y eso cambia `<` por `<=`.

### Un flujo de números crece sin parar y te piden, en cualquier momento, el $k$-ésimo mayor (con $k$ variable). ¿Qué usas?
- [ ] Un min-heap de tamaño $k$: sirve para cualquier $k$ a la vez.
- [ ] Un arreglo ordenado: $O(1)$ por consulta y $O(\lg n)$ por inserción.
- [x] Un árbol balanceado con `size`: el $k$-ésimo mayor es `select(n - k)` (con $k=1$ el máximo), $O(\lg n)$.
- [ ] Una tabla hash: cada consulta cuesta $O(1)$.
Por qué: un min-heap de tamaño $k$ resuelve el caso en que $k$ es **fijo** (la cima es el $k$-ésimo mayor). Si $k$ cambia entre consultas, el heap tiene que reconstruirse. El arreglo ordenado tiene consulta $O(1)$, pero insertar mueve $\Theta(n)$ elementos. La tabla hash no guarda orden. El árbol con `size` soporta insertar y consultar cualquier $k$ en $O(\lg n)$. Trampa de índices: con 0-indexado, el $k$-ésimo mayor (1-indexado) es `select(n - k)`.

### En un treap, ¿qué dos invariantes cumplen las claves y las prioridades, y qué hace que su altura sea $O(\lg n)$?
- [ ] Es un BST por prioridad y un heap por clave; la altura es $O(\lg n)$ en el peor caso.
- [ ] Es un AVL por clave y un heap por prioridad; las rotaciones corrigen la altura.
- [x] Es un BST por clave y un heap por prioridad; las prioridades aleatorias hacen que la forma sea la de un BST de inserciones en orden aleatorio.
- [ ] Es un heap por clave y por prioridad a la vez; la altura la fija el número de nodos.
Por qué: con claves y prioridades distintas existe exactamente un treap: la raíz es la de mayor prioridad y el resto se reparte por clave. Como las prioridades son aleatorias e independientes de las claves, el orden decreciente de prioridad es una permutación uniforme, y el treap tiene la forma de un BST construido con inserciones aleatorias: profundidad esperada $\le 2H_n=O(\lg n)$. La garantía es **en esperanza**, no de peor caso (esa es la del AVL). El adversario que inserta claves ordenadas ya no puede dañar la forma.

### Árbol de intervalos: guardas intervalos $[\ell,r]$ ordenados por $\ell$, y cada nodo tiene `max_fin`, el mayor extremo derecho de su subárbol. Buscas uno que cruce a $q=[a,b]$ y el nodo actual no cruza. ¿Cuándo vas a la izquierda?
- [ ] Siempre que exista el subárbol izquierdo.
- [ ] Cuando el extremo izquierdo del nodo sea mayor que $b$.
- [x] Cuando el subárbol izquierdo existe y su `max_fin` es $\ge a$.
- [ ] Cuando el `max_fin` del propio nodo sea menor que $a$.
Por qué: si el `max_fin` del subárbol izquierdo es $<a$, todos los intervalos de la izquierda terminan antes de $a$ y ninguno puede cruzar: no hay que mirar ahí. Si es $\ge a$, hay un intervalo que termina en $a$ o después, y como empieza antes que el nodo actual, o cruza o no hay solución en el lado derecho tampoco (se demuestra en el Problem Set). Por eso, en cada paso, solo se va a un lado: $O(\lg n)$. El campo `max_fin = max(fin, max_fin(izq), max_fin(der))` cumple la hipótesis del teorema de aumentación.

### Explica por qué agregar el campo `size` a un AVL no cambia el costo $O(\lg n)$ de `insert` y `erase`. ¿Qué nodos hay que recalcular y en qué orden?
Respuesta modelo: `size(x)` se calcula en $O(1)$ con `1 + size(izq) + size(der)`, es decir, solo depende del subárbol de $x$. Una operación cambia el subárbol de un nodo únicamente en dos casos. Primero, si el nodo está en el camino de la raíz al punto modificado: en la recursión «tomar y devolver» se recalcula al volver, después de que sus hijos ya estén actualizados, a $O(1)$ por nodo y $O(h)=O(\lg n)$ en total. Segundo, si participa en una rotación: solo cambian los hijos de dos nodos; se recalcula primero el que baja y luego el que sube, $O(1)$ por rotación. Como hay $O(\lg n)$ rotaciones, el total sigue siendo $O(\lg n)$. En la práctica, es una línea más en la función `update` que ya recalculaba la altura.

### Explica por qué la profundidad de un nodo no se puede guardar como campo aumentado, y qué pasa si guardas el rango de cada nodo explícitamente.
Respuesta modelo: el teorema de aumentación exige que el campo se calcule desde la clave y los campos de los hijos, es decir, que dependa solo del subárbol. La profundidad depende de los ancestros: una rotación en un nodo de arriba cambia la profundidad de todos sus descendientes, que pueden ser $\Theta(n)$, así que habría que recalcular todos. Con el rango pasa algo parecido: si guardo en cada nodo cuántas claves son menores que él, insertar un nuevo mínimo cambia el rango de **todos** los nodos, $\Theta(n)$. La solución es guardar `size`, que sí es local, y calcular el rango al vuelo con `rank` sumando tamaños en un camino de $O(\lg n)$.

### Te piden la mediana de un flujo de números, con inserciones, y también «¿cuántos números hay menores que $x$?». ¿Qué estructura propones y cómo respondes cada pregunta?
Respuesta modelo: propongo un árbol de búsqueda balanceado (AVL, rojinegro o treap) aumentado con `size` en cada nodo. Insertar cuesta $O(\lg n)$, y el campo se mantiene en las rotaciones y al volver de la recursión. La mediana es `select(n/2)` (0-indexado, el elemento del medio; para $n$ par, el promedio de `select(n/2 - 1)` y `select(n/2)`), y cuesta $O(\lg n)$. «¿Cuántos menores que $x$?» es `rank(x)`, también $O(\lg n)$, aunque $x$ no esté en el árbol. Si solo necesitara la mediana, dos heaps (un max-heap con la mitad baja y un min-heap con la alta) darían $O(1)$ por consulta y serían más simples; pero no responden `rank` ni percentiles arbitrarios, y por eso elijo el árbol aumentado.
