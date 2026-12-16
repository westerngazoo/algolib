# L09 — Entrevista: Grafos, recorridos y problemas clásicos

## Resumen

**Definiciones**
- **Grafo** $G=(V,E)$: vértices y aristas. Dirigido: $(u,v)$ va de $u$ a $v$. No dirigido: $\{u,v\}$, que se guarda como dos aristas dirigidas.
- **Camino:** secuencia de vértices con una arista entre cada par consecutivo. Su longitud es el número de **aristas**. **Ciclo:** camino de longitud $\ge 1$ que vuelve al inicio (un lazo $(u,u)$ ya es un ciclo).
- **DAG:** grafo dirigido sin ciclos. Tiene orden topológico **si y solo si** es un DAG.
- **Componente conexa** (no dirigido): clase de vértices alcanzables entre sí. **Fuertemente conexa** (dirigido): $u$ alcanza a $v$ **y** $v$ alcanza a $u$.
- **Bipartito:** se pueden pintar los vértices con 2 colores sin que una arista una dos del mismo color. Equivale a **no tener ciclos de longitud impar**.
- **Lema del apretón de manos:** $\sum_v \deg(v)=2|E|$. Por eso recorrer todas las listas cuesta $\Theta(V+E)$ y no $\Theta(V^2)$.

**Complejidades para saber de memoria**

```
                      Matriz        Listas
Memoria               Θ(V²)         Θ(V+E)
¿existe (u,v)?        O(1)          O(deg u)
vecinos de u          Θ(V)          Θ(deg u)
recorrer todo         Θ(V²)         Θ(V+E)
Conviene              denso         disperso (casi siempre)
```

```
BFS                   O(V+E)   cola, distancias mínimas SIN pesos
DFS                   O(V+E)   pila o recursión, tiempos d[u] y f[u]
Componentes           O(V+E)   un BFS/DFS por cada vértice sin visitar
Orden topológico      O(V+E)   Kahn (grados de entrada) o DFS (f decreciente)
¿Bipartito?           O(V+E)   BFS/DFS coloreando
Islas en grilla R×C   O(R·C)   cada celda se visita una vez
```

**Cómo funciona**
- **BFS:** cola. Marca $d[v]$ **al meter** $v$, no al sacarlo. Explora por capas; $d[v]=\delta(s,v)$ solo si las aristas **no tienen pesos**. Con `padre[v]` reconstruyes el camino.
- **DFS:** $d[u]$ al descubrir, $f[u]$ al terminar. Los intervalos $[d,f]$ son disjuntos o anidados (teorema del paréntesis).
- **Clasificación de aristas** (dirigido): *árbol* (descubre $v$), *retroceso* ($v$ es ancestro de $u$), *avance* ($v$ es descendiente no hijo), *cruzada* (el resto: $f[v]<d[u]$).
- **Ciclo en dirigido** $\iff$ el DFS ve una arista de **retroceso** (el vecino sigue "en la pila").
- **Kahn:** mete a la cola los vértices de grado de entrada 0; al sacar uno, resta 1 a sus vecinos. Si el orden sale con menos de $V$ vértices, **hay un ciclo**.
- **Topológico con DFS:** ordena por $f$ decreciente (el que termina último va primero).
- **Bipartito:** BFS pintando por la paridad de $d$. Si una arista une dos del mismo color, hay un ciclo impar.

**Las 5 trampas clásicas**
1. Marcar el vértice al **sacarlo** de la cola: entra varias veces, la cola crece hasta $O(E)$ y las distancias pueden salir mal. Se marca al **meter**.
2. BFS da el camino más corto **solo sin pesos**. Con pesos, Dijkstra (L10).
3. Ciclo en no dirigido: "vecino ya visto" **no basta**, porque el padre también está visto. Hay que ignorar el padre. En dirigido, "ya visto" tampoco basta: una arista cruzada o de avance no es un ciclo. Hay que pedir arista de **retroceso**.
4. Recursión de DFS con $V=10^5$ o más puede desbordar la pila. Usa una pila explícita con marcos $(u,i)$.
5. En grillas: decide si las diagonales cuentan (casi siempre **no**: 4 vecinos), revisa los bordes y marca la celda al **meterla**, no al sacarla.

