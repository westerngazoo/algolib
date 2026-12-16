# L12 — Entrevista: Programación dinámica

## Resumen

**La receta SRTBOT** (la PD es un método de diseño: lo difícil es elegir los subproblemas)
- **S**ubproblemas: ¿qué familia de problemas más chicos resuelvo? Prefijos, sufijos o subcadenas, a veces con un parámetro extra.
- **R**elación: el valor de un subproblema en función de otros **más chicos**. Casi siempre: «pruebo todas las opciones para la primera decisión y me quedo con la mejor».
- **T**opológico: un orden en que lo que necesito ya está calculado. Los subproblemas forman un **DAG**.
- **B**ase: los que se resuelven sin recursión. **O**riginal: el que da la respuesta.
- **T**iempo: (número de subproblemas) × (trabajo por subproblema).
- La PD sirve si hay **subestructura óptima** y **subproblemas que se repiten**. Si no se repiten (mergesort), es divide y vencerás.
- Corrección: basta probar que la **relación** es correcta (Teorema 2: inducción sobre el orden topológico).

**Los problemas clásicos**

```
Problema        Subproblema                    Relación                                    Tiempo
Fibonacci       F(n)                           F(n-1) + F(n-2)                             O(n)
LCS             L(i,j): sufijos a[i..], b[j..] a[i]=b[j]: 1+L(i+1,j+1); si no, max(L(i+1,j), L(i,j+1))   O(nm)
Edición         E(i,j): sufijos                igual: E(i+1,j+1); si no, 1+min(borrar, insertar, sustituir)  O(nm)
Mochila 0/1     K(i,c): objetos i.., capacidad c   max(K(i+1,c), v_i + K(i+1,c-w_i))        O(nW)
Monedas (mín.)  M(v): monto v                  1 + min M(v - c_i)                          O(kA)
LIS             l(i): termina en a_i           1 + max{ l(j) : j<i, a_j<a_i }              O(n²), O(n lg n)
```

- Memoria: LCS y edición solo miran la fila siguiente: dos filas, $O(\min(|a|,|b|))$. Para **reconstruir** la solución hace falta la tabla completa (o Hirschberg).
- **Memoización** (arriba-abajo): recursión + diccionario; calcula solo lo alcanzable; la pila puede desbordar. **Tabla** (abajo-arriba): ciclos en orden topológico; sin pila; memoria fácil de reducir.
- Recursión ingenua de Fibonacci: $2F(n+1)-1$ llamadas, $\Theta(\varphi^n)$. Solo hay $n+1$ subproblemas distintos.

**Las 5 trampas clásicas**
1. Mochila con **una fila**: recorre $c$ de **mayor a menor**. De menor a mayor usas el mismo objeto varias veces (mochila no acotada).
2. $O(nW)$ y $O(kA)$ son **pseudo-polinomiales**: polinomiales en el **valor** $W$, exponenciales en sus $\lg W$ bits. La mochila 0/1 es NP-difícil.
3. **Voraz ≠ PD.** Monedas $\{1,5,6,9\}$, $A=11$: el voraz da $9+1+1$ (3), lo óptimo es $5+6$ (2). El voraz solo sirve en sistemas *canónicos*.
4. LIS: «la LIS de $a[0..i]$» no da relación; «la que **termina en** $a_i$» sí. Estricta: `lower_bound`; no decreciente: `upper_bound`.
5. Infinito mal puesto (`SIZE_MAX + 1` da 0) y caso base olvidado ($E(|a|,j)=|b|-j$, no 0).

**Cómo lo dices en la entrevista**
«Primero escribo la recursión y veo qué subproblemas se repiten. Defino el estado (por ejemplo, prefijos de las dos cadenas), la relación (pruebo la primera decisión), el orden en que se calcula y los casos base. Con memoización o con tabla, el costo es número de estados por trabajo por estado. Si la relación solo mira la fila anterior, reduzco la memoria a dos filas. Y aviso que $O(nW)$ es pseudo-polinomial.»

## Preguntas

### La recursión ingenua `fib(n) = fib(n-1) + fib(n-2)` (con `fib(0)` y `fib(1)` devolviendo directo) cuenta como llamada cada invocación, también las base. ¿Cuántas llamadas hace `fib(5)`?
Número: 15
Tolerancia: 0
Por qué: sea $L(n)$ el número de llamadas: $L(0)=L(1)=1$ y $L(n)=1+L(n-1)+L(n-2)$. Entonces $L(2)=3$, $L(3)=5$, $L(4)=9$, $L(5)=15$. Coincide con la Proposición 1: $2F(6)-1 = 2\cdot 8-1 = 15$. Con memoización serían solo 9 llamadas útiles, porque hay 6 subproblemas distintos ($F(0),\dots,F(5)$). Crece como $\varphi^n$: para $n=30$ son 2 692 537 llamadas.

