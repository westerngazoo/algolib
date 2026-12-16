# L04 — Entrevista: Colas circulares y tablas hash

## Resumen

**Definiciones**
- **Buffer circular:** arreglo de capacidad $m$ con un índice `head` (el frente) y un `size`. El elemento $i$ vive en la celda $(\texttt{head}+i)\bmod m$. Al sacar, no se corre nada: solo avanza `head`.
- **Deque (cola doble):** `push` y `pop` por los dos extremos. Sobre un buffer circular es $O(1)$ amortizado en ambos. `VecDeque` (Rust) es exactamente eso.
- **Diccionario:** `insert(k,v)`, `find(k)`, `erase(k)`. Una tabla hash usa solo **igualdad** de claves; un árbol usa **orden**.
- **Función hash** $h:U\to\{0,\dots,m-1\}$. Hay colisiones por el palomar. **Factor de carga:** $\alpha=n/m$.
- **Encadenamiento:** cada cubo guarda una lista. $\alpha>1$ es válido. **Direccionamiento abierto:** todo vive en el arreglo, así que $\alpha<1$; con sondeo lineal se prueba $h(k),h(k)+1,\dots$
- **Familia universal:** $\Pr_h[h(k)=h(\ell)]\le 1/m$ para todo par $k\ne\ell$. El azar está en elegir $h$, no en las claves.

**Complejidades para saber de memoria**

```
Cola en buffer circular     push O(1) amort.   pop O(1)   get(i) O(1)
Vector con erase(0)         pop_front Θ(n)
Tabla hash, esperado        insert/find/erase  O(1 + α)  con α ≤ constante
Tabla hash, peor caso       Θ(n)  (todas las claves en un cubo)
Encadenamiento              fallida α          exitosa 1 + α/2
Sondeo lineal               fallida ½(1+1/(1-α)²)   exitosa ½(1+1/(1-α))
  con α = 1/2               2.5 sondeos        1.5 sondeos
  con α = 0.9               50.5 sondeos       5.5 sondeos
Redimensionar (duplicar)    Θ(n) una vez; O(1) amortizado por inserción
```

**Problemas clásicos**
- **Two-sum:** recorre el arreglo; para cada $x$ busca $t-x$ en un mapa y luego guarda $x$. $O(n)$ esperado, $O(n)$ de memoria.
- **Agrupar anagramas:** la clave es la palabra ordenada ($O(k\lg k)$) o el conteo de letras ($O(k)$). Total $O(N\cdot k)$ con conteo.
- **Primer carácter que no se repite:** dos pasadas. Cuenta todo y después recorre en orden original. $O(n)$.
- **Caché LRU:** mapa de clave a nodo, más lista doble ordenada por uso. `get` y `put` en $O(1)$.

**Las 5 trampas clásicas**
1. «Hash es $O(1)$» es **esperado** con $\alpha$ acotado. El peor caso es $\Theta(n)$.
2. Crecer un buffer circular copiando el bloque tal cual, sin desenrollar, rompe el orden si `head` $\ne0$.
3. Cola circular sin campo `size`: `head == tail` significa lleno **y** vacío. Hay que sacrificar una celda o contar.
4. Borrar en sondeo lineal vaciando la celda deja claves inalcanzables. Se usa corrimiento hacia atrás o lápidas.
5. Si $a=b$ entonces $h(a)=h(b)$. Si defines tu igualdad, tu hash debe respetarla. Y con la identidad como hash y $m$ potencia de 2, solo cuentan los bits bajos.

**Cómo lo dices en la entrevista**
«Una tabla hash comprime las claves a $m$ cubos con una función hash; las colisiones se resuelven con listas o con sondeo. Si mantengo el factor de carga $\alpha$ acotado duplicando el tamaño, cada operación es $O(1)$ esperado y $O(1)$ amortizado, aunque el peor caso es $\Theta(n)$. Para que un adversario no fabrique colisiones, elijo la función al azar de una familia universal, como hace SipHash con su semilla. Y una cola con buffer circular da $O(1)$ en ambos extremos moviendo índices módulo $m$, sin correr elementos.»

## Preguntas

