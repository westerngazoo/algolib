# L11 — Entrevista: Union-Find y árboles de expansión mínima

## Resumen

**Definiciones**
- **Union-Find (conjuntos disjuntos):** mantiene una partición de $\{0,\dots,n-1\}$. `find(x)` da el **representante** del conjunto de $x$; `unite(a,b)` junta dos conjuntos; `same(a,b)` es `find(a)==find(b)`.
- **Bosque:** cada conjunto es un árbol con `parent[]`. La raíz se apunta a sí misma y es el representante. El costo de `find` es la **profundidad** del nodo.
- **Unión por tamaño (o rango):** cuelga la raíz del árbol **más chico** de la del más grande. Profundidad $\le\lg n$.
- **Compresión de caminos:** después de hallar la raíz $r$, cuelga **cada nodo del camino directamente de $r$**.
- **Árbol de expansión mínima (MST):** de un grafo no dirigido y conexo, $V-1$ aristas que conectan todo, sin ciclos, con peso total mínimo.
- **Corte:** partición $(S, V\setminus S)$. Una arista lo **cruza** si tiene un extremo en cada lado; es **ligera** si pesa lo mínimo entre las que cruzan.
- **Propiedad del corte:** si $A$ es parte de algún MST y $A$ no cruza el corte, agregar una arista ligera del corte sigue dentro de algún MST.
- **Propiedad del ciclo:** la arista estrictamente más pesada de un ciclo no está en ningún MST.

**Complejidades para saber de memoria**

```
Union-Find, solo unión por tamaño         find, unite   O(lg n)
Union-Find, tamaño + compresión           m operaciones O(m α(n))   (α(n) <= 4 en la práctica)
Kruskal (ordenar + Union-Find)            O(E lg E) = O(E lg V)
Prim, heap binario                        O(E lg V)
Prim, arreglo (grafo denso)               O(V²)
Aristas de un MST                         V - 1
```

```
Problema de entrevista                       Herramienta
número de componentes conexas                Union-Find: n - (uniones que sí juntaron)
conexión redundante (redundant connection)   Union-Find: la arista cuyos extremos ya están juntos
fusionar cuentas (accounts merge)            Union-Find sobre correos; agrupar por raíz
costo mínimo de conectar puntos              Kruskal o Prim con distancia Manhattan
```

**Cómo funciona**
- **Kruskal:** ordena las aristas de menor a mayor y toma cada una **si une dos componentes distintas** (`unite` devuelve verdadero). Las demás cerrarían un ciclo. Crece un **bosque**.
- **Prim:** crece **un solo árbol** desde un vértice; toma siempre la arista más ligera que sale del árbol. Es casi Dijkstra: la prioridad es $w$, no $d[u]+w$.
- **Por qué son correctos:** los dos eligen una arista ligera de un corte que lo ya elegido respeta. Es la propiedad del corte, demostrada por intercambio.
- **Pesos negativos:** no molestan a un MST. Solo importa el orden de los pesos.

**Las 5 trampas clásicas**
1. **`parent[a] = b` sin pasar por `find`.** Cuelga un nodo interno y rompe el bosque. Siempre `a ← find(a)`, `b ← find(b)`.
2. **`find` recursivo** con una unión sin tamaño: la recursión llega a profundidad $\Theta(n)$ y desborda la pila. Escríbelo iterativo.
3. **«Pesos distintos» no es «MST único» al revés.** Pesos distintos garantizan MST único, pero un MST único puede tener pesos repetidos.
4. **Un MST no da caminos mínimos.** Minimiza el peso **total**, no la distancia entre dos vértices.
5. **Grafo no conexo.** Kruskal termina con más de una componente y Prim no alcanza todos los vértices: comprueba que el resultado tenga $V-1$ aristas.

