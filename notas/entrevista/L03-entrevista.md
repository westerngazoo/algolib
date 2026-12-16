# L03 — Entrevista: Listas ligadas y ownership

## Resumen

**Definiciones**
- **Lista simple:** cada nodo guarda un valor y `next`. La lista guarda `head` (y `size`). Invariante: desde `head` se llega a `NULL` tras `size` nodos, sin ciclos, y ningún nodo es alcanzable desde otra lista.
- **Lista doble:** cada nodo guarda `prev` y `next`; la lista guarda `head`, `tail` y `size`. Invariante clave: **simetría**, `n->next->prev == n`.
- **Centinela:** un nodo ficticio `s` sin dato, con la lista en ciclo `s ⇄ n_0 ⇄ … ⇄ s`. Vacía: `s.next == s.prev == s`. Elimina los casos «lista vacía» de `push` y `pop`.
- **Dueño** de un bloque: quien tiene la responsabilidad de liberarlo. Regla: **un solo dueño por bloque**. Cero dueños es una fuga; dos dueños es doble liberación.
- **Apuntar no es poseer.** En una lista doble, cada nodo es apuntado por dos vecinos, pero solo uno (o la lista) lo posee.

**Complejidades para saber de memoria**

```
Operación                         Arreglo       Simple            Doble
get(i)                            O(1)          O(i)              O(min(i, n-i))
push_front / pop_front            Θ(n)          O(1)              O(1)
push_back                         O(1) am.      O(1) con cola     O(1)
pop_back                          O(1)          Θ(n)              O(1)
quitar un nodo que YA tienes      Θ(n)          Θ(n) (¡antes!)    O(1)
insertar después de un nodo       Θ(n)          O(1)              O(1)
```

```
Problema de entrevista            Tiempo     Memoria extra
Invertir una lista (in-place)     O(n)       O(1)
Ciclo con Floyd (lenta/rápida)    O(n)       O(1)
Nodo del medio (lenta/rápida)     O(n)       O(1)
Mezclar dos listas ordenadas      O(n + m)   O(1) reenganchando
Quitar el n-ésimo desde el final  O(n)       O(1), una sola pasada
Destruir una lista (iterativo)    O(n)       O(1) de pila
Destruir con destructor por defecto  O(n)    Θ(n) de pila (¡recursivo!)
```

**Cómo funciona**
- **Invertir:** `prev = NULL; cur = head;` y en cada vuelta: `sig = cur.next; cur.next = prev; prev = cur; cur = sig`. Al final `head = prev`. Invariante: `prev` es el prefijo ya invertido, `cur` es el resto.
- **Floyd:** una lenta avanza 1 y una rápida avanza 2. Si hay ciclo se encuentran; si no, la rápida llega a `NULL`. Para hallar el inicio del ciclo: cuando se encuentran, pon una en `head` y mueve ambas de 1 en 1; se encuentran en el inicio.
- **Medio:** lenta de 1, rápida de 2, `while fast && fast->next`. Cuando la rápida termina, la lenta está en el medio.
- **Mezclar:** un nodo *dummy* de arranque, una cola `t`; en cada vuelta se engancha el menor de los dos frentes. Al agotar una lista, se engancha el resto de la otra de golpe.
- **n-ésimo desde el final:** con un *dummy* delante de `head`, avanza la adelantada $n$ pasos; luego avanzan las dos hasta que la adelantada llegue al último nodo. La atrasada queda justo **antes** del que se borra.
- **Rust:** `Box<T>` es propiedad única. La lista simple es `Option<Box<Node>>` y se programa en Rust seguro con `take()`. La lista doble no cabe en `Box`: se usa `NonNull` + `unsafe` encapsulado (como `std::collections::LinkedList`), `Rc`/`Weak`, o una arena con índices.
- **C++:** `unique_ptr<Node> next` para la simple (RAII: el destructor libera). Para la doble, punteros crudos y la lista es dueña; copiar se prohíbe (`= delete`).

**Las 5 trampas clásicas**
1. `free(n); n = n->next;` lee un nodo ya liberado: **uso después de liberar**. Guarda `sig` antes de liberar.
2. En `reverse`, olvidar guardar `sig` antes de reescribir `cur.next`: pierdes el resto de la lista.
3. En la lista doble, `pop_back` que deja la lista vacía debe poner **también** `head = NULL`; y `push_front` en lista vacía debe poner `tail = n`.
4. El destructor por defecto de `unique_ptr`/`Box` es **recursivo**: con un millón de nodos, desborda la pila. Desengancha antes de destruir.
5. Un ciclo de referencias fuertes (`shared_ptr`, `Rc`) **nunca se libera**: es una fuga, no un UB. Rompe el ciclo con `weak_ptr`/`Weak`. El conteo de referencias no recupera ciclos; un recolector con trazado (Java, Go) sí.