### En un buffer circular con $m=8$ celdas, `head` $=6$ y `size` $=5$. ¿En qué celda se escribe el siguiente `push_back`?
Número: 3
Tolerancia: 0
Por qué: el elemento $i$ vive en $(\texttt{head}+i)\bmod m$. Los cinco que hay ocupan las celdas 6, 7, 0, 1 y 2. El siguiente es el elemento número 5, así que va a $(6+5)\bmod 8=11\bmod 8=3$. Error típico: escribir en la celda 11, que no existe, o en la 0 porque «ya dio la vuelta».

### Sondeo lineal con factor de carga $\alpha=0.9$ y una función hash totalmente aleatoria. ¿Cuántos sondeos hace en esperanza una búsqueda fallida?
Número: 50.5
Tolerancia: 0.1
Por qué: la fórmula de Knuth para la búsqueda fallida con sondeo lineal es $\tfrac12\big(1+\tfrac{1}{(1-\alpha)^2}\big)$. Con $\alpha=0.9$: $1-\alpha=0.1$, su cuadrado es $0.01$, el inverso es 100, y $\tfrac12(1+100)=50.5$. Con encadenamiento y el mismo $\alpha=0.9$ serían solo 0.9 elementos. Por eso el sondeo lineal no se deja pasar de $\alpha\approx 1/2$ en la práctica: a 0.9 una búsqueda fallida recorre más de 50 celdas.

### Una tabla con encadenamiento empieza con $m=4$ cubos y duplica su tamaño justo antes de insertar el elemento que haría $n>m$. Insertas 100 claves. ¿Cuántas reinserciones se hacen en total por los redimensionamientos?
Número: 124
Tolerancia: 0
Por qué: hay redimensionamientos al insertar la clave 5 (se reinsertan 4), la 9 (8), la 17 (16), la 33 (32) y la 65 (64). Suma: $4+8+16+32+64=124$, y la tabla queda con $m=128$. Es una suma geométrica: menos que $2\cdot 100$. Por eso 100 inserciones cuestan $O(n)$ en total, y cada una $O(1)$ amortizado.

### Sondeo lineal con $m=7$ y $h(k)=k\bmod 7$. Insertas, en este orden, 10, 17, 3, 24 y 5. ¿En qué celda (0 a 6) queda el 5?
Número: 0
Tolerancia: 0
Por qué: el 10 cae en la celda 3. El 17 también tiene hogar 3 (porque $17\bmod 7=3$): ocupada, pasa a la 4. El 3 tiene hogar 3: pasa a la 5. El 24 tiene hogar 3: pasa a la 6. El 5 tiene hogar 5: ocupada, la 6 ocupada, y como se prueba en círculo, la siguiente es la 0, que está libre. Queda en la celda 0, tras 3 sondeos. Es el agrupamiento primario: un solo cúmulo de cinco claves.

### Cola circular de $m$ celdas con solo `head` y `tail` (sin campo `size`), donde `tail` es la celda libre donde va el siguiente `push`. ¿Cuántos elementos caben como máximo sin ambigüedad?
- [ ] $m$
- [x] $m-1$
- [ ] $m/2$
- [ ] $m+1$
Por qué: si se llenaran las $m$ celdas, `tail` daría la vuelta y quedaría igual a `head`, que es justo la condición de cola vacía: no se distinguen. Por eso se deja siempre una celda libre: vacía es `head == tail`, y llena es `(tail+1) mod m == head`. La alternativa es guardar `size`, como hace el curso, y entonces sí caben $m$.

### Un buffer circular lleno ($m=4$, `head` $=2$) debe crecer a 8 celdas. ¿Qué hay que hacer?
- [ ] Copiar el bloque a 8 celdas tal cual y dejar `head` $=2$.
- [ ] Solo cambiar $m$ de 4 a 8; los índices siguen valiendo.
- [x] Copiar el elemento $i$ a la celda $i$ del bloque nuevo y poner `head` $=0$.
- [ ] Copiar solo las celdas de `head` hasta el final del bloque viejo.
Por qué: con `head` $=2$ los elementos están partidos: las celdas 2 y 3, y después las 0 y 1. En un bloque de 8, la fórmula $(\texttt{head}+i)\bmod 8$ deja de encontrarlos en el orden correcto: el elemento 2 iría a la celda 4, y ahí no hay nada. Desenrollar los pone en orden desde la celda 0. El costo es $\Theta(n)$, pero ocurre pocas veces y el `push` queda $O(1)$ amortizado.