### ¿Cuál es la longitud de la LCS (subsecuencia común más larga) de `AGGTAB` y `GXTXAYB`?
Número: 4
Tolerancia: 0
Por qué: una LCS es `GTAB`: la G, la T, la A y la B aparecen en ese orden en las dos cadenas (`AGGTAB` y `GXTXAYB`). No hay una de largo 5: `GXTXAYB` solo comparte con `AGGTAB` las letras G, T, A y B (la X y la Y no están en `AGGTAB`), y en `GXTXAYB` la G va antes de la A, mientras que en `AGGTAB` la primera A va antes de las G; solo se puede conservar una de las dos órdenes. Así que el máximo es 4. Se obtiene llenando la tabla $L(i,j)$ con $L(i,j)=1+L(i+1,j+1)$ si $a[i]=b[j]$, y $\max(L(i+1,j),L(i,j+1))$ si no. Aquí $L(0,0)=4$.

### ¿Cuál es la distancia de edición (insertar, borrar o sustituir, costo 1 cada una) entre `flaw` y `lawn`?
Número: 2
Tolerancia: 0
Por qué: borra la `f` de `flaw` y queda `law`; inserta `n` al final y queda `lawn`. Son 2 operaciones. No puede ser 1: las cadenas tienen el mismo largo (4), pero difieren en más de una posición, y con una sola operación solo se arregla una posición (sustituir) o se cambia el largo (insertar o borrar). En la tabla, $E(0,0)=1+\min(E(1,0),E(0,1),E(1,1))$ porque `f`≠`l`, y gana la opción de borrar: $1+E(1,0)=1+1$.

### Mochila 0/1 con pesos $\langle 1,3,4,5\rangle$, valores $\langle 1,4,5,7\rangle$ y capacidad $W=7$. ¿Cuál es el valor máximo?
Número: 9
Tolerancia: 0
Por qué: el mejor es tomar los objetos de peso 3 y 4: pesan 7 y valen $4+5=9$. Otras opciones: pesos 1 y 5 (peso 6, valor 8); peso 5 solo (valor 7); pesos 1, 3 (peso 4, valor 5). Con la relación $K(i,c)=\max(K(i+1,c),\ v_i+K(i+1,c-w_i))$, $K(0,7)=9$. Ojo: el objeto de mayor valor por kilo (el de peso 5, razón $7/5=1.4$) no está en el óptimo; un voraz por razón habría tomado los pesos 5 y 1 (valor 8, peso 6).

### Monedas $\{1,5,6,9\}$ y monto $A=13$. ¿Cuál es el **mínimo** número de monedas?
Número: 3
Tolerancia: 0
Por qué: $M(13)=3$ con $6+6+1$. La relación es $M(v)=1+\min_{c_i\le v}M(v-c_i)$. Con $M(0)=0$, $M(1)=1$, $M(2)=2$, $M(3)=3$, $M(4)=4$, $M(5)=1$, $M(6)=1$, $M(7)=2$, $M(8)=3$, $M(9)=1$, $M(10)=2$, $M(11)=2$, $M(12)=2$, $M(13)=1+\min(M(12),M(8),M(7),M(4))=1+2=3$. El voraz tomaría $9+1+1+1+1$ (5 monedas): muy lejos del óptimo.

### La subsecuencia **estrictamente** creciente más larga de $\langle 5,2,8,6,3,6,9,7\rangle$ tiene longitud…
Número: 4
Tolerancia: 0
Por qué: con $\ell(i)$ = largo de la LIS que termina en $a_i$: $\ell=\langle 1,1,2,2,2,3,4,4\rangle$ (por ejemplo, $\ell(5)=3$ para el segundo 6: $2,3,6$; $\ell(6)=4$ para el 9: $2,3,6,9$). La respuesta es $\max_i\ell(i)=4$. No es 5: la tabla da $\max_i\ell(i)=4$, y a mano se ve que el 7 final solo extiende hasta $2,3,6,7$ (también 4) y que el 9 y el 7 no pueden ir juntos.