**Cómo lo dices en la entrevista**
«Represento el grafo con listas de adyacencia porque casi siempre es disperso: $\Theta(V+E)$ de memoria y recorrerlo cuesta $O(V+E)$. Si necesito el camino más corto sin pesos, uso BFS con una cola y marco al meter; si necesito estructura, como ciclos, orden topológico o componentes, uso DFS. Para "¿puedo terminar todos los cursos?" hago orden topológico con Kahn: si salen menos de $V$ vértices, hay un ciclo y la respuesta es no.»

## Preguntas

### Tienes un grafo con $V=10^6$ vértices y $E=3\times 10^6$ aristas (una red de carreteras). ¿Qué representación eliges y por qué?
- [ ] Matriz de adyacencia, porque preguntar si existe una arista es $O(1)$.
- [x] Listas de adyacencia: el grafo es disperso, así que ocupan $\Theta(V+E)$ y recorrerlo cuesta $\Theta(V+E)$.
- [ ] Matriz de adyacencia, porque las listas no permiten recorrer los vecinos de un vértice.
- [ ] Da igual: las dos ocupan memoria proporcional a $E$.
Por qué: una matriz tiene $V^2=10^{12}$ celdas, aunque solo $3\times 10^6$ valgan algo. Ni cabe en memoria. Las listas guardan solo las aristas que existen: $\Theta(V+E)$, unos pocos MB. La matriz solo gana cuando el grafo es **denso** ($E\approx V^2$) o cuando necesitas preguntar "¿existe $(u,v)$?" muchas veces en $O(1)$. En la entrevista, di "disperso, listas" y da el número.

### Con listas de adyacencia, ¿cuánto cuesta saber si existe la arista $(u,v)$ y cuánto con una matriz?
- [ ] Listas $O(1)$; matriz $O(V)$.
- [ ] Listas $O(V)$; matriz $O(V)$.
- [x] Listas $O(\deg u)$; matriz $O(1)$.
- [ ] Listas $O(E)$; matriz $O(1)$.
Por qué: en la matriz miras la celda $M[u][v]$: un solo acceso. En las listas hay que recorrer la lista de $u$ buscando a $v$, y esa lista tiene $\deg u$ elementos. Es la única operación donde la matriz gana. Si de verdad la necesitas rápida con listas, guarda los vecinos en un conjunto hash (esperado $O(1)$).

### Grafo no dirigido con aristas $0\text{-}1$, $0\text{-}2$, $1\text{-}3$, $2\text{-}3$, $3\text{-}4$, $4\text{-}5$, $2\text{-}6$. Haces BFS desde el 0. ¿Cuál es la distancia (en aristas) hasta el vértice 5?
Número: 4
Tolerancia: 0
Por qué: BFS explora por capas. Capa 0: $\{0\}$. Capa 1: $\{1,2\}$. Capa 2: $\{3,6\}$ (el 3 se descubre desde el 1 o el 2, y el 6 desde el 2). Capa 3: $\{4\}$. Capa 4: $\{5\}$. Así $d[5]=4$. El camino es, por ejemplo, $0\to1\to3\to4\to5$. Nota que el 5 solo se alcanza pasando por el 4, y el 4 solo por el 3: no hay atajo.