**Cómo lo dices en la entrevista**
«Para ir preguntando si dos nodos ya están conectados mientras llegan aristas, uso Union-Find con unión por tamaño y compresión de caminos: cada operación cuesta $O(\alpha(n))$ amortizado, que es constante en la práctica. Para un árbol de expansión mínima uso Kruskal: ordeno las aristas, y tomo cada una que junte dos componentes distintas; cuesta $O(E\lg E)$. Prim es la alternativa con un heap, $O(E\lg V)$, y gana en grafos densos con arreglo, $O(V^2)$. Ambos son correctos por la propiedad del corte.»

## Preguntas

### Con unión por tamaño, y sin compresión de caminos, ¿cuál es la mayor profundidad posible de un nodo en un bosque de $n$ elementos?
- [ ] $n-1$, si las uniones llegan en el peor orden.
- [ ] $\sqrt n$
- [x] $\lg n$
- [ ] $1$, porque siempre se cuelga de la raíz.
Por qué: la profundidad de un nodo $x$ solo sube en 1 cuando la raíz de su árbol se cuelga de otra, y eso solo pasa si su árbol es el **más chico**: el árbol de $x$ al menos **duplica** su tamaño. Como el tamaño nunca pasa de $n$, esto ocurre a lo más $\lg n$ veces. Sin la regla del tamaño (unión ingenua) sí puede salir una cadena de profundidad $n-1$. Y la cota es ajustada: unir siempre árboles iguales con $n=1024$ da profundidad exacta 10.

### Estás implementando `unite`. ¿Qué falla en este código?
```python
def unite(a, b):
    if find(a) != find(b):
        parent[a] = b
```
- [ ] Nada: `find(a) != find(b)` ya garantiza que están en conjuntos distintos, y colgar $a$ de $b$ los junta.
- [ ] Falla solo si $a == b$.
- [x] Cuelga el nodo $a$ (que puede ser interno) en vez de su raíz, y rompe el bosque.
- [ ] Es correcto pero lento: debería usar compresión de caminos.
Por qué: `find(a)` calcula la raíz, pero el código **la tira** y cuelga el propio $a$. Si $a$ no era una raíz, $a$ se despega de su padre antiguo y se lleva su subárbol a otro conjunto: los nodos que quedaron arriba de $a$ pierden a esos descendientes, y la partición queda mal. Además, la raíz de $a$ nunca se une a la de $b$. Lo correcto es `ra, rb = find(a), find(b)` y luego `parent[rb] = ra`. Es el error más frecuente de la lección. Con tamaño o rango, además, hay que elegir **cuál raíz** cuelga de cuál.

### ¿Qué afirmación sobre Union-Find con unión por tamaño **y** compresión de caminos es correcta?
- [ ] Cada `find` cuesta exactamente $O(1)$, en el peor caso y sin amortizar.
- [ ] $m$ operaciones cuestan $O(m\lg n)$, y no se puede mejorar.
- [x] $m$ operaciones cuestan $O(m\,\alpha(n))$, con $\alpha$ la inversa de Ackermann, que es $\le 4$ para cualquier $n$ real.
- [ ] La compresión sola, sin unión por tamaño, ya da $O(m\,\alpha(n))$.
Por qué: es el teorema de Tarjan (1975): $O(m\,\alpha(n))$ **amortizado**, y la cota es ajustada: ninguna implementación por punteros logra $O(m)$. En la práctica $\alpha$ es constante, pero **no es** $O(1)$ de verdad; una sola operación sí puede costar $\lg n$. Y el teorema pide **las dos** mejoras juntas; con una sola, la cota es peor. Ojo con decir «es $O(1)$» en una entrevista: di «$O(\alpha(n))$ amortizado, constante en la práctica».