**Cómo lo dices en la entrevista**
«Una lista simple da $O(1)$ al frente y $O(i)$ para llegar al elemento $i$; la doble añade `prev` y por eso `pop_back` y quitar un nodo que ya tengo cuestan $O(1)$. Para invertir uso tres punteros, `prev`, `cur` y `sig`, con $O(1)$ de memoria; para ciclo y mitad, dos punteros a distinta velocidad. Lo que más cuido es el ownership: cada nodo tiene un solo dueño que lo libera, nunca leo un nodo después de liberarlo, y destruyo la lista con un ciclo, no con recursión. En Rust la lista doble necesita `unsafe` encapsulado porque `Box` no permite dos dueños.»

## Preguntas

### Tienes una lista simple con puntero a `head` y a `tail`. ¿Cuánto cuesta `pop_back`?
- [ ] $O(1)$, porque tienes `tail`.
- [x] $\Theta(n)$, porque hay que llegar al penúltimo nodo.
- [ ] $O(\lg n)$
- [ ] $O(1)$ amortizado.
Por qué: para quitar la cola hay que poner `next = NULL` en el **penúltimo** nodo, y la lista simple no tiene `prev`: la única forma de llegar a él es recorrer desde `head`, $n-1$ pasos. Tener `tail` solo ayuda a `push_back`. Por eso la cola con lista simple pone los elementos por `tail` y los saca por `head`. Con lista doble, `tail->prev` está a un paso y `pop_back` cuesta $O(1)$.

### Tienes **solo** un puntero `p` a un nodo de una lista simple (no a `head`) y quieres quitar ese nodo. ¿Qué es cierto?
- [ ] Es $O(1)$: `p->prev->next = p->next`.
- [x] Para quitarlo de verdad hay que conocer a su anterior: $\Theta(n)$ desde `head`, o $O(1)$ si copias el valor del siguiente en `p` y quitas el siguiente (que falla en la cola).
- [ ] Es imposible hacerlo.
- [ ] Es $O(\lg n)$ con búsqueda binaria.
Por qué: la lista simple no tiene `prev`, así que `p->prev` no existe. El truco clásico: copiar `p->next->v` en `p` y borrar `p->next`. Es $O(1)$, pero no sirve si `p` es el último nodo (no hay siguiente) y además **cambia qué nodo se libera**: otros punteros a `p->next` quedan colgantes. En una lista doble, quitar un nodo que ya tienes es $O(1)$ limpio. Esa es la razón de ser de la lista doble en una caché LRU.

### ¿Qué falla en este código que libera una lista simple?
```c
void liberar(Nodo *n) {
    while (n != NULL) {
        free(n);
        n = n->next;
    }
}
```
- [ ] Nada: libera todos los nodos.
- [ ] Fuga de memoria: no libera el último.
- [x] Uso después de liberar: lee `n->next` de un nodo ya liberado.
- [ ] Doble liberación del primer nodo.
Por qué: después de `free(n)`, el bloque ya no es nuestro; leer `n->next` es comportamiento indefinido (ASan lo reporta como *heap-use-after-free*). A veces «funciona» porque el contenido sigue ahí, que es lo que hace peligroso este error. La corrección es guardar el siguiente **antes** de liberar: `Nodo *sig = n->next; free(n); n = sig;`.

### ¿Qué problema resuelve un nodo centinela circular en una lista doble?
- [ ] Hace $O(1)$ el acceso por índice.
- [ ] Permite listas de tamaño infinito.
- [x] Elimina los casos especiales de lista vacía en `push` y `pop`: todo es «insertar entre `a` y `b`».
- [ ] Evita tener que liberar los nodos.
Por qué: sin centinela, `head` y `tail` pueden ser `NULL`, y cada operación necesita un caso «vacía» (por ejemplo, `tail = n` en `push_front`). Con centinela, la lista vacía es `s.next == s.prev == s`, y `push_front` y `push_back` son la misma función `insertar_entre(a, b, x)`. El precio es un nodo extra por lista, y que el centinela no tiene dato: `front()` de una lista vacía debe devolver «nada». `std::list` de libstdc++ lo usa.

### En C++, una lista doble usa punteros crudos y la lista es dueña de todos los nodos. ¿Por qué se declara `ListaDoble(const ListaDoble&) = delete`?
- [ ] Porque copiar una lista siempre es $O(n)$.
- [ ] Porque `delete` es más rápido que el copiar.
- [x] Porque una copia de bits tendría dos dueños para los mismos nodos, y ambos los liberarían: doble liberación.
- [ ] Porque los punteros crudos no se pueden copiar.
Por qué: el constructor de copia por defecto copia los **punteros**, no los nodos. Entonces dos listas apuntan a los mismos nodos, y al destruirse cada una hace `delete` sobre ellos: **doble liberación**, que es comportamiento indefinido. La regla de oro es un dueño por bloque. Salidas: prohibir la copia, o escribir una copia profunda que cree nodos nuevos; y el movimiento debe dejar la lista origen vacía (con `size == 0`).

