# L02 — Entrevista: Vector, memoria y arreglos

## Resumen

**Definiciones**
- **TAD Secuencia:** lista $\langle x_0,\dots,x_{n-1}\rangle$ con el orden que decide el usuario. Operaciones: `len`, `get(i)`/`set(i,x)`, `insert(i,x)`, `erase(i)`, `push_back`/`pop_back`.
- **Arreglo dinámico (Vector):** bloque contiguo con tamaño $k$ y capacidad $m\ge k$. Si `push_back` encuentra $k=m$, pide un bloque de $2m$, copia los $k$ elementos y libera el viejo.
- **Tamaño $s(T)$ y alineación $a(T)$:** un `T` solo vive en direcciones múltiplo de $a(T)$, y siempre $a(T)\mid s(T)$. Por eso hay **relleno** (*padding*).
- **Dirección del elemento $i$:** $p + i\cdot s(T)$: una multiplicación y una suma, por eso `get(i)` es $O(1)$.
- **Invariante del Vector:** celdas $[0,k)$ vivas, celdas $[k,m)$ crudas, $k\le m$.

**Complejidades para saber de memoria**

```
Operación             Arreglo dinámico        Lista ligada
get(i), set(i,x)      O(1)                    O(i)
push_back             O(1) amortizado         O(1) con puntero a la cola
pop_back              O(1)                    O(n) (O(1) si es doble)
insert(i,x)/erase(i)  O(n-i+1)                O(i) para llegar + O(1)
insert(0,x)           Θ(n)                    O(1)
recorrer              Θ(n), muy rápido        Θ(n), lento (caché)
```

```
Movimientos con espacio libre:  insert(i) = n-i   erase(i) = n-i-1
n × insert(0)                   n(n-1)/2 = Θ(n²)
n × push_back, duplicando       < 2n copias en total
reserve(N) y luego N push_back  0 realojos, 1 por operación
push_back + shrink_to_fit       Θ(n²) en total
```

**Cómo funciona**
- Con factor de crecimiento 2, las copias de $n$ `push_back` son $1+2+4+\dots<2n$: $O(1)$ amortizado. Con un incremento fijo (+10) son $\Theta(n^2)$.
- `insert` mueve de **derecha a izquierda** (empieza por el último). `erase` mueve de izquierda a derecha.
- Al realojar, el bloque viejo se libera: todo puntero, referencia e iterador queda colgante (UB). Si $k<m$, no se invalida nada (salvo lo que está después del punto de inserción o borrado).
- Caché: el procesador trae líneas de 64 bytes y adivina los accesos secuenciales; un arreglo contiguo las aprovecha y una lista dispersa no.

**Las 5 trampas clásicas**
1. `push_back` es $O(1)$ **amortizado**; una llamada suelta puede costar $\Theta(n)$.
2. Insertar en el medio de una lista ligada es $O(1)$ **solo si ya tienes el nodo**; llegar a él cuesta $O(i)$.
3. `erase(it)` dentro de un ciclo invalida `it`: usa `it = v.erase(it)` o el patrón *erase-remove*.
4. `malloc(n * sizeof(T))` puede desbordar y reservar un bloque diminuto: comprueba `n > SIZE_MAX / sizeof(T)` antes.
5. Dos punteros desde los extremos exigen un arreglo **ordenado**; en uno desordenado se pierden parejas.

**Cómo lo dices en la entrevista**
«Un vector es un bloque contiguo con tamaño y capacidad. Leer por índice es $O(1)$ porque es una dirección base más $i$ por el tamaño del elemento. Al llenarse, duplica la capacidad y copia, así que `push_back` es $O(1)$ amortizado; insertar o borrar en el medio es $O(n)$ por el corrimiento. Si conozco el tamaño final uso `reserve`, y si guardo punteros a elementos, sé que un realojo los invalida. Frente a una lista ligada, el vector gana en la práctica por la localidad de caché.»

## Preguntas

### ¿Cuántos bytes ocupa `struct { char a; short b; int c; char d; }`? Alineaciones: `char` 1, `short` 2, `int` 4.
Número: 12
Tolerancia: 0
Por qué: `a` va en el offset 0. `b` necesita un múltiplo de 2: offset 2 (1 byte de relleno). `c` necesita un múltiplo de 4: offset 4. `d` va en el offset 8. Los campos terminan en $8+1=9$, y el tamaño se redondea al múltiplo de la mayor alineación (4): $\lceil 9/4\rceil\cdot 4 = 12$. Si reordenas a `int c; short b; char a; char d;`, terminan en 8 y el tamaño es 8. El orden de los campos cambia el tamaño.

