# L07 — Entrevista: Árboles binarios de búsqueda y AVL

## Resumen

**Definiciones**
- **BST:** árbol binario con una clave por nodo. **Invariante:** para todo nodo $x$, **todas** las claves del subárbol izquierdo son $<$ `x.key` y **todas** las del derecho son $>$ `x.key`. No basta comparar con los hijos.
- **Altura** $h$: nodos del camino más largo de la raíz a una hoja (vacío $=0$). Todo cuesta $O(h)$.
- **Recorridos:** in-order (izq, nodo, der), pre-order (nodo, izq, der), post-order (izq, der, nodo), por niveles (BFS con cola). **El in-order de un BST da las claves en orden creciente.**
- **Factor de balance:** $\text{bf} = h(\text{izq}) - h(\text{der})$. Un árbol es **AVL** si $\text{bf}\in\{-1,0,1\}$ en **todos** los nodos.
- **Rotación:** cambia 3 punteros en $O(1)$, preserva el invariante BST y el orden in-order; solo cambian las alturas.
- **Los cuatro casos** (nodo $t$ con $|\text{bf}|=2$): izquierda-izquierda $\to$ rotación simple a la derecha en $t$; derecha-derecha $\to$ simple a la izquierda; izquierda-derecha $\to$ izquierda en el hijo, luego derecha en $t$; derecha-izquierda $\to$ derecha en el hijo, luego izquierda en $t$.

**Complejidades para saber de memoria**

```
Operación                BST (peor caso)   BST aleatorio   AVL (peor caso)
find / insert / erase    O(n)              O(lg n) esperado  O(lg n)
min / max / sucesor      O(n)              O(lg n)           O(lg n)
recorrido in-order       Θ(n)              Θ(n)              Θ(n)
rango con r resultados   O(n)              O(lg n + r)       O(lg n + r)
```

```
Altura con n nodos:   BST con claves ordenadas  h = n
                      árbol perfecto            h = ⌈lg(n+1)⌉
                      AVL                       h < 1.4405 lg(n+2) - 0.3277
Mínimo de nodos de un AVL de altura h:  N(h) = N(h-1) + N(h-2) + 1
                      N = 0, 1, 2, 4, 7, 12, 20, 33, 54, ...   (N(h) = F(h+2) - 1)
```

**Cómo funciona**
- `find`: ir a la izquierda si $k <$ clave, a la derecha si $k >$, parar si es igual.
- `insert`: buscar $k$; el nodo nuevo se cuelga en el hijo vacío donde terminó la búsqueda (siempre es una hoja).
- `erase` (tres casos): sin hijos, se quita; con un hijo, el hijo ocupa su lugar; con dos hijos, el **sucesor** (mínimo del subárbol derecho, que no tiene hijo izquierdo) ocupa su lugar.
- `sucesor(k)`: si tiene subárbol derecho, es su mínimo; si no, es el **último ancestro al que se bajó por la izquierda**.
- AVL: se baja como en un BST y, **al volver** de la recursión, se llama `rebalance` en cada nodo del camino. La inserción hace a lo más **una** rotación (simple o doble); el borrado puede hacer una por nivel, $O(\lg n)$.

**Las 5 trampas clásicas**
1. «Validar un BST» comparando cada nodo solo con sus hijos es **incorrecto**: hay que pasar un rango $(\text{lo},\text{hi})$ hacia abajo, o verificar que el in-order sea estrictamente creciente.
2. Un BST **no** es $O(\lg n)$: con claves ordenadas es una lista y $h=n$. Solo el balanceado (AVL, rojinegro) lo garantiza.
3. En el caso izquierda-derecha, una rotación simple **no** arregla el desbalance: pasa al otro lado. Hace falta la doble.
4. Revisar «balanceado» llamando a `altura` en cada nodo cuesta $O(n^2)$ en el peor caso; devolviendo la altura desde abajo (y un centinela $-1$ si falla) cuesta $O(n)$.
5. El ancestro común más bajo (LCA) en un BST se encuentra bajando desde la raíz: el primer nodo cuya clave queda **entre** las dos claves (inclusive) es el LCA. Si ambas son menores, izquierda; si ambas mayores, derecha. $O(h)$, sin guardar caminos.

**Cómo lo dices en la entrevista**
«Un BST guarda las claves ordenadas: lo de la izquierda es menor y lo de la derecha mayor, en todo el subárbol. Buscar, insertar y borrar cuestan $O(h)$, y $h$ puede ser $n$ si las claves llegan ordenadas. Un AVL mantiene la diferencia de alturas de los hijos en a lo más 1 con rotaciones de $O(1)$, y eso da $h<1.44\lg n$, así que todo es $O(\lg n)$ en el peor caso. El in-order de un BST sale ordenado, y con eso resuelvo validar el árbol y el $k$-ésimo menor.»

