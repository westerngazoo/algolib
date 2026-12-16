# L10 — Entrevista: Caminos mínimos con pesos

## Resumen

**Definiciones**
- **Distancia** $\delta(s,v)$: el peso mínimo de un camino de $s$ a $v$; $\infty$ si $v$ no es alcanzable. El peso de un camino es la suma de los pesos de sus aristas.
- **Ciclo negativo:** un ciclo cuyo peso suma menos de 0. Si es **alcanzable** desde $s$, se puede dar vueltas sin fin y $\delta=-\infty$. Los pesos negativos solos no son problema.
- **Relajación:** `relax(u, v)`: si `d[u] + w(u,v) < d[v]`, entonces `d[v] ← d[u] + w(u,v)` y `padre[v] ← u`. Es la **única** operación; los algoritmos solo cambian el orden.
- **Cota superior:** siempre $d[v]\ge\delta(s,v)$. La estimación solo baja, y nunca por debajo de la distancia real.
- **Relajación de caminos:** si las aristas de un camino mínimo se relajan **en orden** (con otras en medio), al final $d$ es exacto en su último vértice. Es la llave de todas las demostraciones.
- **Inserción perezosa:** el heap no tiene `decrease_key`, así que cada mejora mete un par $(d[v],v)$ nuevo. Al extraer un par con $x\ne d[v]$, es obsoleto y se ignora.

**Complejidades para saber de memoria**

```
Algoritmo                          Pesos           Costo
BFS                                todos iguales   O(V + E)
DAG (orden topológico + relax)     cualesquiera    O(V + E)
Dijkstra, heap binario             >= 0            O((V + E) lg V)
Dijkstra, arreglo                  >= 0            O(V²)   (grafo denso)
Bellman-Ford                       cualesquiera    O(V·E)
Floyd-Warshall (todos los pares)   cualesquiera    Θ(V³)
```

```
Problema de entrevista                       Herramienta
retardo de una red (network delay time)      Dijkstra; la respuesta es max(d)
vuelos con a lo más k escalas                Bellman-Ford con k+1 rondas
camino de mínimo esfuerzo en una matriz      Dijkstra con max en vez de suma
ruta crítica de un proyecto (DAG)            camino más largo = pesos negados + DAG
arbitraje de divisas                         pesos -log(tasa); ciclo negativo
```

**Cómo funciona**
- **Dijkstra:** extrae siempre el vértice de menor $d$ y relaja sus aristas salientes. Al extraer $u$, $d[u]$ ya es definitivo. Cada vértice sale **una vez**.
- **Bellman-Ford:** relaja **todas** las aristas, $V-1$ veces. Un camino mínimo simple tiene a lo más $V-1$ aristas, y la ronda $i$ asegura la arista $i$. Una ronda $V$ que todavía mejora algo delata un ciclo negativo.
- **DAG:** orden topológico y relajar las salientes de cada vértice en ese orden. Todo camino visita sus vértices en orden topológico, así que sus aristas se relajan en orden.
- **Camino, no solo distancia:** guarda `padre[v]` al relajar; reconstruye desde el destino hacia atrás y **invierte** la lista.

**Las 5 trampas clásicas**
1. **Dijkstra con una arista negativa** da una respuesta incorrecta aunque no haya ciclos negativos: declara definitivo un vértice demasiado pronto.
2. **Sumar una constante** a todos los pesos para quitar los negativos no sirve: un camino de $k$ aristas sube $kc$, y favorece a los que tienen menos aristas.
3. **Sumar a infinito.** `INT64_MAX + w` desborda (comportamiento indefinido en C y C++). Comprueba `d[u] != INF` antes de sumar.
4. **Ciclo negativo no alcanzable** desde $s$ no afecta a nadie. Si Bellman-Ford reporta ciclo por cualquier arista relajable, sin mirar que $d[u]=\infty$, se equivoca.
5. **Olvidar el chequeo de obsoletos** en Dijkstra perezoso: sigue dando el resultado correcto, pero el costo deja de ser $O((V+E)\lg V)$.

**Cómo lo dices en la entrevista**
«Primero pregunto si hay pesos y si pueden ser negativos. Sin pesos, BFS. Con pesos no negativos, Dijkstra con un heap binario: extrae el vértice más cercano y relaja sus aristas, en $O((V+E)\lg V)$. Con pesos negativos uso Bellman-Ford, $O(VE)$, que además detecta ciclos negativos con una ronda extra. Si el grafo es un DAG, el orden topológico lo resuelve en $O(V+E)$ aunque haya pesos negativos.»

## Preguntas