### $A$ es un subconjunto de algún MST y $(S, V\setminus S)$ es un corte que ninguna arista de $A$ cruza. ¿Qué dice la propiedad del corte?
- [ ] La arista **más pesada** que cruza el corte nunca está en un MST.
- [x] Si $e$ es una arista ligera del corte (de peso mínimo entre las que lo cruzan), $A\cup\{e\}$ sigue siendo subconjunto de algún MST.
- [ ] Todas las aristas que cruzan el corte están en el MST.
- [ ] Solo hay una arista ligera en el corte, y es la que entra al MST.
Por qué: es el motor de la corrección de Kruskal y Prim. La demostración es por **intercambio**: si el MST $T$ no contiene a $e$, $T\cup\{e\}$ tiene un ciclo, que cruza el corte por otra arista $e'$ con $w(e)\le w(e')$. Cambiar $e'$ por $e$ da otro árbol de peso igual o menor, que sigue conteniendo a $A$ porque $A$ no cruza el corte. La primera opción mezcla esto con la propiedad del **ciclo**. «Todas» es falso (un corte puede cruzarse con muchas aristas). Puede haber varias aristas ligeras empatadas.

### Un grafo tiene 1000 vértices y unas 400 000 aristas (muy denso). ¿Qué algoritmo de MST conviene, y cuál es su costo?
- [ ] Kruskal: $O(E\lg E)$ siempre es mejor que cualquier otro.
- [ ] Prim con heap, $O(E\lg V)$: es la única forma de que sea correcto en grafos densos.
- [x] Prim con arreglo en vez de heap, $O(V^2)$: unos $10^6$ pasos frente a unos $8\times10^6$ de $E\lg V$.
- [ ] Ninguno: en un grafo denso hay que usar Bellman-Ford.
Por qué: con $V=1000$, $V^2=10^6$, mientras que $E\lg V\approx 4\times10^5\times10\approx 4\times10^6$ (y Kruskal, con $\lg E\approx 18.6$, ronda $7\times10^6$). Cuando $E$ se acerca a $V^2$, el arreglo gana a los heaps. Todos son **correctos**; solo cambia el costo. Kruskal brilla en grafos dispersos o con las aristas ya ordenadas. Bellman-Ford es de caminos mínimos, no de MST. (Los números son órdenes de magnitud, no tiempos exactos.)

### Un grafo conexo y con pesos tiene un MST **único**. ¿Qué se puede concluir?
- [ ] Que todos los pesos de las aristas son distintos.
- [ ] Que el grafo es un árbol.
- [x] Nada seguro sobre los pesos: pesos distintos garantizan MST único, pero el recíproco es falso.
- [ ] Que el grafo no tiene ciclos con aristas de igual peso.
Por qué: si todos los pesos son distintos, el MST es único: con dos MST distintos, la arista más ligera que está en uno y no en el otro permitiría un intercambio que baja el peso estrictamente. Pero el **recíproco** falla: un triángulo con pesos $1,1,5$ tiene un único MST (las dos aristas de peso 1), con un peso repetido. La implicación va en un solo sentido; es una trampa clásica de lógica.

### ¿Un MST sirve para grafos con pesos negativos?
- [ ] No: igual que Dijkstra, los pesos negativos pueden dar un resultado incorrecto.
- [ ] Sí, pero solo con Prim; Kruskal ordena y los negativos rompen el orden.
- [x] Sí, con Kruskal o Prim: solo importa el orden relativo de los pesos.
- [ ] Sí, pero antes hay que detectar ciclos negativos con Bellman-Ford.
Por qué: sumar una constante $c$ a todas las aristas no cambia cuál árbol es mínimo, porque **todo** árbol de expansión tiene exactamente $V-1$ aristas, y todos suben $(V-1)c$. Así que se pueden hacer positivos sin cambiar la respuesta. Es lo contrario de los caminos mínimos, donde esa misma idea **falla** porque los caminos tienen distinto número de aristas. Los «ciclos negativos» no son un problema en un grafo no dirigido y un MST.