### Este código resuelve la mochila 0/1 con **una** fila. ¿Qué devuelve con un único objeto de peso 2 y valor 3, y $W=5$?

```python
def mochila(w, v, W):
    k = [0] * (W + 1)
    for wi, vi in zip(w, v):
        for c in range(wi, W + 1):      # de menor a mayor
            k[c] = max(k[c], vi + k[c - wi])
    return k[W]

mochila([2], [3], 5)
```
- [ ] 3, que es lo correcto: un objeto de peso 2 vale 3.
- [x] 6: usa el mismo objeto dos veces.
- [ ] 9: usa el objeto tres veces (6 > 5 de capacidad).
- [ ] Falla con un error de índice.
Por qué: al recorrer $c$ de menor a mayor, $k[c-w_i]$ ya incluye el objeto $i$, así que se puede volver a usar. Con $W=5$: $k[2]=3$, $k[3]=3$, $k[4]=3+k[2]=6$, $k[5]=\max(k[5], 3+k[3])=6$. Resuelve la mochila **no acotada**, no la 0/1. Con `range(W, wi-1, -1)` (de mayor a menor) devuelve 3, lo correcto. El 9 es imposible: tres veces el objeto pesa 6 y excede $W=5$.

### Con la LCS de $a$ (largo 5) y $b$ (largo 7), ¿cuántos subproblemas distintos $L(i,j)$ hay, contando los casos base?
- [ ] $5\cdot 7 = 35$
- [x] $6\cdot 8 = 48$
- [ ] $5+7 = 12$
- [ ] $2^5\cdot 2^7$
Por qué: los índices cumplen $0\le i\le |a|$ y $0\le j\le |b|$, es decir, $|a|+1=6$ valores de $i$ y $|b|+1=8$ de $j$. Los casos base ($i=|a|$ o $j=|b|$) también son subproblemas: valen 0. Con trabajo $O(1)$ por subproblema, el tiempo es $O(|a|\cdot|b|)$. Una recursión sin memoria exploraría un número **exponencial** de caminos; la PD recuerda cada uno de los 48 estados.

### Para la LIS, ¿por qué el subproblema es «la LIS que **termina en** $a_i$» y no «la LIS de $a[0..i]$»?
- [ ] Porque es más rápido de calcular, aunque la relación con el otro también funcionaría.
- [x] Porque saber la longitud de la mejor LIS de $a[0..i]$ no basta para extenderla: hay que saber con qué elemento termina.
- [ ] Porque la LIS de un prefijo siempre termina en $a_i$.
- [ ] Porque así no hace falta calcular el máximo al final.
Por qué: para decidir si $a_i$ extiende una subsecuencia hace falta comparar $a_i$ con su **último** elemento. La longitud sola no lo dice. Al fijar que termina en $a_i$, la relación es limpia: $\ell(i)=1+\max\{\ell(j):j<i,\ a_j<a_i\}$. Falsas: la segunda no es verdad (la LIS de un prefijo puede terminar en un elemento anterior), y al final sí hace falta el máximo: $\max_i\ell(i)$. Es la técnica de «agregar una restricción al subproblema».

### Monedas $\{1,5,6,9\}$, $A=11$. ¿Cuál afirmación es **correcta**?
- [ ] La estrategia voraz (tomar siempre la moneda más grande) da el óptimo, porque la PD es solo una forma lenta de hacer lo mismo.
- [x] La PD da 2 monedas ($5+6$), y el voraz da 3 ($9+1+1$).
- [ ] Voraz y PD dan 2 monedas, pero la PD es más lenta.
- [ ] No existe forma de formar 11 con estas monedas.
Por qué: el voraz mira solo el primer paso («la mayor que quepa») y no lo que deja. La PD prueba **todas** las primeras monedas y mira la suma «1 moneda + el resto óptimo». Para el peso mexicano o el dólar el voraz sí funciona (sistemas *canónicos*), pero no en general. Por eso, en entrevista, antes de proponer el voraz hay que dar un argumento de por qué es correcto o buscar un contraejemplo pequeño como este.

