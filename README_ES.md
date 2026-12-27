# 囲碁 (Igo)

🌐 [zymbol-lang.org](https://zymbol-lang.org) · ▶ [playground](https://zymbol-lang.org/playground.html)

> **Dirigido a Zymbol v0.0.8**

El juego del go para terminal, escrito íntegramente en Zymbol, con oponente de
IA, validación completa de reglas y puntuación automática.

囲碁 es el tercer juego TUI real escrito en Zymbol, después de
[Serpiente](https://github.com/zymbol-lang/zySerpiente) y
[Hov veS](https://github.com/zymbol-lang/zyKlingonGalaxy). Se construyó para
validar otra clase de capacidad del lenguaje: una estructura de datos grande y
persistente (hasta 361 puntos) atravesando módulos que cooperan, recorrido
recursivo de grafos (detección de cadenas y libertades por flood fill), un motor
de decisión heurístico, y una rejilla de glifos de doble ancho donde cada celda
ocupa exactamente dos columnas de terminal.

> **Proyecto de validación para Zymbol v0.0.8** — pone a prueba el flood fill
> recursivo en profundidad, el hilado de estado entre módulos con ámbitos de
> función aislados, la maquetación de glifos de doble ancho bajo `>>~`, el
> control de tamaño de terminal con `>>?`, y dos niveles de internacionalización
> en cinco idiomas (textos de interfaz en tiempo de ejecución y traducción de la
> API a nivel de identificadores).

> **日本語:** [README_JA.md](README_JA.md) · **English:** [README.md](README.md)
> · **Auditoría de i18n:** [AUDITORIA_I18N_ES.md](AUDITORIA_I18N_ES.md)
> · **Especificación técnica:** [DESIGN.md](DESIGN.md) · **Prueba de complejidad:** [BENCHMARK.md](BENCHMARK.md)

---

## ¿Por qué en japonés?

El juego se inventó en China (围棋, *wéiqí*) y se juega en Corea (바둑, *baduk*)
y Vietnam (cờ vây). Llegó a Occidente a través de Japón, y por eso el nombre
internacional es *go* y por eso el vocabulario que se usa en todo el mundo —
*komi*, *atari*, *ko*, *hoshi*, *dame*, *jigo* — es japonés.

Así que el código está escrito en japonés. Cada identificador, nombre de módulo
y nombre de archivo usa kanji y kana; el vocabulario de las reglas en el código
fuente es el mismo que un jugador ya conoce. Además cubre un hueco del proyecto
Zymbol: coreano (Z-Tic-Tac-Toe), klingon (Hov veS), español y griego (suite de
i18n) ya estaban cubiertos — el japonés no.

La interfaz, en cambio, está disponible en **cinco idiomas**: japonés (日本語),
coreano (한국어), mandarín (中文), inglés y español — los tres idiomas en los que
realmente se juega en Asia, más los dos en los que está documentado el proyecto.
Añadir un sexto (el vietnamita *cờ vây* es el hueco evidente) son tres ediciones:
un archivo de idioma, un import y un caso en cada despacho.

---

## Cómo jugar

Requiere el [intérprete de Zymbol](https://github.com/zymbol-lang/interpreter)
v0.0.8 o superior:

```bash
git clone https://github.com/zymbol-lang/zy-GO
cd zy-GO
zymbol run 囲碁.zy
```

> Corre en la VM de registros, el motor predeterminado de Zymbol desde v0.0.11.
> `zymbol run --tw 囲碁.zy` juega la misma partida en el tree-walker; ver
> [Limitaciones](#limitaciones).

### Tamaño de terminal

El juego lee el tamaño real de la terminal con `>>?` al arrancar y ofrece solo
los tableros que caben. Cada celda del tablero mide exactamente **dos columnas**,
así que el bloque del tablero ocupa `2N + 7` columnas por `N + 2` filas.

| Tablero | Japonés | Terminal mínima | Con panel lateral |
|---------|---------|-----------------|-------------------|
| 9 × 9 | 九路盤 | 27 × 15 | 51 × 13 |
| 13 × 13 | 十三路盤 | 35 × 19 | 59 × 17 |
| 19 × 19 | 十九路盤 | 47 × 25 | 71 × 23 |

La maquetación lateral necesita más columnas pero menos filas, así que un
tablero de 19 × 19 cabe en una terminal clásica de 80 × 24 con el panel al lado.

Por debajo del ancho con panel lateral, el panel de estado se dibuja debajo del
tablero en vez de al lado. Por debajo del mínimo, ese tamaño aparece atenuado en
la pantalla de configuración indicando las dimensiones exactas que necesita. Si
la terminal no da ni para 9 × 9, el juego sale con un mensaje en lugar de dibujar
un tablero roto.

---

## Controles

| Tecla | Acción | Japonés |
|-------|--------|---------|
| `↑` `↓` `←` `→` | Mover el cursor | カーソル移動 |
| `↵` | Colocar piedra en el cursor | 着手 |
| `p` | Pasar | パス |
| `u` | Deshacer el último intercambio (tu jugada + la respuesta de la IA) | 待った |
| `e` | Estimación de puntuación | 目算 |
| `t` | Cambiar el tema de fichas | 主題切替 |
| `?` | Ayuda | ヘルプ |
| `q` | Abandonar / salir | 投了 |

> **Sobre las flechas.** `<<|` devuelve los propios glifos de flecha — `'↑'`,
> `'↓'`, `'←'`, `'→'` — y no las letras `'U'`, `'D'`, `'L'`, `'R'` que documenta
> GUIDE.md §3b. La guía está equivocada; Serpiente compara contra los glifos
> desde la v0.0.5. Ver [HALLAZGOS_ES.md](HALLAZGOS_ES.md) HLZ-006.

---

## Pantallas

### Configuración — 対局設定

Una sola pantalla contiene todas las opciones. `↑` `↓` eligen la fila, `←` `→`
cambian el valor, `↵` empieza la partida.

```
     ╭──────────────────────────────────────╮
     │                 囲碁                 │
     │            Zymbol v0.0.9             │
     ├──────────────────────────────────────┤
     │ ► 路盤        ‹    九路盤    ›       │
     │   棋力        ‹     中級     ›       │
     │   手番        ‹      黒      ›       │
     │   黒          ‹    あなた    ›       │
     │   白          ‹      v2      ›       │
     │   コミ        ‹     6.5      ›       │
     │   主題        ‹      石      ›       │
     │   言語        ‹    日本語    ›       │
     ├──────────────────────────────────────┤
     │      ↑↓ 選択   ←→ 変更   ↵ 開始      │
     ╰──────────────────────────────────────╯
```

Los tamaños que no caben en la terminal actual se muestran atenuados con el
tamaño que requieren. Elegir un komi entero (6 o 7) hace posible el 持碁 — el
empate técnico —; el 6.5 por defecto lo hace imposible.

**手番 — con qué color juegas.** Abre 黒, así que elegir 白 significa que el
motor abre. El tercer valor, **観戦**, significa que no juegas ninguno de los
dos: el motor juega ambos y tú miras. Ver [Observar](#observar--観戦).

**黒 y 白 — qué motor juega cada color.** El asiento que ocupas pone `あなた`
(tú) y no gira; el otro elige entre las versiones del motor: `v2` es el de ahora
y `v1` el de v0.0.8, congelado bajo `版/`. Observando, las dos filas son tuyas,
así que v1 contra v2 es una partida que puedes ver jugarse en vez de una tabla
de números.

Son dos filas y no un solo «rival» porque una fila deja de bastar en cuanto hay
más de dos versiones: con un v3 también querrás ver v1 contra v3 y v2 contra v3.
Por color, todas las parejas están ya ahí.

### Tablero — 対局

```
      A B C D E F G H J     ╭──────────────────────╮
    9 ┌─┬─┬─┬─┬─┬─┬─┬─┐  9  │ 九路盤               │
    8 ├─┼─┼─┼─┼─┼─┼─┼─┤  8  ├──────────────────────┤
    7 ├─┼─╋─┼─┼─┼─╋─┼─┤  7  │ 手番      ⚫ 黒      │
    6 ├─┼─┼─⚫┼─⚪┼─┼─┤  6  │ 手数      6          │
    5 ├─┼─┼─┼─⚫⚫┼─┼─┤  5  │ アゲハマ  ⚫0  ⚪0   │
    4 ├─┼─┼─⚪┼─┼─┼─┼─┤  4  │ コミ      6.5        │
    3 ├─┼─╋─┼─⚪┼─╋─┼─┤  3  │ 最終手    E3         │
    2 ├─┼─┼─┼─┼─┼─┼─┼─┤  2  │ 目算      ⚪ +6.5    │
    1 └─┴─┴─┴─┴─┴─┴─┴─┘  1  ╰──────────────────────╯
      A B C D E F G H J

 1子を取った
```

Las columnas se etiquetan `A`–`T` saltando la `I`, la convención internacional;
las filas se cuentan desde abajo. `╋` marca los puntos 星 (hoshi). `＋` es el
cursor sobre una intersección vacía; sobre una ocupada, la piedra se dibuja con
el fondo invertido. La línea de estado bajo el tablero informa de jugadas
rechazadas, capturas y pases.

### Fin de partida — 終局

Dos pases consecutivos terminan la partida y el recuento se ejecuta solo:

```
     ╭──────────────────────╮
     │         終局         │
     ├──────────────────────┤
     │           ⚫    ⚪   │
     │ 石        2     0    │
     │ 地        79    0    │
     │ コミ      —     6.5  │
     ├──────────────────────┤
     │ 合計      81    6.5  │
     ├──────────────────────┤
     │    黒の74目半勝ち    │
     ╰──────────────────────╯
```

El abandono reporta 中押し勝ち (victoria por abandono, sin recuento de puntos).
Un empate exacto reporta 持碁 (jigo).

### Observar — 観戦

Pon 手番 en 観戦 y el motor juega los dos lados mientras tú miras. Es el mismo
tablero, el mismo panel y el mismo recuento final que una partida jugada; lo que
cambia es quién decide la jugada siguiente y, por tanto, para qué sirve una
tecla.

```
 espacio  pausa / seguir
 s        una jugada y pausa
 t        cambia el tema
 ?        las teclas, en un panel
 q        salir
```

La línea de estado bajo el tablero lleva el estado — `mirando` o `en pausa` — y
mide 25 columnas en un tablero de nueve, que es la razón de que la lista entera
viva detrás de `?` y no dentro de ella.

Mientras juega, la tecla se lee **sin bloquear**: la partida avanza sola y la
tecla solo cambia su ritmo; en pausa la lectura sí bloquea, que es lo que hace
que una pausa sea una pausa. La última jugada queda resaltada, porque aquí no
hay cursor que poner en ningún sitio.

El final llega en dos pasos. El tablero se queda tal cual y la línea de estado
ofrece el resultado; una tecla lo dibuja sobre el panel lateral, **al lado del
tablero y no en su lugar**. Un tablero terminado es la mitad del resultado, y
enseñar los números borrándolo tira esa mitad.
(En una terminal demasiado estrecha para el panel lateral no cabe una caja junto
al tablero, y termina como termina una partida jugada.)

No se escribe nada en disco ni hace falta intérprete de órdenes, así que este es
el modo que corre en el navegador — al contrario que `棋戦.zy`, que es un
instrumento: necesita un reloj de `BashExec` y escribe sus registros en `棋譜/`.

### Dos máquinas, una partida — 通信対局

Dos zy-GO juegan entre sí por la red. Uno espera y el otro se conecta, y en cada
asiento puede estar la IA o una persona:

```bash
zymbol run net.zy host --name MSI
zymbol run net.zy join 192.168.1.20 --name Raspberry
```

| Opción | Qué hace |
|--------|----------|
| `--seat ai\|human` | quién juega en este lado; la IA si no se dice |
| `--level 1\|2\|3` · `--engine 1\|2\|3` | nivel y versión del motor de este lado |
| `--board` · `--komi` · `--colour black\|white` · `--port` | sólo quien espera: la partida, el color propio y el puerto (8088) |
| `--pause MS` | espera antes de cada jugada de la IA: 500 en pantalla, 0 en texto |
| `--text` | una línea por jugada en vez de la pantalla |
| `--record ARCHIVO` | guarda el registro |
| `--lang ja\|ko\|zh\|en\|es` · `--theme` · `--name` | idioma, fichas y nombre |

Por la red no viajan piedras: viajan jugadas. Cada lado monta su tablero con sus
propias reglas, comprueba lo que le llega y al terminar los dos comparan el
resultado («los tableros coinciden»). Si se pierde una respuesta se vuelve a
preguntar; tras un minuto sin nadie al otro lado, se dice y se sale.

Requiere Zymbol v0.0.13 (`std/web`). No va cifrado: es para la red de casa. Entran
dos jugadores y sólo dos; el tercero recibe un «ya hay dos jugadores». El navegador
no puede escuchar, así que este modo no está en el playground. Quien espera tiene que
tener el puerto abierto; quien se conecta no tiene que abrir nada.

### El registro — 棋譜

Pulsa `k` en la pantalla final, después del resultado, y la partida se imprime
como registro al cerrarse la pantalla alterna: en el historial de la terminal, o
en el panel bajo el lienzo del playground, de donde se puede copiar.

```
# zy-GO kifu v1
board 9
komi 6.5
level 2
human B
---
1 B E5 caps=0
2 W G7 caps=0
3 B G5 caps=0
4 W C3 caps=0
undo 4
5 B pass caps=0
6 W G3 caps=0
---
result W+R
moves 6
score black=2 white=9.5
captures black=0 white=0
```

La misma forma que los registros que escribe `棋戦.zy`, y sin traducir sea cual
sea el idioma en pantalla, porque un conjunto de datos partido en dos idiomas
son dos conjuntos de datos. No se escribe nada en disco: el navegador no tiene
disco, y un registro que solo existe en una de las dos plataformas es un
registro que nadie recoge.

**Los deshacer están dentro.** `undo 4` dice que quien jugaba rebobinó a cuatro
jugadas. Habría sido fácil quitarlos —no son parte de la partida que se jugó— y
son las líneas más interesantes del fichero: lo que una persona *des*juega dice
tanto de cómo juega como lo que juega.

Se guarda porque el autojuego no lo puede producir. `対戦.zy` puede jugar diez
mil partidas de motor contra motor y no enseñar nunca lo único que importa aquí:
cómo le gana una persona a este motor. Eso es lo que guardan estos registros.

### La misma partida en otro idioma

`围棋.zy` en una terminal clásica de 80 × 24 — el 19 × 19 cabe con el panel al
lado, y todas las etiquetas salen del idioma mandarín:

```
      A B C D E F G H J K L M N O P Q R S T     ╭──────────────────────╮
   19 ┌─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┬─┐ 19  │ 十九路棋盘           │
   18 ├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤ 18  ├──────────────────────┤
   17 ├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤ 17  │ 轮到      ⚫ 黑      │
   16 ├─┼─┼─╋─┼─┼─┼─┼─┼─╋─┼─┼─┼─┼─┼─╋─┼─┼─┤ 16  │ 手数      2          │
   15 ├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤ 15  │ 提子      ⚫0  ⚪0   │
   14 ├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤ 14  │ 贴目      6.5        │
   13 ├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤ 13  │ 最后一手  L11        │
   12 ├─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┼─┤ 12  │ 形势判断  ⚪ +6.5    │
   11 ├─┼─┼─┼─┼─┼─┼─┼─┼─┼─⚪┼─┼─┼─┼─┼─┼─┼─┤ 11  ╰──────────────────────╯
   10 ├─┼─┼─╋─┼─┼─┼─┼─┼─⚫┼─┼─┼─┼─┼─╋─┼─┼─┤ 10
      ⋮                                    ⋮
    1 └─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┴─┘  1
      A B C D E F G H J K L M N O P Q R S T
```

`바둑.zy` en una terminal estrecha, con el tema 月. Por debajo del ancho con
panel lateral, el panel se reduce a una sola línea densa en vez de una caja: una
terminal alta y estrecha no puede permitirse diez filas de marco:

```
      A B C D E F G H J
    9 ┌─┬─┬─┬─┬─┬─┬─┬─┐  9
    8 ├─┼─┼─┼─┼─┼─┼─┼─┤  8
    7 ├─┼─╋─┼─┼─┼─╋─┼─┤  7
    6 ├─┼─┼─┼─┼─┼─┼─┼─┤  6
    5 ├─┼─┼─┼─🌑🌕┼─┼─┤  5
    4 ├─┼─┼─┼─┼─┼─┼─┼─┤  4
    3 ├─┼─╋─┼─┼─┼─╋─┼─┤  3
    2 ├─┼─┼─┼─┼─┼─┼─┼─┤  2
    1 └─┴─┴─┴─┴─┴─┴─┴─┘  1
      A B C D E F G H J
 🌑 흑   2   🌑0 🌕0   F5
```

---

## Temas — 主題

Tres juegos de fichas, conmutables en partida con `t`. Cada celda sigue midiendo
exactamente dos columnas en los tres, así que la maquetación nunca se desplaza:

| Tema | Negras | Blancas | Ancho | Notas |
|------|--------|---------|-------|-------|
| 石 (piedra) | ⚫ | ⚪ | 2 columnas | Por defecto. El mejor soporte de terminal entre los emojis. |
| 月 (luna) | 🌑 | 🌕 | 2 columnas | Misma geometría, otra atmósfera. |
| 字 (ASCII) | `X` | `O` | 1 columna + conector | Alternativa portable para terminales que miden mal los emojis. |

El tema ASCII evita deliberadamente `●` y `○`. Esos caracteres son de ancho
*East Asian Ambiguous*: una columna en una terminal occidental, dos en una
configurada para CJK — exactamente la clase de glifo que rompe la aritmética de
columnas.

---

## Reglas implementadas

| Regla | Japonés | Comportamiento |
|-------|---------|----------------|
| Piedras y cadenas | 石 · 連 | Piedras del mismo color ortogonalmente adyacentes forman una cadena |
| Libertades | ダメ | Puntos vacíos adyacentes a una cadena |
| Captura | 取り · アゲハマ | Una cadena sin libertades se retira y cuenta como prisioneros |
| Orden de captura | — | Las cadenas rivales se capturan antes de comprobar las libertades de la piedra jugada |
| Suicidio | 自殺手 | Ilegal, salvo que la jugada capture primero |
| Ko | コウ | Es ilegal recrear la posición inmediatamente anterior |
| Pase | パス | Siempre legal |
| Fin de partida | 終局 | Dos pases consecutivos — nunca lo decide el programa |
| Abandono | 投了 | `q` durante la partida |
| Komi | コミ | Configurable; compensación sumada a blancas |
| Empate | 持碁 | Solo posible con komi entero |
| Puntos estrella | 星 | Dibujados según el tamaño; los usa el libro de aperturas |

El superko posicional (prohibir *cualquier* posición repetida del tablero
completo, no solo la anterior) está disponible como opción — cuesta mantener un
historial de posiciones, así que viene desactivado.

### Saber cuándo parar

El go no tiene final automático. La partida termina cuando **ambos jugadores
pasan**, porque solo los jugadores pueden juzgar que no queda nada que valga la
pena jugar — y un principiante todavía no sabe hacer ese juicio. Así que el
programa no lo decide, pero sí avisa cuando quien tiene el turno no dispone de
ninguna jugada que no sea ilegal o rellenar un ojo propio:

```
 no queda nada útil — pulsa p para pasar
```

Eso es `核/思考.zy` leyendo la posición: `眼()` decide si un punto vacío es un
ojo de un color y `有用手()` lista las jugadas legales que no lo son. Esas dos
funciones son la base sobre la que se construirá la IA — un motor que rellena
sus propios ojos no es un rival, es una máquina de suicidarse.

---

## Puntuación — 計算

囲碁 puntúa por **área** (el método chino) y lo presenta con vocabulario
japonés. La puntuación de cada jugador son sus piedras en el tablero más los
puntos vacíos que sus piedras rodean por completo; blancas suman después el komi.

Se eligió la puntuación por área por una razón decisiva: es totalmente
computable por el programa. La puntuación japonesa por territorio exige que
ambos jugadores *acuerden* primero qué grupos están muertos — una fase de
negociación que una IA de nivel principiante no puede resolver con honestidad,
y equivocarse ahí significa anunciar al ganador equivocado. La puntuación por
área además resuelve el 「セキ」 (seki) correctamente sin ningún caso especial,
porque las libertades compartidas simplemente no cuentan para nadie.

Los dos métodos casi siempre coinciden dentro de un punto sobre la misma
posición final, así que el resultado que ves es el que daría un recuento con
reglas japonesas.

---

## La IA — 思考

El oponente es un generador de jugadas heurístico por capas, no un motor de
búsqueda. Para cada candidata legal acumula una puntuación a lo largo de las
capas siguientes y juega la mejor — con una cantidad de aleatoriedad que depende
del nivel:

| Capa | Japonés | Qué premia |
|------|---------|------------|
| 1 | 合法手 | Legalidad: sin suicidio, sin ko, nunca rellenar un ojo propio |
| 2 | 取り | Capturar — ponderado por cuántas piedras se llevan |
| 3 | アタリ逃げ · 守り | Escapar del atari cuando la fuga gana libertades de verdad, y dar una libertad más a la cadena que se ha quedado con dos — antes de que se cierre la red |
| 4 | アタリ · 追討 | Poner en atari una cadena rival, y apretar a una vecina — pesado por lo que vale y por las pocas libertades que le quedan |
| 5 | 形 | Patrones de forma 3 × 3 alrededor de la última jugada rival (hane, extensión, conexión, corte) |
| 6 | 勢力 | Un mapa de influencia, favoreciendo la frontera entre ambas esferas |
| 6b | 侵入 | El mismo mapa leído del otro lado: penaliza jugar en lo hondo de la esfera del rival sin razón táctica |
| 7 | 布石 | Libro de aperturas para las primeras jugadas: puntos estrella y 3-4, nunca primera ni segunda línea |

| Nivel | Japonés | Comportamiento |
|-------|---------|----------------|
| Principiante | 初級 | Solo capas 1–4, mucha aleatoriedad entre las mejores candidatas |
| Intermedio | 中級 | Todas las capas, aleatoriedad moderada |
| Avanzado | 上級 | Todas las capas, barrido de candidatas más amplio, casi determinista |

**Estimación honesta de fuerza:** un principiante flojo, en torno a 25 kyu.
Capturará lo que dejes colgando, salvará sus piedras del atari, se negará a
rellenar sus propios ojos, abrirá en una esquina y evitará las dos primeras
líneas mientras haya tablero abierto. No leerá una escalera hasta el final ni
resolverá un problema de vida y muerte. Y ese es el objetivo — la IA existe para
demostrar que el lenguaje puede expresar un motor de decisión no trivial, no
para ganarte.

Hay un término que no está en la tabla y se ganó su sitio: el **auto-atari**. Sin
penalizar dejar la cadena propia con una sola libertad sin capturar nada, el
motor se mete solo en la captura y todas las demás capas dan igual.

**Por qué existe la 6b.** La capa 3 solo mira las libertades que tiene la jugada
en el *instante* en que se pone, y una piedra en mitad del territorio del rival
tiene dos o tres justo entonces. Pasa todas las comprobaciones que el motor sabe
hacer y la capturan gratis unas jugadas después, cosa que solo se ve leyendo. La
capa 6b hace de sustituto de esa lectura. Una razón táctica concreta la cancela
— la jugada captura, conecta dos cadenas propias, pone de verdad en atari una
cadena rival, o rescata de verdad una propia — pero «toca dos o más piedras
enemigas» **no** es una de ellas, a propósito: una invasión profunda está por
definición rodeada de piedras enemigas, así que esa excusa apagaría la guarda
justo en las jugadas que existe para atrapar.

Sus pesos no se ajustaron por autojuego, y conviene decir por qué: el recuento
de este motor cuenta las piedras que hay en el tablero **sin retirar las
muertas**, así que una invasión que ninguno de los dos sabe matar vale un punto
para el invasor al final. Contra ese recuento, desalentar invasiones solo puede
parecer una pérdida — medido, y lo parece: en 200 partidas de 13 × 13 el lado
con guarda ganó 86 (el control sin guarda quedó 99–101). Contra una persona que
sí captura la invasión, es al revés. La guarda se valida con pruebas de posición
en `試験/思考試験.zy`, no con la escalera.

**¿Está mejorando?** `対戦.zy` responde a eso y a nada más: juega el motor de
ahora contra `版/思考v1.zy` —el motor de v0.0.8, congelado y nunca más
editado—, cambiando de color cada partida desde una semilla que se pasa como
argumento. El motor de hoy gana **263 de 400** en 9×9 y **122 de 200** en 13×13,
por unos once puntos y medio de media, y captura como un 50% más de piedras.
Añadir un v3 mañana es: congelar el fichero de hoy como 版/思考v3.zy, escribir el
nuevo, y añadir una línea a la tabla de 対戦.zy. Ver BENCHMARK.md — incluidas las
dos cosas que dijo la escalera y que no eran obvias, una de ellas que una idea de
la que estábamos seguros no valía absolutamente nada.

El nivel es un solo número — cuánto por debajo de la mejor puede puntuar una
jugada y aun así elegirse (60 / 25 / 5 puntos). Un principiante no es un programa
que juega mal a propósito: es uno que no distingue la mejor jugada de una casi
buena.

---

## Arquitectura

```
zy-GO/
├── 囲碁.zy              punto de entrada, japonés      ┐
├── 바둑.zy              punto de entrada, coreano      │ el mismo juego,
├── 围棋.zy              punto de entrada, mandarín     │ con el idioma
├── go.zy                punto de entrada, menú         ┘ preseleccionado
├── 観戦.zy              punto de entrada, observar — el motor juega los dos lados
├── net.zy · 通信.zy     punto de entrada, dos máquinas — net.zy en inglés, 通信.zy en japonés
├── 通信対局.zy          partida entre dos máquinas — argumentos, bucle, informe final
├── 通信/                約束 · 席主 · 客 — lo que viaja por la red, quien espera, quien se conecta
├── 対局.zy              controlador de partida — turnos, historial, deshacer
├── 棋戦.zy              IA contra IA, instrumentado — ver BENCHMARK.md
├── 対戦.zy              versión contra versión — la escalera, ver BENCHMARK.md
├── 版/思考v1.zy         el motor de v0.0.8, congelado — sin guarda ni caza
├── 版/思考v2.zy         el primer motor de v0.0.9, congelado — guarda y caza
├── 集計.zy              suma todas las tandas en un solo juego de matrices
│                       los registros van a zy-GO-kifu (ZYGO_KIFU para redirigir)
├── 核/                  motor
│   ├── 盤.zy            estado del tablero, cadenas, libertades, colocación, captura
│   ├── 規則.zy          legalidad, ko, detección de fin de partida
│   ├── 計算.zy          puntuación por área, komi, resultado
│   └── 思考.zy          generación y evaluación de jugadas de la IA
├── 表示/                presentación
│   ├── 文字.zy          métricas de ancho, relleno, truncado
│   ├── 描画.zy          tablero, cursor, panel, pantallas
│   └── 主題.zy          temas de fichas y aritmética de maquetación
├── 言語/                textos de interfaz en tiempo de ejecución
│   ├── 取次.zy          despachador, estado del idioma, catálogo de claves
│   ├── 道具.zy          vocabulario de 棋戦 y 集計 — ja · en · es
│   ├── 日本語.zy        ja
│   ├── 한국어.zy        ko
│   ├── 中文.zy          zh
│   ├── English.zy       en
│   └── Español.zy       es
├── 試験/                suites de prueba
│   ├── 全試験.sh        ejecuta todo
│   ├── 文字試験.zy      aritmética de columnas
│   ├── 言語検証.zy      puerta de completitud i18n
│   ├── api試験.zy       api/ resuelve al mismo motor
│   ├── 盤試験.zy        motor de reglas
│   ├── 計算試験.zy      puntuación
│   ├── 性能試験.zy      profundidad de recursión y coste en 19×19
│   └── 図.zy            lector de diagramas de texto para posiciones de prueba
└── api/                 traducciones de la API a nivel de identificadores
    ├── english.zy
    └── espanol.zy
```

Cuatro puntos de entrada, un solo juego. `囲碁.zy`, `바둑.zy` y `围棋.zy` solo se
diferencian en el idioma que preseleccionan; `go.zy` abre en el menú de idiomas y
existe para la terminal donde escribir CJK es incómodo.

`観戦.zy` es un quinto, y lo que preselecciona es el **modo**, no el idioma: abre
la misma pantalla de configuración con 手番 puesto en 観戦. Existe porque un punto
de entrada es lo que una lista de scripts puede enseñar — el selector del
playground, el `zyp.toml` —, y un modo al que solo se llega recorriendo un menú
con las flechas es un modo que casi nadie encuentra. Devuelve 手番 a 黒 o 白 en esa
pantalla y vuelve a ser una partida normal.

El tablero es un **array plano de `N × N` puntos**, indexado desde 1, con
valores `0` vacío, `1` negras, `2` blancas. El punto `(fila, columna)` vive en
el índice `(fila - 1) × N + columna`. Un array plano gana a una matriz aquí:
hace trivial la aritmética de vecinos y evita la indexación anidada en el bucle
más interno del flood fill, que es el código más caliente del programa.

Como las funciones de Zymbol llamadas directamente por nombre tienen **ámbito
aislado** — solo ven sus parámetros —, el tablero nunca es estado global. Se
pasa explícitamente a cada función y se muta mediante parámetros de salida `<~`
allí donde la mutación es intencionada. Ver [DESIGN.md](DESIGN.md) para el
contrato completo de módulos.

---

## Internacionalización

囲碁 usa **los dos** mecanismos de i18n de Zymbol, que resuelven problemas
distintos:

**Textos de interfaz en tiempo de ejecución** (`言語/`) — lo que lee el jugador,
en cinco idiomas. `言語::設定(コード)` selecciona el idioma por código ISO 639-1 y
`言語::語(鍵)` devuelve la cadena; la elección persiste toda la sesión como estado
de módulo, así que ninguna función de dibujo tiene que arrastrar un parámetro de
idioma.

Cada idioma implementa el mismo contrato de cuatro funciones. `語(鍵)` es una
búsqueda estática; las otras tres **componen** frases, porque una tabla estática
no puede expresar «blancas ganan por 1,5 puntos» en cinco gramáticas:

| Función | Propósito |
|---------|-----------|
| `語(鍵)` | cadena estática para una clave |
| `路盤名(路)` | nombre del tablero — 九路盤 · 9줄 바둑판 · 九路棋盘 · 9×9 |
| `結果文(勝色, 差, 中押)` | la frase de resultado — 白の1目半勝ち · 백 1집반승 · 白胜1目半 · White wins by 1.5 points · las blancas ganan por 1,5 puntos |
| `取石文(数)` | anuncio de captura, con concordancia de plural donde el idioma la necesita |

Las claves son conceptos japoneses con prefijo de dominio (`区画.アゲハマ`,
`報せ.コウ`), porque la base del sistema es el japonés y los demás idiomas se
apoyan encima: pedir `区画.アゲハマ` es pedir un concepto, no un identificador
inglés. El prefijo es lo que mantiene el sistema verificable: una clave nunca
puede coincidir con su propia traducción japonesa (`終局.石`, nunca `石` a
secas), así que un idioma al que le falte una clave devuelve la clave misma y
`試験/言語検証.zy` recorre el catálogo maestro contra cada idioma —japonés
incluido— y falla ante cualquier cadena que vuelva sin cambiar. Añadir un idioma
son tres ediciones, y la puerta te dice al instante qué olvidaste.

**Traducción de la API a nivel de identificadores** (`api/`) — capas de
reexportación puras que exponen la API pública del motor con nombres en inglés y
español, sin lógica y sin coste en ejecución. Alguien que no lea japonés puede
escribir su propio front-end contra `en::play(...)` o `es::jugar(...)` sin abrir
nunca un archivo fuente en japonés. Las constantes se reexportan con `.` y las
funciones con `::`, y así se leen: `es.NEGRO`, `es::jugar(…)`. Las dos capas
cubren la superficie pública completa de `核/` — 21 nombres de `盤`, 6 de `規則`,
4 de `計算` — y `試験/api試験.zy` juega la misma jugada bajo los dos nombres y
compara tablero, capturas y punto de ko, incluidos los parámetros de salida de
`着手`, que es donde un reexport roto se notaría primero.

**Vocabulario de los instrumentos** (`言語/道具.zy`) — `棋戦` y `集計` no son el
juego, y meter cincuenta rótulos de banco de pruebas en un catálogo que existe
para lo que lee un *jugador* lo diluiría, así que sus palabras viven en un
catálogo aparte que responde en japonés, inglés y español, en japonés por defecto
como el juego. Solo el catálogo está aparte:
el idioma activo sigue viniendo de `言語/取次` y la puerta de completitud lo
recorre igual. Los registros de `棋譜/` no se traducen — un conjunto de datos
partido en dos idiomas son dos conjuntos de datos.

La arquitectura que se describe aquí está escrita como doctrina común en
[USERAPPI18N.md](https://github.com/zymbol-lang/interpreter/blob/main/USERAPPI18N.md);
donde 囲碁 todavía no la cumple, lo dice [AUDITORIA_I18N_ES.md](AUDITORIA_I18N_ES.md).

Es el
patrón de tres capas de `zymbol-design/I18N.md`, aplicado a un motor
real y no a un fixture de pruebas.

---

## Limitaciones

1. **Las piedras muertas cuentan como vivas.** La puntuación por área asume que
   las piedras muertas se han capturado de verdad. Si la partida termina con
   piedras muertas en el tablero, cuentan para su dueño. Aplica la práctica
   habitual: seguir jugando hasta retirar los grupos muertos. La detección
   heurística de grupos muertos está en la hoja de ruta.
2. **IA de nivel principiante.** Ver arriba. Sin lectura de escaleras, sin vida
   y muerte, sin cálculo de final.
3. **Solo ko simple por defecto.** El superko posicional es opcional.
4. **El ancho de los emojis depende de tu terminal y tu fuente.** Si las piedras
   se salen de su celda, cambia al tema 字 con `t`.
5. **Ya en ambos motores.** El proyecto salió solo con tree-walker porque
   `--vm` descartaba en silencio los parámetros de salida de funciones de módulo
   (HLZ-008) y no sabía cortar un String dentro de una (HLZ-009). Ambos están
   corregidos en el intérprete, y las seis suites —y el juego mismo— corren
   idénticas bajo `zymbol run --tw` y `zymbol run --vm`. Hay que nombrar el
   motor: desde Zymbol v0.0.11 un `zymbol run` sin más es la VM, y antes era el
   tree-walker.

---

## Estado

| Fase | Contenido | Estado |
|------|-----------|--------|
| 1 | Base i18n: cinco idiomas, despachador, catálogo de claves, puerta de completitud | **hecho** |
| 2 | 表示/文字: métricas de ancho para CJK, emoji y formas de ancho completo | **hecho** |
| 3 | 核/盤 + 核/規則: cadenas, libertades, captura, suicidio, ko, legalidad | **hecho** |
| 4 | 核/計算: puntuación por área, komi, 持碁, mapa de propiedad | **hecho** |
| 5 | 表示/描画 + 表示/主題: tablero, temas, cursor, panel, control con `>>?` | **hecho** |
| 6 | 対局 + puntos de entrada: bucle de turnos, historial, 待った, los cuatro lanzadores | **hecho** — por turnos |
| 7 | 核/思考: detección de ojos (眼) y jugadas útiles (有用手) | **hecho** |
| 8 | 核/思考: la IA y sus tres niveles | **hecho** |
| 9 | 棋戦: banco IA contra IA — tiempos, memoria, estadísticas de nivel y personalidad, partidas reproducibles | **hecho** |
|   | *400 partidas: Principiante pierde el 90% contra los otros dos niveles, pero Intermedio contra Avanzado es cara o cruz. La memoria se movió 96 KB en 200 partidas.* | |
|   | *y la VM de registros resulta 8–14× más rápida que el tree-walker en esta carga, no el ~4× que dice la documentación* | |
| 10 | api/: capas de traducción de la API a nivel de identificadores | pendiente |
| 11 | 棋譜 (exportación SGF), 置き碁 (handicap), superko posicional, benchmark TW contra VM | pendiente |

Todo lo marcado como hecho está cubierto por `試験/全試験.sh`:

```bash
bash 試験/全試験.sh
```

```
─── 試験/文字試験.zy    PASS — column arithmetic holds
─── 試験/言語検証.zy    PASS — every key resolves in every locale
─── 試験/api試験.zy     PASS — api/english and api/espanol resolve to the same engine
─── 試験/盤試験.zy      PASS — every rule case behaved
─── 試験/計算試験.zy    PASS — scoring behaved
─── 試験/思考試験.zy    PASS — the engine reads the position
─── 試験/描画試験.zy    PASS — the grid holds together
全試験 PASS
```

Ya hay rival. Medido en la máquina que lo construyó: **0,18 s por jugada en
9 × 9**, 0,62 s en 19 × 19 — una partida completa de la IA contra sí misma, 93
jugadas, tardó 16 segundos y propuso **cero jugadas ilegales**.

Los casos de reglas se escriben como diagramas de texto, para poder comprobarlos
a ojo:

```zymbol
局面 = 図::読図([
    ".OX..",
    "O.OX.",      // negras juegan 7 y capturan la piedra blanca de 8;
    ".OX..",      // blancas no pueden recapturar en 8 — eso es el ko
    ".....",
    "....."
])
```

---

## Primitivas de Zymbol usadas

| Primitiva | Uso en 囲碁 |
|-----------|-------------|
| `>>\| { }` | Bloque TUI — pantalla alterna, raw mode |
| `>>~ (f, c, BKS, fg, bg) > items` | Salida posicionada; todo el tablero, el panel y el cursor |
| `>>!` | Limpiar pantalla (transiciones) |
| `>>?` | Tamaño real de la terminal — disponibilidad de tableros y elección de maquetación |
| `<<\| var` | Lectura de tecla bloqueante (el juego es por turnos, no en tiempo real) |
| `fn(x<~)` | Parámetros de salida — mutación del tablero a través de fronteras de módulo |
| `<# ./ruta => alias` | Importaciones de módulos en tres subdirectorios |
| `#> { alias::fn => nombre }` | Reexportación — las capas de traducción de la API |
| Estado de módulo | Idioma seleccionado, contadores de prisioneros, historial de posiciones |
| Match `??` | Tablas de cadenas, redacción del resultado, clasificación de patrones |

---

## Hallazgos del lenguaje

Los bugs, carencias e ideas de mejora encontrados al construir 囲碁 se
documentarán en `HALLAZGOS_ES.md`, siguiendo la convención de Serpiente y
Hov veS.

Uno ya se conoce de antemano. Serpiente lo encontró como
[BUG-004](https://github.com/zymbol-lang/zySerpiente): el emoji de la fruta
ocupaba dos columnas de terminal pero se almacenaba en una sola coordenada, así
que la serpiente podía entrar por la columna derecha sin registrar la colisión,
y borrar el emoji exigía limpiar dos columnas. 囲碁 responde a esto de forma
estructural y no con un caso especial — **cada celda del tablero mide dos
columnas en todos los temas**, así que una piedra llena su celda exactamente y
la aritmética de la rejilla no tiene costuras. Si eso se sostiene en las
terminales reales es una de las cosas que este proyecto está aquí para
averiguar.