## Preguntas

### Un árbol tiene raíz 10, hijo izquierdo 5, y el 12 es hijo **derecho** del 5. ¿Es un BST?
- [ ] Sí: cada hijo izquierdo es menor que su padre y cada hijo derecho es mayor que el suyo.
- [x] No: el 12 está en el subárbol izquierdo del 10 y $12>10$.
- [ ] Sí, porque el in-order da $5,10,12$.
- [ ] No, porque un nodo no puede tener un solo hijo.
Por qué: el invariante habla de **todas** las claves del subárbol, no solo de los hijos. El 12 es hijo derecho de 5 ($12>5$, bien) pero vive a la izquierda del 10, así que debería ser $<10$. Por eso el in-order real es $5,12,10$: no está ordenado. Moraleja de entrevista: mirar solo padre-hijo es la trampa clásica. Y un nodo con un solo hijo es perfectamente válido.

### Insertas en un BST vacío, en este orden, las claves $50,30,70,20,40,60,80,35$. ¿Cuál es la altura del árbol (contada en nodos)?
Número: 4
Tolerancia: 0
Por qué: el 50 es la raíz. $30$ y $70$ cuelgan de él; $20$ y $40$ de 30; $60$ y $80$ de 70. El 35 es menor que 50 y que 40, y mayor que 30, así que baja $50\to30\to40$ y se cuelga a la izquierda del 40. El camino más largo es $50,30,40,35$: 4 nodos. Sin el 35, el árbol sería perfecto, de altura 3.

### Con el BST de $50,30,70,20,40,60,80,35$ (insertados en ese orden), ¿cuál es su recorrido **post-order**?
- [ ] $20,30,35,40,50,60,70,80$
- [ ] $50,30,20,40,35,70,60,80$
- [x] $20,35,40,30,60,80,70,50$
- [ ] $50,30,70,20,40,60,80,35$
Por qué: post-order es izquierda, derecha, nodo: la raíz sale **al final**. Subárbol de 30: primero el 20, luego el subárbol de 40 (que da $35,40$), luego el 30: $20,35,40,30$. Subárbol de 70: $60,80,70$. Y al final el 50. La primera opción es el in-order (ordenado); la segunda es el pre-order; la última es el recorrido por niveles. Truco: el in-order siempre sale ordenado, así que si una opción lo es, no puede ser el post-order de un árbol con más de una clave.

### Con el mismo BST (insertas $50,30,70,20,40,60,80,35$), borras el 50 con la regla del sucesor. ¿Qué clave queda en la raíz?
- [ ] 40
- [x] 60
- [ ] 70
- [ ] 35
Por qué: el 50 tiene dos hijos (tercer caso). Su sucesor es el mínimo de su subárbol derecho: desde el 70 se baja siempre a la izquierda hasta el 60. El 60 no tiene hijo izquierdo, así que se desengancha fácil (queda el 70 con solo el hijo 80) y ocupa el lugar de la raíz. Sigue siendo BST: el 60 es mayor que todo el lado izquierdo (máximo 40) y menor que $70$ y $80$. El 40 sería el **predecesor**, que también funciona, pero el curso usa el sucesor.

### Quieres validar si un árbol es BST con este código. ¿Qué falla?
```python
def es_bst(t):
    if t is None:
        return True
    if t.izq and t.izq.clave >= t.clave:
        return False
    if t.der and t.der.clave <= t.clave:
        return False
    return es_bst(t.izq) and es_bst(t.der)
```
- [ ] Nada: es correcto y cuesta $O(n)$.
- [ ] Debería usar $\le$ en vez de $<$ al comparar con el hijo izquierdo.
- [x] Compara cada nodo solo con sus hijos: acepta un árbol con raíz 10, hijo izquierdo 5 y, bajo el 5, el 12.
- [ ] Es correcto pero cuesta $O(n^2)$ por la doble recursión.
Por qué: el invariante exige que **todo** el subárbol izquierdo sea menor que la raíz, y este código solo mira un nivel. En el árbol $10 \to 5 \to 12$ (12 a la derecha del 5): $5<10$ ✓, $12>5$ ✓, y el código responde `True`, pero el 12 está a la izquierda del 10. Dos arreglos correctos, ambos $O(n)$: (1) pasar un rango `es_bst(t, lo, hi)`: a la izquierda el máximo pasa a ser `t.clave`, a la derecha el mínimo; (2) hacer un in-order y comprobar que cada clave sea estrictamente mayor que la anterior.