### Un `struct { int x; char c; }` con `int` de 4 bytes y alineación 4. ¿Por qué `sizeof` vale 8 y no 5?
- [ ] Porque `char` en un `struct` siempre ocupa 4 bytes.
- [x] Porque el tamaño debe ser múltiplo de la alineación, para que en un arreglo el segundo elemento también quede alineado.
- [ ] Porque el compilador reserva 3 bytes de cabecera en cada `struct`.
- [ ] Porque `malloc` redondea todo a potencias de 2.
Por qué: si el tamaño fuera 5, un arreglo `T[2]` pondría el elemento 1 en la dirección $p+5$, que no es múltiplo de 4, y el `int` quedaría desalineado. Como $s=(q_2-q_1)\,a$, el tamaño siempre es múltiplo de la alineación. Los 3 bytes sobrantes son relleno al final. `char` sigue ocupando 1 byte, y la regla vale aunque no uses `malloc`.

### Un vector tiene $k=10$ elementos y espacio libre. ¿Cuántos movimientos de corrimiento hace `insert(2, x)`?
Número: 8
Tolerancia: 0
Por qué: `insert(i, x)` mueve los elementos $x_i,\dots,x_{k-1}$ una posición a la derecha: son $k-i = 10-2 = 8$ movimientos, más una escritura para $x$. Se mueven de derecha a izquierda, empezando por el último; si empezaras por $x_2$, lo pisarías antes de moverlo.

### Insertas 10 elementos, cada uno al **frente** (`insert(0, x)`), en un vector que empieza vacío. ¿Cuántos movimientos de corrimiento hay en total?
Número: 45
Tolerancia: 0
Por qué: la inserción número $j$ (con $j=0,\dots,9$) encuentra $j$ elementos y los mueve todos: $0+1+2+\dots+9 = \frac{10\cdot 9}{2} = 45$. En general son $\binom{n}{2}=\Theta(n^2)$. Con $n=1000$ son 499 500 movimientos; por eso, si necesitas añadir al frente muchas veces, un vector no es la estructura correcta.

### Un vector empieza vacío, con capacidad 0. El primer `push_back` reserva capacidad 1 y cada vez que se llena la capacidad se duplica. Haces 20 `push_back`. ¿Cuántas copias de elementos por realojamiento se hacen en total?
Número: 31
Tolerancia: 0
Por qué: se realoja cuando el tamaño es 1, 2, 4, 8 y 16, y cada vez se copian esos elementos: $1+2+4+8+16=31$. (El primer `push_back`, con tamaño 0, reserva pero copia 0.) La capacidad final es 32. Esta suma geométrica siempre es menor que $2n$, por eso el costo amortizado por `push_back` es $O(1)$: 31 copias repartidas entre 20 operaciones son menos de 2 por operación.

### Un vector aumenta su capacidad en 10 celdas cada vez que se llena (no la duplica). ¿Cuánto cuestan $n$ `push_back` en total?
- [ ] $\Theta(n)$, igual que con duplicación.
- [ ] $\Theta(n\lg n)$.
- [x] $\Theta(n^2)$, porque las copias suman $0+10+20+\dots\approx n^2/20$.
- [ ] $\Theta(\sqrt n)$.
Por qué: se realoja cada 10 inserciones, y el $j$-ésimo realojo copia unos $10j$ elementos. Con $n/10$ realojos, la suma es $10\cdot\frac{(n/10)^2}{2}=\frac{n^2}{20}$. Con $n=1000$ son 49 500 copias, contra menos de 2000 con duplicación. Para tener $O(1)$ amortizado, la capacidad tiene que crecer por un **factor** (2, o 1.5), no por una constante.

### ¿Qué imprime este programa de C++?
```cpp
std::vector<int> v;
v.reserve(10);
v.push_back(1); v.push_back(2); v.push_back(3);
int& r = v[0];
v.push_back(4);
std::cout << r;
```
- [ ] Comportamiento indefinido: `push_back` siempre invalida las referencias.
- [ ] No compila: no se puede tener una referencia a un elemento de un vector.
- [x] Imprime 1: con $k=3<m=10$ no hay realojamiento, así que `r` sigue válida.
- [ ] Imprime 4, porque `r` apunta al último elemento insertado.
Por qué: `reserve(10)` garantiza capacidad al menos 10, y el cuarto `push_back` encuentra $k=3<m$: escribe en una celda cruda y el bloque no se mueve. Sin la línea de `reserve`, el mismo programa sería UB (con capacidad 3 y tamaño 3, el `push_back` realoja y `r` queda colgante). La regla es: se invalida cuando hay realojamiento, no en cada `push_back`.