### ¿Qué es lo aleatorio en la garantía de una familia hash universal?
- [ ] Las claves: se supone que llegan uniformes.
- [x] La elección de $h$, hecha al crear la tabla; las claves pueden ser las peores.
- [ ] El orden de inserción.
- [ ] Nada: es una garantía del peor caso.
Por qué: el hashing uniforme simple sí supone algo sobre las claves, y un adversario que conoce $h$ lo rompe. La universalidad cambia el supuesto: el adversario elige las claves **sin saber** qué $h$ tocó, y para todo par de claves distintas $\Pr[h(k)=h(\ell)]\le 1/m$. La cota $O(1+\alpha)$ es esperada, sobre el azar de $h$. No es de peor caso: con muy mala suerte de $h$ una tabla puede colisionar mucho.

### En sondeo lineal, ¿por qué no basta con vaciar la celda de una clave borrada?
- [ ] Porque la celda quedaría con basura y habría fuga de memoria.
- [x] Porque una clave más adelante en el cúmulo puede volverse inalcanzable: la búsqueda se detiene en el hueco.
- [ ] Porque el factor de carga bajaría de más.
- [ ] Porque el hash de las demás claves cambiaría.
Por qué: la búsqueda para en la primera celda vacía. Si 17 cayó en la celda 4 porque la 3 estaba ocupada por el 10, y se borra el 10 dejando la 3 vacía, una búsqueda del 17 empieza en la 3, ve un hueco y responde «no existe». Hay dos arreglos: las lápidas, que se acumulan y hay que contar y limpiar, y el corrimiento hacia atrás, que reacomoda el cúmulo y deja la tabla como si nunca hubieras insertado la clave.

### Una tabla duplica su tamaño cuando se llena. Otra, en cambio, crece **sumando 10** celdas cada vez. Para $n=1000$ inserciones desde $m=10$, ¿cuál es el costo total de reinserciones de la segunda?
- [ ] $O(n)$ en total, igual que duplicar.
- [ ] $O(n\lg n)$.
- [x] $\Theta(n^2)$: se reinserta $\approx n/10$ veces un montón de tamaño $\Theta(n)$.
- [ ] $O(1)$ por inserción en el peor caso.
Por qué: crece cuando $n=10, 20, \dots, 990$, y cada vez reinserta $n$ elementos. La suma es $10+20+\dots+990=10\cdot(1+2+\dots+99)=10\cdot4950=49\,500$ reinserciones, que es del orden de $n^2/20$, y con la duplicación serían menos de $2n=2000$. El crecimiento tiene que ser **geométrico** (por un factor), no aditivo; es el mismo argumento del vector dinámico de L01.

### Claves enteras que son todas múltiplos de 1024 y una tabla de 1024 cubos con $h(k)=k$ (identidad) y cubo $=h(k)\bmod 1024$. ¿Qué pasa?
- [ ] Nada especial: la identidad reparte perfecto los enteros.
- [ ] Se reparten en la mitad de los cubos.
- [x] Todas caen en el cubo 0: la tabla degenera a una lista de $\Theta(n)$.
- [ ] La tabla falla con un error de desbordamiento.
Por qué: un múltiplo de $1024=2^{10}$ tiene sus 10 bits bajos en cero, y con $m=2^{10}$ solo esos bits deciden el cubo: $k\bmod1024=0$ para todas. Es común en la práctica (direcciones alineadas, identificadores con paso fijo). Se arregla **mezclando** los bits: multiplicar por la constante de Fibonacci y tomar los bits altos, o splitmix64. Pero una mezcla fija solo protege de patrones accidentales; contra un adversario hace falta una familia aleatoria.