### Inserción en un AVL: el nodo 30 queda con $\text{bf}=+2$, su hijo izquierdo es el 10, y el 20 cuelga a la **derecha** del 10 (el 10 no tiene hijo izquierdo). ¿Qué rotación repara el árbol?
- [ ] Una rotación simple a la derecha en el 30.
- [ ] Una rotación simple a la izquierda en el 10.
- [x] Una rotación a la izquierda en el 10 y luego una a la derecha en el 30 (doble).
- [ ] Ninguna: con $\text{bf}=+2$ hay que reconstruir el subárbol.
Por qué: es el caso izquierda-derecha. El lado alto es el izquierdo, pero dentro de él la altura está en el lado derecho (el 10 tiene $\text{bf}=-1$). Una rotación simple a la derecha en el 30 subiría el 10 y dejaría al 20 colgando a la **misma** profundidad, ahora del otro lado: el desbalance se muda a la derecha. Primero se rota a la izquierda en el 10 (queda el 20 con hijo izquierdo 10, que es el caso izquierda-izquierda) y luego a la derecha en el 30. Resultado: raíz 20 con hijos 10 y 30. Regla: doble solo si el hijo está inclinado **hacia el lado contrario**, estrictamente.

### Insertas $10,20,30,40,50,25$ (en ese orden) en un AVL vacío. ¿Cuántas rotaciones se hacen en total, contando la rotación doble como dos?
Número: 4
Tolerancia: 0
Por qué: se simula paso a paso. Tras $10,20,30$ el 10 queda con $\text{bf}=-2$ (derecha-derecha): una rotación simple a la izquierda, queda 20 con hijos 10 y 30 (1 rotación). Insertar 40 no desbalancea. Insertar 50 deja al 30 con $\text{bf}=-2$: otra rotación simple a la izquierda, queda 40 con hijos 30 y 50 (2 rotaciones). Insertar 25 la cuelga a la izquierda del 30, bajo el 40; el 20 queda con $\text{bf}=-2$ y su hijo derecho (40) está inclinado a la izquierda: caso derecha-izquierda, rotación a la derecha en el 40 y luego a la izquierda en el 20 (2 rotaciones más). Total $1+1+2=4$. El árbol final tiene raíz 30, hijos 20 y 40, y altura 3.

### ¿Cuál es la altura máxima de un AVL con 32 nodos?
Número: 6
Tolerancia: 0
Por qué: el AVL **más flaco** de altura $h$ tiene $N(h)=N(h-1)+N(h-2)+1$ nodos: $0,1,2,4,7,12,20,33,\dots$ para $h=0,1,2,\dots,7$. Para llegar a altura 7 hacen falta al menos 33 nodos; con 32 no alcanza. Con altura 6 sí cabe un árbol AVL (necesita al menos 20 y puede tener hasta 63). Es la trampa de «32 = $2^5$»: eso es el árbol perfecto, que es el **más bajo**; el AVL más alto es otro árbol, uno flaco, con forma de Fibonacci.

### ¿Cuál es la altura máxima de un AVL con 1000 nodos?
Número: 14
Tolerancia: 0
Por qué: se busca la mayor $h$ con $N(h)\le 1000$. La sucesión es $N(12)=376$, $N(13)=609$, $N(14)=986$, $N(15)=1596$. Como $986\le1000<1596$, la altura máxima es 14. Coincide con la cota $h<1.4405\lg(1002)-0.3277\approx14.03$. Comparación: un árbol perfecto con 1000 nodos tiene altura 10, y un BST con claves ordenadas, 1000. Por eso el AVL es «a lo más 44% más alto que el perfecto».

### En un BST con $50,30,70,20,40,60,80,35$ (insertados en ese orden), ¿cuál es el sucesor del 40?
- [ ] 35
- [ ] 30
- [ ] 70
- [x] 50
Por qué: el 40 no tiene hijo derecho, así que el sucesor no está abajo: es el **último ancestro al que se bajó por la izquierda**. El camino a 40 es $50\to30\to40$: del 50 se bajó a la izquierda (se guarda el 50), del 30 se bajó a la derecha (no cuenta). El sucesor es el 50. El 35 es el **predecesor** (el máximo del subárbol izquierdo del 40). Comprobación con el in-order: $20,30,35,40,50,\dots$.

### En el BST $50,30,70,20,40,60,80,35$ (insertados en ese orden), ¿cuál es el ancestro común más bajo (LCA) de 35 y 60?
- [ ] 30
- [ ] 40
- [ ] 70
- [x] 50
Por qué: se baja desde la raíz. En el 50: el 35 es menor y el 60 es mayor, es decir, las dos claves quedan **a lados distintos**, y ahí se separan: el 50 es el LCA. No hace falta guardar caminos: $O(h)$. Si las dos claves fueran, por ejemplo, 20 y 35, ambas son menores que 50 y se baja a la izquierda; en el 30 se separan (20 menor, 35 mayor), así que el LCA sería 30. Y si una de las claves es ancestro de la otra (como 30 y 35), el LCA es esa clave.