### ¿Por qué una lista doble no se puede hacer con `Box<Node>` en Rust seguro?
- [ ] Porque `Box` no permite punteros a la memoria dinámica.
- [ ] Porque Rust no admite estructuras con ciclos de ningún tipo.
- [x] Porque `Box` es propiedad única, y en una lista doble cada nodo interno lo apuntarían dos vecinos.
- [ ] Porque `Box` cuesta $O(n)$ por nodo.
Por qué: un `Box` es dueño exclusivo de su contenido: no hay forma segura de que dos `Box` apunten al mismo nodo, y el compilador rechaza el intento (el nodo «se movió»). Hay tres salidas: `Rc<RefCell<Node>>` con `Weak` en `prev` (verboso, con costo en ejecución), `NonNull` + `unsafe` con la lista como dueña de todos los nodos (lo que hace `std::collections::LinkedList`), o una arena con índices. En todas hay que separar **apuntar** de **poseer**.

### ¿Qué pasa con dos nodos `a` y `b` que se apuntan entre sí con `shared_ptr` (o `Rc`), cuando ya nadie más los referencia?
- [ ] Se liberan los dos, porque no son alcanzables.
- [ ] Es un doble `free`: comportamiento indefinido.
- [x] Nunca se liberan: es una fuga, pero no es comportamiento indefinido.
- [ ] Se libera solo uno, el primero que se creó.
Por qué: cada objeto tiene contador $\ge 1$ porque su vecino lo apunta, y ese vecino solo se liberaría si el otro lo liberara antes: ninguno puede ser el primero. No hay acceso a memoria liberada ni doble liberación, solo memoria que ya no se puede usar; Rust considera las fugas *seguras*. Solución: que una dirección sea `weak_ptr`/`Weak` (no cuenta). Un recolector con trazado (Java, Go) sí recupera el ciclo, porque decide por alcanzabilidad.

### Una lista simple de $10^6$ nodos con `unique_ptr<Node> next` se destruye con el destructor por defecto. ¿Qué sucede?
- [ ] Se destruye en $O(1)$ de pila, porque `unique_ptr` es inteligente.
- [ ] Se produce una fuga, porque `unique_ptr` no libera listas.
- [x] Probable desbordamiento de pila (*stack overflow*): la destrucción es recursiva, de profundidad $n$.
- [ ] Doble liberación del primer nodo.
Por qué: el destructor del nodo $j$ destruye su `next` antes de retornar, así que con $n$ nodos hay $n$ destructores activos en la pila ($\Theta(n)$ marcos). Con una pila de 8 MiB, se desborda alrededor de $10^5$ a $10^6$ nodos. La solución es **desenganchar antes de destruir**: `while (n) n = std::move(n->next);`, o en Rust `n = b.next.take();`. La misma trampa aparece en el movimiento por defecto (`= default`), que destruye la lista vieja con el destructor recursivo.

### Una lista simple tiene un ciclo con 3 nodos antes del ciclo (índices 0, 1, 2) y un ciclo de 4 nodos (índices 3, 4, 5, 6; el 6 apunta al 3). Con Floyd (lenta de 1, rápida de 2, ambas desde el índice 0), ¿cuántas vueltas del ciclo se hacen hasta que se encuentran?
Número: 4
Tolerancia: 0
Por qué: se simula. Vuelta 1: lenta en 1, rápida en 2. Vuelta 2: lenta en 2, rápida en 4. Vuelta 3: lenta en 3, rápida en 6. Vuelta 4: lenta en 4; la rápida pasa de 6 a 3 y luego a 4. Se encuentran en el índice 4 tras 4 vueltas. En general, cuando la lenta entra al ciclo, la rápida ya está dentro, y la distancia entre ellas baja en 1 por vuelta, así que se encuentran en menos de una vuelta completa de la lenta: $O(n)$ en total y $O(1)$ de memoria.

### El nodo del medio con lenta/rápida, `while (fast && fast->next)`, en una lista de $n=10$ nodos. ¿Cuántas iteraciones hace el ciclo?
Número: 5
Tolerancia: 0
Por qué: la rápida visita los índices 0, 2, 4, 6, 8 (cinco iteraciones) y en la quinta pasa a `NULL`. En ese momento la lenta está en el índice 5, el **segundo** de los dos nodos del medio (los medios son el 4 y el 5). Para $n$ impar, por ejemplo 7, hace $\lfloor 7/2\rfloor = 3$ iteraciones y la lenta queda en el índice 3, el medio exacto. En general son $\lfloor n/2\rfloor$ iteraciones.