### Quieres borrar los pares de un `std::vector<int>`. ¿Qué tiene de malo este código?
```cpp
for (auto it = v.begin(); it != v.end(); ++it)
    if (*it % 2 == 0) v.erase(it);
```
- [ ] Nada: `erase` deja el iterador válido y apuntando al siguiente.
- [ ] Solo es lento, porque cada `erase` cuesta $O(n)$; el resultado es correcto.
- [x] `erase(it)` invalida `it` (y los posteriores); además, `++it` salta el elemento que se corrió a esa posición. Hay que usar `it = v.erase(it)`.
- [ ] No compila: `erase` no acepta un iterador.
Por qué: después de `erase(it)`, los elementos se corrieron a la izquierda y `it` ya no se puede usar (UB). Aun si funcionara en la práctica, con $\langle 2,4,5\rangle$ borrarías el 2, el 4 pasaría a la posición 0 y `++it` lo saltaría. Solución: `it = v.erase(it)` si borras y `++it` solo si no. Más corto y $O(n)$ en total: `v.erase(std::remove_if(v.begin(), v.end(), es_par), v.end())`.

### Tienes un puntero al nodo $i$ de una lista ligada y un índice $i$ en un arreglo dinámico. Para insertar un elemento justo en esa posición, ¿qué afirmación es correcta?
- [ ] La lista cuesta $O(1)$ y el arreglo $O(1)$ amortizado.
- [x] Con el nodo en la mano, la lista cuesta $O(1)$; el arreglo cuesta $O(n-i)$ por el corrimiento. Pero si solo tienes el índice, llegar al nodo cuesta $O(i)$.
- [ ] La lista siempre cuesta $O(1)$, incluso si no tienes el nodo.
- [ ] El arreglo cuesta $O(\lg n)$ con búsqueda binaria.
Por qué: la lista solo gana en la inserción **dada la posición como nodo**. Casi siempre tienes un índice o una clave, y recorrer cuesta $O(i)$, lo que borra la ventaja. El arreglo, además, tiene $O(1)$ de acceso aleatorio, el corrimiento es una copia contigua que el hardware hace muy rápido, y la búsqueda binaria encuentra la posición pero no evita el corrimiento.

### Lees este código en Python. Con `a = [3, 2, 2, 3, 4]` y `val = 3`, ¿qué contiene `a[:w]` al terminar?
```python
def quitar(a, val):
    w = 0
    for r in range(len(a)):
        if a[r] != val:
            a[w] = a[r]
            w += 1
    return w
```
- [ ] `[3, 3]`
- [x] `[2, 2, 4]`
- [ ] `[2, 2, 4, 3, 4]`, con `w = 5`
- [ ] `[4, 2, 2]`
Por qué: `r` lee y `w` escribe; `w` nunca pasa a `r`. Los elementos distintos de 3 se copian en orden: 2, 2, 4, y `w` termina en 3. El arreglo completo queda `[2, 2, 4, 3, 4]`: lo que hay después de `w` es basura, y por eso se devuelve `w`. Costo $O(n)$ en tiempo y $O(1)$ de memoria extra, y conserva el orden.

### Quieres encontrar dos números que sumen `target` con dos punteros, `i = 0` y `j = n-1`: si `a[i]+a[j]` es mayor que `target`, `j--`; si es menor, `i++`. Con `a = [4, 1, 2, 5]` y `target = 3`, ¿qué pasa?
- [ ] Encuentra 1 y 2, porque dos punteros siempre funcionan.
- [ ] Encuentra 4 y 5.
- [x] No encuentra nada, aunque 1 + 2 = 3: el método solo es correcto si el arreglo está ordenado.
- [ ] Se queda en un ciclo infinito.
Por qué: $4+5=9>3$, $j$ baja; $4+2=6>3$, $j$ baja; $4+1=5>3$, $j$ baja y se cruzan: nunca se probó la pareja (1, 2). El argumento de descarte («si la suma es grande, $a[j]$ no sirve con nadie») solo vale si $a[i]\le a[i+1]\le\dots$. Opciones: ordenar primero ($O(n\lg n)$) y usar dos punteros ($O(n)$), o usar una tabla hash ($O(n)$ esperado, $O(n)$ memoria).