### ¿Cuál de estos órdenes de ciclos es **inválido** para la tabla de LCS $L(i,j)$ con la relación de la lección (que depende de $L(i+1,j)$, $L(i,j+1)$ y $L(i+1,j+1)$)?
- [ ] $i$ de $|a|$ a 0 y, dentro, $j$ de $|b|$ a 0.
- [ ] $j$ de $|b|$ a 0 y, dentro, $i$ de $|a|$ a 0.
- [x] $i$ de 0 a $|a|$ y, dentro, $j$ de 0 a $|b|$.
- [ ] Por diagonales anti-paralelas, de $i+j=|a|+|b|$ hacia abajo hasta $0$.
Por qué: el orden debe ser **topológico** en el DAG de dependencias: antes de calcular $L(i,j)$ hay que tener $L(i+1,\cdot)$ y $L(i,j+1)$. Con $i$ y $j$ crecientes, cuando se calcula $L(0,0)$ todavía no existe nada de lo que necesita: lee ceros o basura. Los otros tres sí respetan las dependencias (filas o columnas decrecientes, o diagonales decrecientes). Con la memoización el orden sale solo de la recursión, pero con una tabla hay que elegirlo tú.

### ¿Cuál es la **trampa** de decir «mergesort es programación dinámica porque divide el problema en subproblemas»?
- [ ] Ninguna: toda recursión con subproblemas es PD.
- [ ] Mergesort es $O(n\lg n)$ y la PD siempre es $O(n^2)$ o peor.
- [x] Los subproblemas de mergesort (las dos mitades) no se repiten: cada subarreglo se ordena una sola vez. No hay nada que reutilizar.
- [ ] Mergesort usa memoria auxiliar y la PD no.
Por qué: la PD exige **subproblemas superpuestos**: el mismo subproblema aparece muchas veces y se guarda. En mergesort, las mitades de dos llamadas distintas son subarreglos disjuntos, así que memoizar no ahorraría nada. Eso es divide y vencerás (L05). La PD no tiene un costo fijo: Fibonacci es $O(n)$, LCS es $O(nm)$. La memoria no es el criterio.

### ¿Es polinomial la PD de la mochila, que cuesta $O(nW)$?
- [ ] Sí: es un producto de dos variables de la entrada.
- [x] No: es pseudo-polinomial. $W$ se escribe con $\lg W$ bits, y $O(nW)$ es exponencial en ese tamaño.
- [ ] Sí, y por eso se demostró que P = NP.
- [ ] No: la mochila 0/1 solo se resuelve en tiempo exponencial en $n$.
Por qué: el tamaño de la entrada es el número de **bits**. Con $W=2^{60}$, $W$ se escribe con 60 bits, pero el algoritmo hace unos $2^{60}$ pasos por objeto. Es polinomial en el **valor** de $W$, no en su longitud. La mochila 0/1 es NP-difícil, y no se conoce un algoritmo polinomial en $n$ y $\lg W$: la PD no prueba P = NP. La última opción es falsa: si $W$ es pequeño (por ejemplo, $W\le 10^6$), la PD es perfectamente práctica.

### ¿En qué difieren memoización y tabla, y cuándo prefieres cada una?
Respuesta modelo: la memoización (arriba-abajo) es la recursión con un diccionario: solo calcula los subproblemas que se necesitan, es fácil de escribir porque el orden sale de la recursión, pero usa pila (puede desbordar con $n$ grande) y su memoria es difícil de reducir. La tabla (abajo-arriba) usa ciclos en orden topológico: calcula todos los subproblemas, no usa pila, y si la relación solo mira la fila anterior se reduce a dos filas. Prefiero memoización cuando solo se alcanza una parte de los estados o cuando quiero prototipar rápido; tabla cuando todos los estados se necesitan, el orden es claro y la profundidad o la memoria importan. El costo asintótico es el mismo: número de estados por trabajo por estado.

### Plantea el SRTBOT del cambio de monedas (mínimo de monedas para el monto $A$ con denominaciones $c_1,\dots,c_k$).
Respuesta modelo: **S:** $M(v)$ = mínimo de monedas para formar $v$, con $0\le v\le A$. **R:** $M(v)=1+\min_{c_i\le v}M(v-c_i)$ (la primera moneda es alguna $c_i$ y el resto es un subproblema óptimo); $\infty$ si no hay opciones. **T:** $v$ creciente, porque $M(v)$ usa montos menores. **B:** $M(0)=0$. **O:** $M(A)$. **T:** $A+1$ subproblemas por $k$ opciones cada uno: $O(kA)$, pseudo-polinomial. Además aclaro que el voraz no sirve en general (con $\{1,5,6,9\}$ y $A=11$ da 3 monedas y lo óptimo es 2), y cuido que «infinito» no se desborde al sumar 1.