### Un MST de un grafo con vértices $a,b,c$ y aristas $ab=2$, $bc=2$, $ac=3$. ¿Es también el árbol de caminos mínimos desde $a$?
- [ ] Sí: un MST siempre contiene los caminos mínimos entre todos sus vértices.
- [ ] Sí, siempre que los pesos sean positivos.
- [x] No: el MST es $\{ab, bc\}$, pero el camino mínimo de $a$ a $c$ es la arista directa $ac=3$, que no está en el MST.
- [ ] No, porque un MST solo tiene $V-2$ aristas.
Por qué: el MST minimiza el peso **total** del árbol: aquí $2+2=4$. El camino $a\to b\to c$ pesa 4, pero la arista directa pesa 3, así que la distancia de $a$ a $c$ es 3. Son dos problemas distintos: el MST responde «¿cómo conecto todo barato?»; Dijkstra, «¿cómo llego rápido de $s$ a cada vértice?». Y un MST tiene siempre $V-1$ aristas, no $V-2$.

### Problema «accounts merge»: te dan cuentas `[nombre, correo1, correo2, …]` y debes fusionar las que comparten **algún** correo. ¿Qué modelas con Union-Find?
- [ ] Cada nombre es un elemento; unes los nombres iguales.
- [ ] Cada cuenta es un elemento; unes dos cuentas solo si tienen **todos** sus correos iguales.
- [x] Cada correo es un elemento; unes todos los correos de una misma cuenta, y al final agrupas los correos por su raíz.
- [ ] Cada correo es un conjunto fijo, y buscas pares de cuentas con dos bucles anidados, sin Union-Find.
Por qué: la relación «comparten un correo» es transitiva (si A comparte con B y B con C, las tres son la misma persona), y Union-Find resume justo eso. Al unir los correos de cada cuenta, los correos de personas que se conectan por cadenas acaban con la misma raíz; agrupar por raíz da las cuentas fusionadas (ordenando los correos si lo piden). El nombre **no** sirve de llave: dos personas distintas pueden llamarse igual. Los dos bucles anidados funcionan en el caso fácil, pero no resuelven la transitividad.

### Un grafo no dirigido con 8 nodos ($0,\dots,7$) empieza sin aristas. Se agregan las aristas $(0,1),(2,3),(1,3),(4,5),(0,2),(6,7),(5,4)$, en ese orden, con Union-Find. ¿Cuántas componentes conexas quedan?
Número: 3
Tolerancia: 0
Por qué: se parte de 8 componentes y cada unión **que sí junta** resta una. $(0,1)$: 7. $(2,3)$: 6. $(1,3)$ junta $\{0,1\}$ con $\{2,3\}$: 5. $(4,5)$: 4. $(0,2)$: ya están juntos (ambos en $\{0,1,2,3\}$), no cuenta: sigue 4. $(6,7)$: 3. $(5,4)$: ya juntos, sigue 3. Las componentes son $\{0,1,2,3\}$, $\{4,5\}$ y $\{6,7\}$. Fórmula: $n$ menos el número de uniones exitosas, $8-5=3$.

### Redundant connection: un árbol de nodos $1,\dots,5$ recibe una arista de más. Las aristas llegan en este orden: $(1,2),(2,3),(3,4),(1,4),(1,5)$. Procesándolas con Union-Find, ¿en qué **posición** (contando desde 1) está la arista que cierra el ciclo?
Número: 4
Tolerancia: 0
Por qué: las tres primeras unen $1,2,3,4$ en una cadena. La cuarta, $(1,4)$, llega cuando `find(1)==find(4)`: ya están conectados, así que esa arista cierra un ciclo y es la redundante. La quinta, $(1,5)$, junta el nodo 5 y es válida. La regla es: la primera arista cuyo `unite` devuelve «ya estaban juntos». Si hubiera varias respuestas válidas, el problema pide la que aparece **última** en la entrada. Costo: $O(n\,\alpha(n))$.