### Defines `Usuario` con igualdad por `id`, pero tu `hash` usa `id` y `nombre`. ¿Qué falla en una tabla hash?
- [ ] Nada: el hash solo es una pista y la igualdad manda.
- [x] Dos usuarios «iguales» pueden caer en cubos distintos, y `find` no encuentra una clave que sí está.
- [ ] Solo baja el rendimiento, nunca el resultado.
- [ ] La tabla se niega a compilar siempre.
Por qué: el contrato es: si $a=b$, entonces $h(a)=h(b)$. Si se rompe, el mismo usuario con otro `nombre` se hashea a otro cubo; `insert` crea un duplicado y `find` responde «no existe». El revés sí se permite: hashes iguales con claves distintas son colisiones, y la igualdad las separa. Rust y C++ no siempre lo verifican por ti; en C nadie lo comprueba.

### Para «primer carácter que no se repite» en una cadena de $n$ letras, ¿cuál es la solución $O(n)$ correcta?
- [ ] Una pasada, con un conjunto: sacar el primer carácter que no está en el conjunto al insertarlo.
- [x] Dos pasadas: contar todas las apariciones en un mapa y luego recorrer la cadena original buscando la primera con conteo 1.
- [ ] Ordenar la cadena y buscar el primero con vecinos distintos.
- [ ] Para cada letra, recorrer el resto de la cadena.
Por qué: la primera idea falla: en `"aab"`, al ver la segunda `a`, ya la tenías, pero la primera `a` ya había pasado y tú no sabes aún que se repetiría. Hay que contar todo antes de decidir. La segunda recorre dos veces: $O(n)$ en tiempo y $O(\sigma)$ de memoria ($\sigma$ es el tamaño del alfabeto). Ordenar destruye el orden original y cuesta $O(n\lg n)$. La cuarta es $O(n^2)$.

### Explica con tus palabras cómo se diseña una caché LRU con $O(1)$ por operación, y por qué hacen falta **dos** estructuras.
Respuesta modelo: se usa un mapa hash de clave a nodo, más una lista doblemente ligada de los nodos, ordenada del más reciente al menos reciente. `get(k)`: busca el nodo en el mapa en $O(1)$, lo saca de la lista y lo pone al frente (con lista doble, quitar un nodo del que ya tienes el puntero es $O(1)$) y devuelve su valor. `put(k,v)`: si existe, actualiza y lo pone al frente; si no, lo inserta al frente, y si se pasa de la capacidad $k$, quita el nodo del final de la lista y su entrada del mapa. Hacen falta las dos porque el mapa solo no sabe quién fue el menos reciente, y la lista sola no encuentra una clave sin recorrerla en $\Theta(n)$.

### Explica por qué «una tabla hash es $O(1)$» es una media verdad: ¿qué se supone, de qué es esperanza, y cuál es el peor caso?
Respuesta modelo: es $O(1)$ **esperado** si el factor de carga $\alpha=n/m$ se mantiene acotado (redimensionando por un factor) y si la función hash reparte bien: o las claves se supone uniformes, o la función se elige al azar de una familia universal; entonces el costo esperado es $\Theta(1+\alpha)$. La inserción es además $O(1)$ **amortizado**, porque el redimensionamiento cuesta $\Theta(n)$ pero ocurre pocas veces. El peor caso es $\Theta(n)$ por operación, cuando todas las claves colisionan en un cubo, y un adversario que conoce la función lo puede provocar (HashDoS). Por eso las tablas serias aleatorizan la función, como SipHash con semilla por tabla.

### Two-sum con un mapa: dado un arreglo y un objetivo $t$, encuentra dos posiciones distintas con suma $t$. Explica el algoritmo, su costo y qué pasa con `[3, 3]` y $t=6$.
Respuesta modelo: recorre el arreglo; para cada posición $i$ con valor $x$, busca $t-x$ en el mapa de valores ya vistos (valor a posición). Si está, responde esa posición y $i$. Si no, guarda $x$ en el mapa. Costo $O(n)$ esperado y $O(n)$ de memoria, contra $O(n^2)$ de probar todos los pares, o $O(n\lg n)$ ordenando con dos punteros. Con `[3, 3]` y $t=6$: en $i=0$ el mapa está vacío, se guarda el 3; en $i=1$, $t-3=3$ sí está, en la posición 0, y responde $(0,1)$. Correcto, porque **busca antes de insertar**: si insertara primero, el mismo elemento se emparejaría consigo mismo.