### ¿Qué hace exactamente `relax(u, v)`?
- [ ] Borra la arista $(u,v)$ si su peso es mayor que $d[v]$.
- [x] Si `d[u] + w(u,v) < d[v]`, baja `d[v]` a ese valor y guarda `padre[v] = u`.
- [ ] Pone `d[v] = d[u] + w(u,v)` siempre, sin comparar.
- [ ] Marca $v$ como definitivo y lo saca de la cola de prioridad.
Por qué: la relajación solo **mejora** una estimación: pregunta si llegar a $v$ pasando por $u$ es mejor que lo que ya tenemos. Si no lo es, no hace nada. Hacerlo sin comparar podría subir $d[v]$ y perder un camino bueno. Marcar vértices como definitivos es trabajo de Dijkstra, no de `relax`. Todos los algoritmos de la lección usan esta misma operación; solo cambian el **orden** en que relajan las aristas.

### Dijkstra con un heap binario e inserción perezosa, en un grafo con $V$ vértices y $E$ aristas, ¿cuánto cuesta?
- [ ] $O(V+E)$
- [ ] $O(VE)$
- [x] $O((V+E)\lg V)$
- [ ] $O(V^2)$
Por qué: cada relajación exitosa mete un par al heap, y hay a lo más una por arista, así que el heap recibe $O(E)$ pares. Cada inserción y extracción cuesta $O(\lg E)$, y como $E\le V^2$, $\lg E\le 2\lg V$. Total: $O((V+E)\lg V)$. $O(V+E)$ es BFS o el DAG, que no necesitan cola de prioridad. $O(VE)$ es Bellman-Ford. $O(V^2)$ es Dijkstra con **arreglo**, que gana en grafos muy densos.

### Un grafo con pesos tiene aristas $0\to1$ (peso 2), $0\to2$ (peso 5) y $2\to1$ (peso $-4$). Corres Dijkstra desde el vértice 0. ¿Qué distancia reporta para el vértice 1?
Número: 2
Tolerancia: 0
Por qué: Dijkstra extrae primero el 0 y relaja: $d[1]=2$, $d[2]=5$. Después extrae el 1 (el menor, con 2) y lo declara **definitivo**. Luego extrae el 2, pero ya no puede mejorar al 1. La distancia real es $5-4=1$, por el camino $0\to2\to1$. Bellman-Ford sí da 1. No hay ciclos negativos aquí: el problema son las aristas negativas, que rompen la idea de que «un vértice más lejano no puede dar un atajo».

### ¿Por qué Bellman-Ford hace $V-1$ rondas de relajar todas las aristas, y no más?
- [ ] Porque cada ronda arregla un vértice completo, y el último no necesita arreglo.
- [ ] Porque con $V$ rondas el algoritmo entraría en un ciclo infinito.
- [x] Porque un camino mínimo simple tiene a lo más $V-1$ aristas, y la ronda $i$ asegura la arista $i$ de ese camino.
- [ ] Porque el grafo es denso y $E\approx V$.
Por qué: sin ciclos negativos, existe un camino mínimo **simple**, que no repite vértices y tiene a lo más $V-1$ aristas. En la ronda 1 se relaja su primera arista, en la 2 la segunda, y así: sus aristas se relajan en orden, y la relajación de caminos da el resultado. Una ronda extra, la $V$, no mejora nada si no hay ciclos negativos; por eso se usa como **detector**: si todavía mejora algo, hay un ciclo negativo alcanzable.

### Un grafo tiene un ciclo de peso negativo, pero **ningún vértice del ciclo es alcanzable** desde el origen $s$. Corres Bellman-Ford desde $s$. ¿Qué debe pasar?
- [ ] Reporta ciclo negativo: cualquier ciclo negativo del grafo lo arruina.
- [ ] Entra en un ciclo infinito.
- [x] Devuelve las distancias correctas: el ciclo no afecta a lo alcanzable desde $s$.
- [ ] Devuelve $-\infty$ para todos los vértices.
Por qué: los vértices del ciclo tienen $d=\infty$, y con $d[u]=\infty$ la relajación nunca mejora nada (no se suma a infinito). Así que la ronda extra no encuentra mejoras y el algoritmo termina bien. El contrato es: ciclo negativo **alcanzable desde $s$**. Es una trampa clásica de implementación: si reportas ciclo por cualquier arista «relajable» sin comprobar que $d[u]$ es finito, fallas el caso no alcanzable.

### El grafo es un DAG con pesos que pueden ser negativos, y quieres las distancias desde $s$. ¿Qué algoritmo conviene?
- [ ] Dijkstra, porque un DAG no tiene ciclos y entonces los pesos negativos no importan.
- [ ] Bellman-Ford, que es el único que acepta pesos negativos.
- [ ] BFS, porque un DAG no tiene ciclos.
- [x] Orden topológico y relajar las aristas salientes de cada vértice en ese orden: $O(V+E)$.
Por qué: en un DAG todo camino visita sus vértices en orden topológico, así que sus aristas se relajan en orden y los pesos negativos no estorban: $O(V+E)$, mejor que Bellman-Ford. Dijkstra **sí** falla con aristas negativas, aunque no haya ciclos (el ejemplo de $0\to2\to1$ con peso $-4$ es un DAG). BFS solo sirve con pesos iguales. Bonus: negando los pesos, esto da el camino **más largo** en un DAG, la ruta crítica de un proyecto.