### Rotar `[1,2,3,4,5,6,7]` a la **derecha** 3 posiciones, en sitio y con $O(1)$ de memoria extra. ¿Qué secuencia de pasos da `[5,6,7,1,2,3,4]`?
- [ ] Invertir los primeros 3 y luego invertir los últimos 4.
- [x] Invertir todo el arreglo, luego invertir los primeros $k=3$ y luego invertir los últimos $n-k=4$.
- [ ] Invertir solo los últimos 3 elementos.
- [ ] Intercambiar `a[i]` con `a[i+3]` para cada $i$.
Por qué: invertir todo da `[7,6,5,4,3,2,1]`; invertir los primeros 3 da `[5,6,7,...]` y los últimos 4 da `[...,1,2,3,4]`: `[5,6,7,1,2,3,4]`. Cada elemento se toca $O(1)$ veces: $O(n)$ y $O(1)$. Primer distractor: sin invertir todo antes, rota hacia la izquierda y obtienes `[4,5,6,7,1,2,3]`. Trampa clásica: si $k\ge n$, usa $k \bmod n$ primero.

### Explica con tus palabras por qué recorrer un arreglo es mucho más rápido que recorrer una lista ligada con el mismo número de elementos, aunque ambos sean $\Theta(n)$.
Respuesta modelo: la notación asintótica cuenta operaciones, pero no el costo de cada acceso a memoria. El procesador trae de la memoria **líneas de caché** de 64 bytes (varios elementos contiguos de una vez) y además adivina los accesos secuenciales para traerlos antes de pedirlos (*prefetching*). El arreglo guarda los elementos contiguos, así que casi todos los accesos son aciertos de caché, de unos 1 ns. Los nodos de una lista están dispersos en el heap: cada salto de puntero suele ser un fallo de caché, de unos 100 ns, y el *prefetcher* no puede predecirlo. Además la lista gasta memoria en punteros. Por eso es habitual que el arreglo sea un orden de magnitud más rápido: el modelo RAM es correcto, pero esconde constantes que a veces deciden.

### Tienes un puntero a un elemento de un `std::vector` y haces `push_back`. Explica cuándo el puntero queda inválido, por qué, y cómo lo evitas.
Respuesta modelo: el vector guarda sus elementos en un bloque contiguo. Si `push_back` encuentra el tamaño igual a la capacidad, reserva un bloque nuevo (el doble), reubica los elementos allí y **libera el bloque viejo**: todo puntero, referencia o iterador anterior apunta a memoria liberada, y usarlo es comportamiento indefinido. Si hay capacidad libre, el bloque no se mueve y el puntero sigue válido (aunque `insert` o `erase` en medio sí invalidan lo que esté después del punto de cambio, por el corrimiento). Para evitarlo: no guardar punteros entre operaciones que puedan crecer; guardar **índices** en lugar de punteros; llamar `reserve` con el tamaño final si se conoce; o recalcular el puntero después de cada inserción. En Rust el compilador lo rechaza, porque `push` necesita `&mut v` mientras el préstamo inmutable sigue vivo.

### Explica por qué `push_back` en un arreglo dinámico que duplica su capacidad es $O(1)$ amortizado aunque a veces cueste $\Theta(n)$.
Respuesta modelo: un `push_back` normal escribe una celda: costo 1. Solo cuando el tamaño es igual a la capacidad hay que reservar el doble y copiar los $k$ elementos: costo $k$. Pero eso ocurre cuando el tamaño es 1, 2, 4, 8, ..., así que las copias de $n$ inserciones suman $1+2+4+\dots<2n$ (suma geométrica). El total es menos de $n$ escrituras más $2n$ copias, es decir menos de $3n$, y repartido entre $n$ operaciones da menos de 3 por operación: $O(1)$ amortizado. La garantía es sobre **toda** la secuencia, no sobre cada llamada: una llamada suelta puede costar $\Theta(n)$. Funciona porque la capacidad crece por un factor; con un incremento fijo (+10), el total sería $\Theta(n^2)$. Y si se mezcla con `shrink_to_fit` después de cada inserción, también se pierde: cada una realoja y el total es $\Theta(n^2)$.