### Este BFS marca los vértices al **sacarlos** de la cola. El grafo (dirigido) es $0\to1,\ 0\to2,\ 1\to4,\ 1\to3,\ 4\to3$ y se busca la distancia desde 0. ¿Qué falla?
```python
from collections import deque

def bfs(adj, s):
    dist = {s: 0}
    visitado = set()
    q = deque([s])
    while q:
        u = q.popleft()
        visitado.add(u)            # <- se marca al sacar
        for v in adj[u]:
            if v not in visitado:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist
```
- [ ] Nada: el resultado es correcto, solo que usa un poco más de memoria.
- [x] Un vértice puede entrar varias veces a la cola, y `dist` se sobrescribe con un valor mayor: aquí `dist[3]` sale 3 en vez de 2.
- [ ] Falla porque BFS necesita una pila, no una cola.
- [ ] Falla porque `dist` debería ser una lista y no un diccionario.
Por qué: el 3 entra a la cola cuando se saca el 1 (con `dist[3]=2`). Pero el 4 también está en la cola, y al sacarlo el 3 aún **no** está marcado (no se ha sacado): se reasigna `dist[3]=3` y el 3 entra otra vez. El resultado es incorrecto, y en general la cola puede llegar a tener $O(E)$ elementos. Arreglo: marcar (o asignar `dist`) **al meter**, con `if v not in dist:`. Así cada vértice entra una sola vez, y la primera asignación es la mínima.

### Grafo dirigido: $0\to1,\ 0\to2,\ 1\to3,\ 2\to3,\ 3\to4$. DFS desde el 0, recorriendo los vecinos en el orden dado, con el reloj empezando en 1 y subiendo en cada descubrimiento y cada terminación. ¿Cuánto vale $f[2]$ (el tiempo de terminación del vértice 2)?
Número: 9
Tolerancia: 0
Por qué: traza el reloj. $d[0]=1$, $d[1]=2$, $d[3]=3$, $d[4]=4$. El 4 no tiene vecinos: $f[4]=5$. Sube al 3: $f[3]=6$. Sube al 1: $f[1]=7$. Vuelve al 0 y sigue con su vecino 2: $d[2]=8$. El 2 mira al 3, que ya está visto, y no hace nada. Termina: $f[2]=9$. Por último, $f[0]=10$. Los intervalos quedan anidados, como pide el teorema del paréntesis: $[8,9]$ está dentro de $[1,10]$.

### En el mismo recorrido (vértices $0..4$, aristas $0\to1,\ 0\to2,\ 1\to3,\ 2\to3,\ 3\to4$, con $d[3]=3,\ f[3]=6,\ d[2]=8,\ f[2]=9$), ¿qué clase de arista es $(2,3)$?
- [ ] De árbol, porque el 3 está en el grafo y alguien lo descubrió.
- [ ] De retroceso, porque llega a un vértice ya visto.
- [ ] De avance, porque va de un vértice menor a uno mayor.
- [x] Cruzada: cuando el 2 mira al 3, el 3 ya terminó ($f[3]=6<d[2]=8$) y no es ancestro ni descendiente del 2.
Por qué: la clase se decide con los tiempos. Árbol: el 3 se descubriría por esta arista (no: ya estaba descubierto). Retroceso: el 3 tendría que ser ancestro del 2 y seguir "abierto". Avance: el 3 sería descendiente del 2, es decir $d[2]<d[3]$. Aquí $[3,6]$ y $[8,9]$ son **disjuntos**, y eso es una arista cruzada. Mira la trampa: "ya visto" no significa "ciclo". Esta arista cruzada no forma ningún ciclo.

### Grafo no dirigido con 9 vértices $(0..8)$ y aristas $0\text{-}1$, $1\text{-}2$, $3\text{-}4$, $5\text{-}6$, $6\text{-}7$, $7\text{-}5$. ¿Cuántas componentes conexas tiene?
Número: 4
Tolerancia: 0
Por qué: se lanza un BFS/DFS desde cada vértice sin visitar y se cuenta cuántas veces se lanza. Las componentes son $\{0,1,2\}$, $\{3,4\}$, $\{5,6,7\}$ y $\{8\}$. El 8 no tiene aristas, pero **cuenta**: un vértice aislado es una componente por sí solo. Costo total: $O(V+E)$, porque cada vértice y cada arista se tocan una vez.