### Mezclas las listas ordenadas $\langle 1,4,7\rangle$ y $\langle 2,3,9,10\rangle$ con `merge`: en cada vuelta compara los dos frentes y engancha el menor; cuando una lista se agota, engancha el resto de la otra sin comparar. ¿Cuántas comparaciones se hacen en total?
Número: 5
Tolerancia: 0
Por qué: se compara 1 con 2 (sale 1); 4 con 2 (sale 2); 4 con 3 (sale 3); 4 con 9 (sale 4); 7 con 9 (sale 7). Son 5 comparaciones, y en ese punto la primera lista se agotó: el resto $\langle 9,10\rangle$ se engancha de una vez. El máximo posible es $n+m-1 = 6$, que se alcanza cuando las listas se intercalan hasta el final; el mínimo es $\min(n,m)$. El costo total es $O(n+m)$, sin crear nodos, solo reenganchando.

### En una lista simple de 8 nodos (índices 0 a 7) quieres quitar el 3.º **desde el final** (el 1.º desde el final es el índice 7). ¿Qué índice (base 0) tiene el nodo que se quita?
Número: 5
Tolerancia: 0
Por qué: el $k$-ésimo desde el final es el índice $n-k$. Aquí, $8-3 = 5$. Comprobación: desde el final, el índice 7 es el 1.º, el 6 el 2.º y el 5 el 3.º. Con una sola pasada: se pone un *dummy* delante de `head`, la adelantada avanza 3 pasos, y luego avanzan las dos juntas hasta que la adelantada llega al último nodo (índice 7). La atrasada queda en el índice 4, justo **antes** del nodo a quitar: allí se hace `atrasada->next = atrasada->next->next`. El *dummy* evita un caso especial cuando se quita la cabeza.

### Explica cómo inviertes una lista simple en el sitio y por qué es correcto.
Respuesta modelo: uso dos punteros, `prev = NULL` y `cur = head`, más un temporal `sig`. En cada vuelta: guardo `sig = cur->next`, reenganchando `cur->next = prev`, avanzo `prev = cur` y `cur = sig`. Al final `head = prev`. Cuesta $O(n)$ de tiempo y $O(1)$ de memoria, sin crear nodos. Es correcto por un invariante de ciclo: antes de la vuelta $j$, `prev` representa los primeros $j$ elementos ya invertidos y `cur` el resto en orden, sin nodos compartidos. Inicialmente `prev` es vacío y `cur` es toda la lista; cada vuelta pasa un nodo de una cadena a la otra; al terminar `cur` es `NULL` y `prev` es la lista invertida. El error típico es no guardar `sig` antes de cambiar `cur->next`: se pierde el resto de la lista.

### Explica cómo detecta Floyd un ciclo en una lista simple y cómo encuentras el nodo donde empieza.
Respuesta modelo: pongo dos punteros en `head`: la lenta avanza 1 y la rápida avanza 2. Si no hay ciclo, la rápida llega a `NULL` y termino. Si hay ciclo, cuando la lenta entra, la rápida ya está dentro, y como se acercan 1 paso por vuelta, se encuentran antes de que la lenta dé una vuelta completa al ciclo: $O(n)$ tiempo y $O(1)$ memoria, a diferencia de un conjunto de nodos visitados, que usa $O(n)$ de memoria. Para encontrar el inicio, cuando se encuentran pongo un puntero en `head` y dejo el otro donde se encontraron; los muevo de 1 en 1 y se encuentran justo en el nodo donde empieza el ciclo. Funciona porque la distancia de `head` al inicio es igual a la distancia que le falta a la lenta, desde el punto de encuentro, para dar la vuelta hasta el inicio, módulo la longitud del ciclo.

### Explica quién es el dueño de los nodos en una lista simple y en una lista doble, y cómo se expresa en C++ y en Rust.
Respuesta modelo: dueño es quien tiene la responsabilidad de liberar el bloque, y cada bloque debe tener exactamente uno: cero es fuga y dos es doble liberación. En una lista simple, la lista es dueña del primer nodo y cada nodo del siguiente: es una cadena, un árbol degenerado, así que se expresa con punteros únicos, `unique_ptr<Node> next` en C++ y `Option<Box<Node>>` en Rust; al destruir la raíz, se destruye todo (con la advertencia de que es recursivo y hay que desenganchar en un ciclo). En una lista doble, cada nodo lo apuntan dos vecinos, pero **apuntar no es poseer**: la lista es la dueña de todos los nodos y los enlaces son punteros crudos. En C++ la lista hace `new` en cada `push`, `delete` en cada `pop` y prohíbe la copia. En Rust, `Box` no lo permite, así que se usa `NonNull` con `unsafe` encapsulado y una API pública segura, o `Rc`/`Weak` con `prev` débil.