### Kruskal sobre 5 vértices $0,\dots,4$ con aristas $(u,v,w)$: $(0,1,1),(0,2,4),(1,2,3),(1,3,2),(2,3,5),(3,4,7),(2,4,6)$. ¿Cuál es el peso total del MST?
Número: 12
Tolerancia: 0
Por qué: ordenadas por peso: $(0,1,1),(1,3,2),(1,2,3),(0,2,4),(2,3,5),(2,4,6),(3,4,7)$. Se toma $(0,1,1)$ y $(1,3,2)$ y $(1,2,3)$: tres uniones. $(0,2,4)$ y $(2,3,5)$ **cierran ciclos** y se descartan, porque 0, 2 y 3 ya están en la misma componente. Se toma $(2,4,6)$: une el vértice 4. Aristas elegidas: $1+2+3+6=12$, y son $4=V-1$, como debe ser. $(3,4,7)$ ya no se examina.

### Costo mínimo de conectar puntos: dados los puntos $(0,0),(2,2),(3,10),(5,2),(7,0)$, el costo de unir dos es la distancia Manhattan $|x_1-x_2|+|y_1-y_2|$. ¿Cuál es el costo mínimo para que todos queden conectados?
Número: 20
Tolerancia: 0
Por qué: es un MST sobre el grafo completo de los 5 puntos: 10 aristas. Las más baratas: $(2,2)$–$(5,2)$ cuesta 3; $(0,0)$–$(2,2)$ cuesta 4; $(5,2)$–$(7,0)$ cuesta 4. Con esas tres, los cuatro puntos de abajo ya están conectados. El punto $(3,10)$ se une por la mejor arista, a $(2,2)$ con $1+8=9$. Total: $3+4+4+9=20$. Con $n$ puntos hay $O(n^2)$ aristas, así que Kruskal cuesta $O(n^2\lg n)$ y Prim con arreglo $O(n^2)$; para este problema, Prim con arreglo suele ser lo mejor.

### Explica con tus palabras por qué Kruskal es correcto: ¿por qué la arista que toma siempre es segura, y por qué descarta bien las demás?
Respuesta modelo: cuando Kruskal examina $\{u,v\}$ y $u$, $v$ están en componentes distintas $C_u$ y $C_v$ del bosque que lleva, miro el corte $(C_u, V\setminus C_u)$. Las aristas ya tomadas no lo cruzan, porque cada una queda dentro de una componente: el corte es **respetado**. La arista $\{u,v\}$ lo cruza y es **ligera**: si otra más liviana lo cruzara, ya la habría examinado antes (orden creciente) y la habría tomado, porque en ese momento también unía dos componentes distintas. Por la propiedad del corte, agregarla sigue dentro de algún MST. Las aristas que descarta tienen sus dos extremos ya en la misma componente: tomarlas cerraría un ciclo, y un árbol no tiene ciclos. Al final hay $V-1$ aristas y es un MST. El costo es ordenar, $O(E\lg E)$, más $E$ operaciones de Union-Find.

### ¿Por qué `find` en Union-Find se escribe de forma **iterativa** y no recursiva, y por qué importa que `find` modifique el arreglo?
Respuesta modelo: la versión recursiva `parent[x] = find(parent[x])` es más corta, pero si el árbol tiene profundidad $\Theta(n)$ (por ejemplo, porque alguien unió sin tamaño), la recursión llega a esa profundidad y desborda la pila; con un millón de elementos eso es un fallo real. La versión iterativa hace dos pasadas, una para hallar la raíz $r$ y otra para colgar cada nodo del camino directo de $r$, sin usar pila. Sobre la mutación: `find` parece una consulta, pero la compresión **escribe** en `parent`. Por eso en C no se pasa un puntero `const`, en C++ no suele ser `const` (o se usa `mutable`, con riesgo de carreras de datos entre hilos), y en Rust es `&mut self`, que le dice al compilador que quien llama necesita acceso exclusivo.