### ¿Cuánto cuesta comprobar si un árbol binario está balanceado (en cada nodo, las alturas de los hijos difieren a lo más en 1)?
- [ ] $O(\lg n)$ en cualquier árbol: solo hay que mirar la raíz.
- [ ] $O(n^2)$ en el peor caso, y no se puede mejorar.
- [x] $O(n)$ con una sola pasada que devuelve la altura de cada subárbol, y $-1$ si ese subárbol ya no está balanceado.
- [ ] $O(n\lg n)$ siempre, por la recursión.
Por qué: la versión ingenua llama a `altura(t.izq)` y `altura(t.der)` en cada nodo; en un árbol que es una lista, eso suma $n+(n-1)+\dots=\Theta(n^2)$. La versión buena recorre en post-order: `altura(t)` devuelve $1+\max(h_\text{izq},h_\text{der})$, o $-1$ si algún hijo devolvió $-1$ o si $|h_\text{izq}-h_\text{der}|>1$. Cada nodo se visita una vez: $\Theta(n)$. Mirar solo la raíz no sirve, porque el desbalance puede estar en cualquier nodo.

### Explica cómo encuentras el $k$-ésimo menor de un BST y cuánto cuesta.
Respuesta modelo: el in-order de un BST visita las claves en orden creciente, así que el $k$-ésimo menor es el $k$-ésimo nodo visitado. Lo hago con un in-order iterativo con una pila explícita: bajo por la izquierda apilando, saco un nodo, cuento uno, y si el contador llega a $k$ devuelvo su clave; si no, sigo con su subárbol derecho. Me detengo en cuanto llego a $k$. El costo es $O(h+k)$ de tiempo (bajar hasta el mínimo y avanzar $k$ pasos) y $O(h)$ de memoria para la pila; en el peor caso, $O(n)$. Si me piden hacerlo muchas veces, guardo en cada nodo el tamaño de su subárbol y bajo en $O(h)$: si el izquierdo tiene $s$ nodos, el $k$-ésimo está a la izquierda si $k\le s$, es el nodo actual si $k=s+1$, y si no, es el $(k-s-1)$-ésimo de la derecha.

### Explica por qué un AVL de $n$ nodos tiene altura $O(\lg n)$, y por qué eso no pasa con un BST cualquiera.
Respuesta modelo: en un BST cualquiera la forma depende del orden de inserción: si las claves llegan ordenadas, cada una se cuelga a la derecha de la anterior y el árbol es una lista, con $h=n$ y todo en $O(n)$. En un AVL, las alturas de los dos hijos difieren a lo más en 1. Cuento el mínimo de nodos $N(h)$ de un AVL de altura $h$: la raíz, un hijo de altura $h-1$ y otro de altura $h-2$, así que $N(h)=N(h-1)+N(h-2)+1$, que son números de Fibonacci ($N(h)=F_{h+2}-1$) y crecen como $\varphi^h$ con $\varphi\approx1.618$. Entonces $n\ge N(h)$ implica $h<1.4405\lg(n+2)-0.3277$, a lo más un 44% más alto que el árbol perfecto. Por eso `find`, `insert` y `erase` cuestan $O(\lg n)$ en el peor caso.

### Explica qué hace una rotación, por qué no rompe el invariante BST, y cuántas rotaciones puede necesitar una inserción y un borrado en un AVL.
Respuesta modelo: una rotación cambia tres punteros, en $O(1)$. En `rotate_right(y)`, con $x$ su hijo izquierdo: el subárbol derecho de $x$ pasa a ser hijo izquierdo de $y$, $y$ pasa a ser hijo derecho de $x$, y $x$ queda como la nueva raíz. No rompe el invariante porque el orden in-order es $A,x,B,y,C$ antes y después: ningún subárbol cambia por dentro, solo cambia quién cuelga de quién, y solo cambian las alturas ($A$ sube un nivel y $C$ baja uno). En un AVL, una inserción necesita a lo más **una** rotación (simple o doble), porque devuelve el subárbol a la altura que tenía antes de insertar y los ancestros ya no cambian. Un borrado puede necesitar una rotación en cada nivel del camino hacia la raíz, $O(\lg n)$ en total, porque tras rotar el subárbol puede quedar más bajo y el desbalance sube. Ambas siguen costando $O(\lg n)$.