### Quieres detectar un ciclo en un grafo **dirigido** con DFS. Un compañero propone: "si un vecino ya fue visitado, hay ciclo". Prueba con el diamante $0\to1,\ 0\to2,\ 1\to3,\ 2\to3$. ¿Qué pasa y cuál es el arreglo correcto?
- [ ] La regla es correcta: el diamante sí tiene un ciclo.
- [ ] La regla falla porque se te olvidó ignorar al padre; con eso queda bien.
- [x] La regla da un falso positivo (el diamante es un DAG): hay que buscar una arista de **retroceso**, es decir, un vecino que siga en la pila de recursión.
- [ ] La regla da un falso negativo; hay que usar BFS en vez de DFS.
Por qué: en el diamante, al explorar el 2 el vecino 3 ya fue visitado (por el 1), pero esa arista es cruzada: el 3 ya terminó y no hay camino de vuelta al 2. No hay ciclo. Un ciclo dirigido aparece solo cuando el vecino está **en proceso** (descubierto y sin terminar), es decir, es un ancestro. Se implementa con tres estados: blanco (no visto), gris (en la pila) y negro (terminado). Ignorar al padre es el arreglo del caso **no dirigido**, no de este.

### Dado el DAG con aristas $0\to1,\ 0\to2,\ 1\to3,\ 2\to3,\ 3\to4,\ 2\to4$, ¿cuál de estos **no** es un orden topológico válido?
- [ ] $0,1,2,3,4$
- [ ] $0,2,1,3,4$
- [x] $0,2,3,1,4$
- [ ] Los tres son válidos.
Por qué: un orden topológico exige que toda arista $(u,v)$ tenga a $u$ antes que $v$. En $0,2,3,1,4$ la arista $1\to3$ queda al revés: el 3 aparece antes que el 1. Los otros dos cumplen las seis aristas. Un DAG casi siempre tiene **varios** órdenes válidos (aquí hay exactamente dos, $0,1,2,3,4$ y $0,2,1,3,4$), así que la entrevista no pide "el" orden: pide uno que cumpla todas las aristas. Con DFS, el orden por $f$ decreciente da $0,2,1,3,4$.

### Grafo dirigido con 6 vértices y aristas $0\to1,\ 1\to2,\ 2\to3,\ 3\to1,\ 0\to4,\ 4\to5$. Corres el algoritmo de Kahn. ¿Cuántos vértices salen en el orden?
Número: 3
Tolerancia: 0
Por qué: los grados de entrada son: 0 tiene 0; 1 tiene 2 (desde 0 y desde 3); 2, 3, 4 y 5 tienen 1 cada uno. Solo el 0 empieza listo. Se saca el 0: el grado del 1 baja a 1 (no llega a 0) y el del 4 baja a 0. Sale el 4, luego el 5. Entonces la cola queda vacía. Salieron $\{0,4,5\}$: 3 vértices. Los vértices $1,2,3$ forman el ciclo $1\to2\to3\to1$ y ninguno llega a grado 0. **Salen menos de $V=6$: hay un ciclo.** Ese es el truco de Kahn: detecta ciclos sin trabajo extra.

### ¿Cuál de estos grafos no dirigidos es bipartito?
- [ ] Un ciclo de 6 vértices.
- [ ] Un árbol cualquiera.
- [x] Un ciclo de 5 vértices.
- [ ] Una cuadrícula de $3\times 3$ celdas donde cada celda se une a sus vecinas de arriba, abajo, izquierda y derecha.
Por qué: un grafo es bipartito si y solo si no tiene ciclos de longitud **impar**. El ciclo de 5 es impar: al pintar alternando, el quinto vértice choca con el primero (ambos del mismo color). El de 6 se pinta bien (rojo, azul, rojo, azul, rojo, azul). Un árbol no tiene ciclos. La cuadrícula es bipartita: pinta por la paridad de $fila+columna$. Algoritmo: BFS desde cada componente, color = paridad de $d$; si una arista une dos vértices del mismo color, no es bipartito. Costo $O(V+E)$.