### Te dan un grafo con algunos pesos negativos y sin ciclos negativos. Propones sumar $c=\max|w|$ a cada arista para que todos queden no negativos y correr Dijkstra. ¿Es correcto?
- [ ] Sí: sumar una constante a todas las aristas no cambia el orden de los caminos.
- [ ] Sí, siempre que $c$ sea entero.
- [x] No: un camino de $k$ aristas sube $kc$, así que cambia cuál camino es el mínimo.
- [ ] No, pero solo porque Dijkstra no acepta pesos cero.
Por qué: un camino con 3 aristas de peso $-1$ pesa $-3$ y otro de 1 arista de peso $-2$ pesa $-2$: el primero gana. Con $c=2$ pesan $3$ y $0$: ahora gana el segundo. Los caminos con más aristas se castigan más. Para quitar los negativos de verdad existe el **repesado de Johnson** con potenciales $h(v)$, que suma $h(u)-h(v)$ y sí preserva los caminos mínimos. En una entrevista, la respuesta normal es Bellman-Ford.

### Este Dijkstra con inserción perezosa tiene un detalle ausente. ¿Qué pasa?
```python
import heapq

def dijkstra(g, s):                 # g[u] = lista de (v, w), w >= 0
    d = {s: 0}
    heap = [(0, s)]
    while heap:
        x, u = heapq.heappop(heap)
        for v, w in g[u]:
            if x + w < d.get(v, float("inf")):
                d[v] = x + w
                heapq.heappush(heap, (d[v], v))
    return d
```
- [ ] Devuelve distancias incorrectas, porque un vértice se procesa con una distancia vieja.
- [ ] Entra en un ciclo infinito si el grafo tiene un ciclo.
- [x] Las distancias salen bien, pero falta `if x > d[u]: continue`, y los pares obsoletos vuelven a relajar aristas.
- [ ] Falla porque Python no permite `heappush` dentro de un bucle sobre el mismo heap.
Por qué: un vértice puede entrar al heap varias veces, con distancias cada vez menores. Al extraer un par viejo $(x,u)$ con $x>d[u]$, usar $x$ para relajar nunca mejora nada (ya se relajó con un valor menor), así que el resultado sigue correcto. Pero se recorren otra vez todas las aristas de $u$ por cada par obsoleto, y en el peor caso el costo deja de ser $O((V+E)\lg V)$. Con pesos no negativos no hay ciclo infinito: una relajación solo ocurre si mejora estrictamente.

### Tu Dijkstra o Bellman-Ford ya guardó `padre[v]` en cada relajación. ¿Cómo obtienes el camino de $s$ a $t$, no solo la distancia?
- [ ] Sigues `padre` desde $s$ hacia adelante hasta llegar a $t$.
- [ ] Guardas en cada vértice la lista completa de su camino, y la copias en cada relajación: no hay otra forma.
- [x] Sigues `padre` desde $t$ hacia atrás hasta $s$, y inviertes la lista.
- [ ] Vuelves a correr el algoritmo y comparas las distancias de cada vértice.
Por qué: `padre[v]` apunta al vértice **anterior**, así que solo se puede ir hacia atrás: $t$, `padre[t]`, `padre[padre[t]]`, … hasta $s$. Al terminar, la lista está al revés y hay que invertirla. Cuesta $O(\text{largo del camino})$ y no cambia el costo del algoritmo. Si $t$ no es alcanzable, su `padre` queda vacío y no hay camino. Copiar caminos completos sería $O(V)$ por relajación: innecesario.

### Red de 5 nodos (1 a 5). Aristas dirigidas $u\to v$ con tiempo: $1\to2$ (3), $1\to3$ (1), $3\to2$ (1), $2\to4$ (5), $3\to4$ (6), $4\to5$ (2). Una señal sale del nodo 1. ¿En cuánto tiempo la reciben **todos** los nodos? (network delay time)
Número: 9
Tolerancia: 0
Por qué: es Dijkstra desde el 1; la respuesta es el **máximo** de las distancias, porque hay que esperar al último. Distancias: $d[1]=0$, $d[3]=1$, $d[2]=\min(3,\,1+1)=2$, $d[4]=\min(2+5,\,1+6)=7$, $d[5]=7+2=9$. El máximo es 9. Si algún nodo fuera inalcanzable, la respuesta sería $-1$ (nunca lo recibe). Costo: $O((V+E)\lg V)$.

### Vuelos entre ciudades $0,1,2,3$ con precio: $0\to1$ (100), $1\to2$ (100), $0\to2$ (500), $2\to3$ (100), $1\to3$ (600). ¿Cuánto cuesta el viaje más barato de 0 a 3 con **a lo más 1 escala** (2 vuelos)? (cheapest flights within k stops)
Número: 600
Tolerancia: 0
Por qué: con a lo más 2 vuelos, las opciones son $0\to2\to3=500+100=600$ y $0\to1\to3=100+600=700$. El mínimo es 600. La trampa: sin límite de escalas, $0\to1\to2\to3$ cuesta solo 300 (y Dijkstra normal daría 300). Con límite de escalas, la herramienta es **Bellman-Ford con $k+1$ rondas** (usando una copia de $d$ por ronda, para que cada ronda añada una sola arista). Dijkstra no sirve tal cual: el camino más barato puede usar demasiadas aristas.

### Matriz de alturas. Puedes moverte arriba, abajo, izquierda o derecha. El **esfuerzo** de un camino es la mayor diferencia de altura entre dos celdas consecutivas. ¿Cuál es el mínimo esfuerzo para ir de la esquina superior izquierda a la inferior derecha? (path with minimum effort)
```
1 3 5
2 8 3
3 4 5
```
Número: 1
Tolerancia: 0
Por qué: es Dijkstra con una sola diferencia: el costo de un camino no es la **suma** sino el **máximo** de sus aristas, y se relaja con `max(d[u], |h[v] - h[u]|)`. Funciona porque ese costo nunca baja al extender el camino (igual que los pesos no negativos). Camino $1\to2\to3\to4\to5$ por la columna izquierda y la fila de abajo: las diferencias son $1,1,1,1$, así que el máximo es 1. Ojo: la **suma** de ese camino es 4. Si minimizaras la suma, resolverías otro problema.

### Un compañero dice: «Dijkstra falla con pesos negativos porque, en cada paso, $d[u]$ ya no es la distancia real». Explica **en qué punto exacto** falla la demostración de corrección y qué algoritmo usarías en su lugar.
Respuesta modelo: la demostración dice que, al extraer $u$, existe en el camino mínimo un vértice $y$ fuera de los extraídos tal que $d[y]=\delta(s,y)$, y concluye $d[u]\le d[y]=\delta(s,y)\le\delta(s,u)$. El paso $\delta(s,y)\le\delta(s,u)$ usa que $y$ está antes que $u$ en el camino y que los pesos son **no negativos** (el tramo de $y$ a $u$ no puede restar). Con una arista negativa más adelante, $\delta(s,y)$ puede ser **mayor** que $\delta(s,u)$, y Dijkstra extrae $u$ con una distancia que todavía se puede mejorar. Con pesos negativos y sin ciclos negativos uso Bellman-Ford, $O(VE)$; si además el grafo es un DAG, orden topológico en $O(V+E)$.

### Explica con tus palabras qué es la inserción perezosa en Dijkstra, por qué se usa y cuántos pares puede haber en el heap a la vez.
Respuesta modelo: el heap binario no tiene `decrease_key` (no sabe dónde está cada vértice). En vez de bajar la prioridad de $v$, cada vez que `relax` mejora $d[v]$ se **inserta** un par nuevo $(d[v],v)$ y se deja el viejo. Al extraer un par $(x,v)$ con $x\ne d[v]$, es obsoleto (ya se extrajo una versión mejor) y se ignora con un `continue`. Hay a lo más una relajación exitosa por arista, así que en el heap caben $O(E)$ pares a la vez, y el costo total sigue siendo $O((V+E)\lg V)$ porque $\lg E\le 2\lg V$. Si olvidas el chequeo, el resultado sigue bien pero cada par viejo vuelve a recorrer las aristas del vértice.

### Un banco quiere saber si hay **arbitraje** en $n$ divisas con tasas $r_{ij}$. ¿Qué algoritmo y qué grafo usas? Di en 3 o 4 frases lo que dirías en la entrevista.
Respuesta modelo: hay arbitraje si un ciclo de cambios multiplica el dinero, es decir, si el producto de las tasas del ciclo es mayor que 1. Tomo el logaritmo: pongo a cada arista el peso $-\log r_{ij}$; entonces el producto es $>1$ si y solo si la suma de los pesos es $<0$. Así, **hay arbitraje si y solo si el grafo tiene un ciclo negativo**. Los pesos son negativos, así que Dijkstra no sirve: corro Bellman-Ford desde cualquier divisa (o desde un vértice nuevo conectado a todas con peso 0) y miro si la ronda $V$ todavía mejora algo. Cuesta $O(VE)$, es decir $O(n^3)$ con todos los pares de divisas.