### Number of islands. La grilla (1 = tierra, 0 = agua) es:
```
1 1 0 0 0
1 1 0 1 0
0 0 1 0 0
0 0 0 1 1
```
¿Cuántas islas hay si dos celdas de tierra son vecinas **solo** por arriba, abajo, izquierda o derecha (sin diagonales)?
- [ ] 1
- [ ] 3
- [x] 4
- [ ] 5
Por qué: recorre la grilla y, cada vez que encuentras un 1 sin visitar, cuenta una isla y lanza un DFS/BFS que marca toda su tierra. Las islas son: el bloque de $2\times2$ arriba a la izquierda; el 1 suelto de la fila 1, columna 3; el 1 de la fila 2, columna 2; y la pareja de la fila 3. Son 4. Si las diagonales contaran, esas piezas se tocan por las esquinas y todo sería **1** sola isla: por eso en la entrevista preguntas "¿cuentan las diagonales?" antes de escribir código. Costo: $O(R\cdot C)$, porque cada celda se visita una sola vez.

### Word ladder: ¿cuántas palabras tiene la cadena más corta de `hit` a `cog`, contando ambas, si cada paso cambia una sola letra y toda palabra intermedia debe estar en el diccionario `{hot, dot, dog, lot, log, cog}`? ¿Y qué algoritmo es el adecuado?
- [ ] 4 palabras; DFS, porque explora hasta el fondo y así llega rápido.
- [x] 5 palabras; BFS, porque cada transformación es una arista sin peso y BFS da el camino más corto.
- [ ] 5 palabras; DFS con memoria, que garantiza el camino más corto.
- [ ] 6 palabras; BFS, pero hay que probar todos los órdenes posibles.
Por qué: las palabras son vértices y hay arista entre dos palabras que difieren en una letra. Pides el camino **más corto sin pesos**, así que BFS. Una cadena mínima: `hit → hot → dot → dog → cog`, que son 5 palabras (4 transformaciones). No existe una de 4 palabras: `hit` solo se une con `hot`, y `hot` no se une a `cog`. DFS encuentra *un* camino, no el más corto. Truco de costo: para cada palabra de longitud $L$ pruebas $26L$ cambios de letra y buscas en un conjunto hash.

### Course schedule. Tienes `n` cursos y una lista de pares `[a, b]` que significan "para tomar `a` primero debes tomar `b`". ¿Cómo decides si es posible terminar todos? Explícalo con un algoritmo y su costo.
Respuesta modelo: modelo los cursos como vértices y cada par `[a, b]` como una arista dirigida $b\to a$ (primero $b$). Es posible terminar todos si y solo si el grafo es un DAG, es decir, si no hay ciclos. Lo compruebo con Kahn: calculo el grado de entrada de cada curso, meto en una cola los de grado 0, y mientras la cola no esté vacía saco uno, lo cuento y resto 1 al grado de sus vecinos, metiendo a la cola los que lleguen a 0. Si al final conté exactamente $n$ cursos, la respuesta es sí; si conté menos, hay un ciclo de dependencias y la respuesta es no. Costo $O(n+m)$ con $m$ prerequisitos. Alternativa: DFS con tres colores, buscando una arista de retroceso. Si piden el orden, es el mismo orden que sacó Kahn.

### Clone graph. Te dan un nodo de un grafo conexo (con posibles ciclos), donde cada nodo guarda su valor y la lista de sus vecinos. Quieres devolver una copia profunda. Explica el algoritmo y por qué necesita un diccionario.
Respuesta modelo: uso un diccionario `copia` de nodo original a nodo copiado, y recorro con BFS o DFS. Al descubrir un nodo, **creo su copia y la guardo en el diccionario antes de mirar a sus vecinos**. Luego, para cada vecino: si ya está en el diccionario, solo conecto la copia con la copia del vecino; si no, creo su copia, la guardo y lo agrego a la cola o la pila. El diccionario hace dos cosas: marca los nodos ya visitados (sin él, un ciclo me haría dar vueltas para siempre) y garantiza que cada nodo original tenga **una sola** copia, así las aristas que llegan al mismo nodo desde distintos lados apuntan al mismo objeto. Costo $O(V+E)$ de tiempo y $O(V)$ de memoria extra.
