# 囲碁 (Igo)

🌐 [zymbol-lang.org](https://zymbol-lang.org) · ▶ [playground](https://zymbol-lang.org/playground.html)

> **Targets Zymbol v0.0.8**

The game of Go for the terminal, written entirely in Zymbol, with an AI opponent,
full rule enforcement, and automatic scoring.

囲碁 is the third real TUI game written in Zymbol, after
[Serpiente](https://github.com/zymbol-lang/zySerpiente) and
[Hov veS](https://github.com/zymbol-lang/zyKlingonGalaxy). It was built to
validate a different class of language capability: a large persistent data
structure (up to 361 points) threaded across cooperating modules, recursive
graph traversal (group and liberty detection by flood fill), a heuristic
decision engine, and a double-width glyph grid where every cell is exactly two
terminal columns.

> **Validation project for Zymbol v0.0.8** — stress-tests recursive flood fill
> at depth, multi-module state threading through isolated function scopes,
> double-width glyph layout under `>>~`, terminal-size gating with `>>?`, and
> two levels of internationalization across five languages (runtime UI strings
> and identifier-level API translation).

> **日本語:** [README_JA.md](README_JA.md) · **Español:** [README_ES.md](README_ES.md)
> · **Technical spec:** [DESIGN.md](DESIGN.md) · **Complexity test:** [BENCHMARK.md](BENCHMARK.md)
> · **i18n audit:** [AUDITORIA_I18N_ES.md](AUDITORIA_I18N_ES.md)

> The i18n architecture this project is the reference for is written up as
> project-wide doctrine in
> [USERAPPI18N.md](https://github.com/zymbol-lang/interpreter/blob/main/USERAPPI18N.md).

---

## Why Japanese?

The game was invented in China (围棋, *wéiqí*) and is played across Korea
(바둑, *baduk*) and Vietnam (cờ vây). It reached the West through Japan, which
is why the international name is *go* and why the vocabulary used worldwide —
*komi*, *atari*, *ko*, *hoshi*, *dame*, *jigo* — is Japanese.

So the code is written in Japanese. Every identifier, module name, and file
name uses kanji and kana; the rule vocabulary in the source is the same
vocabulary a player already knows. This also fills a gap in the Zymbol project:
Korean (Z-Tic-Tac-Toe), Klingon (Hov veS), Spanish and Greek (i18n test suite)
were already covered — Japanese was not.

The interface, though, is available in **five languages**: Japanese (日本語),
Korean (한국어), Mandarin (中文), English, and Spanish — the three languages the
game is actually played in across Asia, plus the two the project is documented
in. Adding a sixth (Vietnamese *cờ vây* is the obvious gap) is three edits: a
locale file, an import, one arm in each dispatch.

---

## How to play

Requires the [Zymbol interpreter](https://github.com/zymbol-lang/interpreter)
v0.0.8 or later:

```bash
git clone https://github.com/zymbol-lang/zy-GO
cd zy-GO
zymbol run 囲碁.zy
```

> Runs under the register VM, Zymbol's default engine since v0.0.11.
> `zymbol run --tw 囲碁.zy` plays the same game under the tree-walker; see
> [Limitations](#limitations).

### Terminal size

The game reads the real terminal size with `>>?` at startup and offers only the
board sizes that fit. Every board cell is exactly **two columns** wide, so the
board block measures `2N + 7` columns by `N + 2` rows.

| Board | Japanese | Minimum terminal | With side panel |
|-------|----------|------------------|-----------------|
| 9 × 9 | 九路盤 | 27 × 15 | 51 × 13 |
| 13 × 13 | 十三路盤 | 35 × 19 | 59 × 17 |
| 19 × 19 | 十九路盤 | 47 × 25 | 71 × 23 |

The side-by-side layout needs more columns but fewer rows, so a 19 × 19 board
fits a classic 80 × 24 terminal with the panel beside it.

Below the side-panel width the status panel is drawn under the board instead of
beside it. Below the minimum, that board size is greyed out in the setup screen
with the exact dimensions it needs. If the terminal is too small for even 9 × 9,
the game exits with a message rather than drawing a broken board.

---

## Controls

| Key | Action | Japanese |
|-----|--------|----------|
| `↑` `↓` `←` `→` | Move the cursor | カーソル移動 |
| `↵` | Place a stone at the cursor | 着手 |
| `p` | Pass | パス |
| `u` | Undo the last exchange (your move + the AI's reply) | 待った |
| `e` | Score estimate | 目算 |
| `t` | Cycle stone theme | 主題切替 |
| `?` | Help overlay | ヘルプ |
| `q` | Resign / quit | 投了 |

> **On the arrow keys.** `<<|` returns the arrow glyphs themselves — `'↑'`,
> `'↓'`, `'←'`, `'→'` — not the letters `'U'`, `'D'`, `'L'`, `'R'` that
> GUIDE.md §3b documents. The guide is wrong; Serpiente has been matching on
> the glyphs since v0.0.5. See [HALLAZGOS_ES.md](HALLAZGOS_ES.md) HLZ-006.

---

## Screens

### Setup — 対局設定

A single screen holds every choice. `↑` `↓` select the row, `←` `→` change the
value, `↵` starts the game.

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

Board sizes that do not fit the current terminal are shown dimmed with their
required size. Choosing an integer komi (6 or 7) makes 持碁 — a draw — possible;
the default 6.5 makes it impossible.

**手番 — which side you take.** 黒 opens, so choosing 白 means the AI plays
first. The third value, **観戦**, means you take neither: both sides are played
by the engine and you watch. See [Spectating](#spectating--観戦).

**黒 and 白 — which engine plays each colour.** The seat you take reads `あなた`
(you) and does not turn; the other one picks between the engine versions —
`v2` is the current one, `v1` is the v0.0.8 engine kept frozen under `版/`.
Watching, both rows are yours to set, so `v1` against `v2` is a game you can sit
and watch rather than a table of numbers.

There are two rows rather than one "opponent" because one row stops being enough
the moment there are more than two versions: with a v3 there is v1 against v3 and
v2 against v3 to look at as well. Per colour, every pairing is already there.

### Board — 対局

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

Columns are lettered `A`–`T` skipping `I`, the international convention; rows
count upward from the bottom. `╋` marks the 星 (hoshi) star points. `＋` is the
cursor over an empty intersection; over an occupied one the stone is drawn with
an inverted background. The status line under the board reports rejected moves,
captures, and pass announcements.

### End of game — 終局

Two consecutive passes end the game and scoring runs automatically:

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

Resignation reports 中押し勝ち (a win by resignation, no point count). An exact
tie reports 持碁 (jigo).

### Spectating — 観戦

Set 手番 to 観戦 and the engine plays both sides while you watch. It is the same
board, the same panel and the same end-of-game count as a played game — what
changes is who decides the next move, and therefore what a keystroke is for.

```
 space   pause / resume
 s       one move, then pause
 t       cycle the theme
 ?       the controls, in a panel
 q       leave
```

The status line under the board carries the state — `watching` or `paused` — and
is 25 columns wide on a 9-road board, which is why the full list lives behind
`?` rather than in it.

While it plays, the key is read **without blocking**, so the game advances on
its own and a keystroke only changes its speed; while it is paused the read
blocks, which is what makes a pause a pause. The last move played is
highlighted, since there is no cursor to put anywhere.

The ending comes in two steps. The board is left exactly as it stands and the
status line offers the result; a keypress then draws the result over the side
panel, **beside the board rather than instead of it**. A finished board is half
of the result, and showing the numbers by erasing it throws that half away.
(On a terminal too narrow for the side panel there is no room for a framed box
next to the board, and it ends the way a played game does.)

Nothing is written to disk and nothing needs a shell, so this is the mode that
runs in the browser — unlike `棋戦.zy`, which is an instrument: it needs a clock
from `BashExec` and writes its records to `棋譜/`.

### Two machines, one game — 通信対局

Two copies of zy-GO play each other over the network. One waits, the other joins,
and either seat may hold the AI or a person:

```bash
zymbol run net.zy host --name MSI
zymbol run net.zy join 192.168.1.20 --name Raspberry
```

| Option | What it does |
|--------|--------------|
| `--seat ai\|human` | who plays at this end; the AI when not said |
| `--level 1\|2\|3` · `--engine 1\|2\|3` | level and engine version of this end |
| `--board` · `--komi` · `--colour black\|white` · `--port` | the host only: the game, its own colour and the port (8088) |
| `--pause MS` | wait before each AI move: 500 on screen, 0 as text |
| `--text` | one line per move instead of the screen |
| `--record FILE` | save the record |
| `--lang ja\|ko\|zh\|en\|es` · `--theme` · `--name` | language, stones and name |

No stones travel, only moves. Each end lays its own board with its own rules,
checks what it is sent, and at the end the two compare ("the two boards match").
A lost answer is asked for again; after a minute with nobody at the other end, it
says so and leaves.

It needs Zymbol v0.0.13 (`std/web`). It is not encrypted: it is for a home network.
Two players and no more; a third is told the seats are taken. A browser cannot
listen, so this mode is not in the playground. The host needs its port open; the
guest has nothing to open.

### The record — 棋譜

Press `k` on the final screen, after the result, and the game is printed as a
record when the alternate screen closes — in the terminal's scrollback, or in
the panel under the playground's canvas, where it can be copied.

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

Same shape as the records `棋戦.zy` writes, and untranslated whatever the
display language is, because a dataset split across two languages is two
datasets. Nothing is written to disk: the browser has no disk, and a record that
only exists on one of the two platforms is a record nobody collects.

**Takebacks are in it.** `undo 4` says the player rewound to four moves. It
would have been easy to drop them — they are not part of the game that was
played — and they are the most interesting lines in the file: what a person
unplays says as much about how they play as what they play.

The point of keeping it is that self-play cannot produce it. `対戦.zy` can play
ten thousand games of engine against engine and never show the one thing that
matters here — how a person beats this engine. That is what these records hold.

### The same game in another language

`围棋.zy` on a classic 80 × 24 terminal — 19 × 19 fits side by side with the
panel, and every label comes from the Mandarin locale:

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

`바둑.zy` on a narrow terminal, with the 月 theme. Below the side-panel width
the panel collapses to one dense line rather than a framed box, because a tall
narrow terminal cannot afford ten rows of frame:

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

## Themes — 主題

Three stone sets, switchable mid-game with `t`. Every cell stays exactly two
columns wide in all three, so the layout never shifts:

| Theme | Black | White | Width | Notes |
|-------|-------|-------|-------|-------|
| 石 (stone) | ⚫ | ⚪ | 2 columns | Default. Best terminal support among the emoji sets. |
| 月 (moon) | 🌑 | 🌕 | 2 columns | Same geometry, different mood. |
| 字 (ASCII) | `X` | `O` | 1 column + connector | Portable fallback for terminals that mis-measure emoji. |

The ASCII theme deliberately avoids `●` and `○`. Those characters are *East
Asian Ambiguous* width: one column in a Western terminal, two in a CJK-configured
one, which is exactly the class of glyph that breaks column arithmetic.

---

## Rules implemented

| Rule | Japanese | Behaviour |
|------|----------|-----------|
| Stones and chains | 石 · 連 | Orthogonally adjacent same-colour stones form one chain |
| Liberties | ダメ | Empty points adjacent to a chain |
| Capture | 取り · アゲハマ | A chain with zero liberties is removed and counted as prisoners |
| Capture precedence | — | Opponent chains are captured before the played stone's own liberties are checked |
| Suicide | 自殺手 | Illegal unless the move captures first |
| Ko | コウ | A move that recreates the immediately previous position is illegal |
| Pass | パス | Always legal |
| End of game | 終局 | Two consecutive passes — never decided by the program |
| Resignation | 投了 | `q` during play |
| Komi | コミ | Configurable; compensation added to White |
| Draw | 持碁 | Possible only with an integer komi |
| Star points | 星 | Drawn per board size; used by the opening book |

Positional superko (prohibiting *any* repeated whole-board position, not just
the previous one) is available as an option — it costs a position history, so
it is off by default.

### Knowing when to stop

Go has no automatic end. The game finishes when **both players pass**, because
only the players can judge that nothing worth playing is left — and a beginner
cannot yet make that judgement. So the program does not decide it, but it does
say when the side to move has no move that is neither illegal nor a self-filled
eye:

```
 nothing useful left — press p to pass
```

That is `核/思考.zy` reading the position: `眼()` decides whether an empty point
is an eye of a colour, `有用手()` lists the legal moves that are not one. The
same two functions are what the AI will be built on — an engine that fills its
own eyes is not an opponent, it is a suicide machine.

---

## Scoring — 計算

囲碁 scores by **area** (the Chinese method) and presents it with Japanese
vocabulary. Each player's score is their stones on the board plus the empty
points their stones fully surround; White then adds komi.

Area scoring was chosen for one decisive reason: it is fully computable by the
program. Japanese territory scoring requires both players to first *agree* on
which groups are dead — a negotiation phase that a beginner-strength AI cannot
resolve honestly, and getting it wrong means reporting the wrong winner. Area
scoring also handles 「セキ」 (seki) correctly with no special case, since shared
liberties simply count for nobody.

The two methods almost always agree within one point on the same final position,
so the result you see is the result a Japanese-rules count would give.

---

## The AI — 思考

The opponent is a layered heuristic move generator, not a search engine. For
each legal candidate it accumulates a score across the layers below, then plays
the best one — with an amount of randomness that depends on the level:

| Layer | Japanese | What it rewards |
|-------|----------|-----------------|
| 1 | 合法手 | Legality: no suicide, no ko, never fill your own eye |
| 2 | 取り | Capturing — weighted by how many stones come off |
| 3 | アタリ逃げ · 守り | Escaping atari when the escape actually gains liberties, and giving a chain that is down to two liberties another one — before the net closes |
| 4 | アタリ · 追討 | Putting an opponent chain in atari, and pressing a neighbouring one — weighted by what it is worth and by how few liberties it has left |
| 5 | 形 | 3 × 3 shape patterns around the opponent's last move (hane, extension, connection, cut) |
| 6 | 勢力 | An influence map, favouring the boundary between the two spheres |
| 6b | 侵入 | The same map read from the other side: a penalty for playing deep in the opponent's sphere with no tactical reason |
| 7 | 布石 | An opening book for the first moves: star and 3-4 points, never the first or second line |

| Level | Japanese | Behaviour |
|-------|----------|-----------|
| Beginner | 初級 | Layers 1–4 only, heavy randomness among the top candidates |
| Intermediate | 中級 | All layers, moderate randomness |
| Advanced | 上級 | All layers, wider candidate scan, near-deterministic |

**Honest strength estimate:** a weak beginner, somewhere around 25 kyu. It will
capture what you leave hanging, save its own stones from atari, refuse to fill
its own eyes, open in a corner and avoid the first two lines while the board is
open. It will not read a ladder to its conclusion or judge a life-and-death
problem. That is the point — the AI exists to prove the language can express a
non-trivial decision engine, not to beat you.

One term is not in the table above and earns its place: **self-atari**. Without
a penalty for leaving your own chain on one liberty while capturing nothing, the
engine walks into capture cheerfully and every other layer is wasted.

**Why 6b exists.** Layer 3 only looks at the liberties a move has the *instant*
it is played, and a stone dropped into the middle of the opponent's territory
has two or three of them right then. It passes every check the engine can make
and is captured for free a few moves later, which takes reading to see. Layer 6b
stands in for the reading it does not do. A concrete tactical reason cancels it
— the move captures, connects two of our chains, actually ataris an enemy chain,
or actually rescues one of ours — but "it touches two or more enemy stones" is
deliberately **not** one of them: a deep invasion is by definition surrounded by
enemy stones, so that excuse would switch the guard off on exactly the moves it
exists to catch.

Its weights were not tuned by self-play, and the reason is worth stating: this
engine's scoring counts stones on the board with **no dead-stone removal**, so
an invasion neither side is strong enough to kill is worth a point to the
invader at the end. Against that scorer, discouraging invasions can only look
like a loss — measured, and it does: over 200 games at 13 × 13 the guarded side
won 86 (the unguarded control split 99–101). Against a person who does capture
the invasion, it is the opposite. The guard is validated by position tests in
`試験/思考試験.zy`, not by the ladder.

**Is it getting better?** `対戦.zy` answers that and nothing else: it plays the
current engine against the frozen ones under `版/`, swapping colours every game
from a seed given as an argument.

| | what it added | vs the one before |
|---|---|---|
| v1 | the v0.0.8 engine | — |
| v2 | invasion guard · hunting weighted by the prey | 263 of 400 |
| v3 | defence at two liberties | 342 of 600 |

v3 beats v1 **275 of 400**. Adding v4 tomorrow is: freeze today's file as
版/思考v4.zy, write the new one, add one line each to 選ぶ() and 版名(). See
BENCHMARK.md — including the two things the ladder said that were not obvious,
one of which was that an idea we were sure about was worth nothing at all, and
the time the ladder measured the wrong thing and a position test caught it.

**Before concluding anything about the engine, try 上級.** Same engine on both
sides, one at advanced and one at intermediate: 179 to 121 over 300 games. A
level is how far below the best a move may score and still be picked, so 中級
gives away about a version's worth of strength on purpose.

The level is a single number — how far below the best a move may score and still
be picked (60 / 25 / 5 points). A beginner is not a program that plays badly on
purpose; it is one that cannot tell a good move from a nearly-good one.

---

## Architecture

```
zy-GO/
├── 囲碁.zy              entry point, Japanese          ┐
├── 바둑.zy              entry point, Korean            │ same game,
├── 围棋.zy              entry point, Mandarin          │ preselected
├── go.zy                entry point, language menu     ┘ language
├── 観戦.zy              entry point, spectating — the engine plays both sides
├── net.zy · 通信.zy     entry points, two machines — net.zy in English, 通信.zy in Japanese
├── 通信対局.zy          the game between two machines — arguments, loop, report
├── 通信/                約束 · 席主 · 客 — what crosses the network, the host, the guest
├── 対局.zy              match controller — turn loop, history, undo
├── 棋戦.zy              AI vs AI, instrumented — see BENCHMARK.md
├── 対戦.zy              version against version — the ladder, see BENCHMARK.md
├── 版/思考v1.zy         the v0.0.8 engine, frozen — no guard, no hunting
├── 版/思考v2.zy         the first v0.0.9 engine, frozen — guard and hunting
├── 集計.zy              sums every run into one set of matrices
│                       records go to zy-GO-kifu (ZYGO_KIFU to redirect)
├── 核/                  engine
│   ├── 盤.zy            board state, chains, liberties, placement, capture
│   ├── 規則.zy          legality, ko, end-of-game detection
│   ├── 計算.zy          area scoring, komi, result
│   └── 思考.zy          AI move generation and evaluation
├── 表示/                presentation
│   ├── 文字.zy          display-width metrics, padding, truncation
│   ├── 描画.zy          board, cursor, panel, screens
│   └── 主題.zy          stone themes and layout arithmetic
├── 標準/                Japanese layer over the standard library
│   ├── 乱数.zy          std/random  — 整数 範囲 重み
│   ├── 入出力.zy        std/io      — 読込 書込 追記 存在 削除 一覧 階層作成
│   └── 端末.zy          std/term    — 幅 左詰 右詰 中央 切詰
├── 言語/                runtime UI strings
│   ├── 取次.zy          dispatcher, locale state, key catalogue
│   ├── 道具.zy          vocabulary for 棋戦 and 集計 — ja · en · es
│   ├── 日本語.zy        ja
│   ├── 한국어.zy        ko
│   ├── 中文.zy          zh
│   ├── English.zy       en
│   └── Español.zy       es
├── 試験/                test suites
│   ├── 全試験.sh        runs everything
│   ├── 文字試験.zy      column arithmetic
│   ├── 言語検証.zy      i18n completeness gate
│   ├── api試験.zy       api/ resolves to the same engine
│   ├── 盤試験.zy        rule engine
│   ├── 計算試験.zy      scoring
│   ├── 性能試験.zy      recursion depth and 19×19 cost
│   └── 図.zy            text-diagram parser for readable test positions
└── api/                 identifier-level API translations
    ├── english.zy
    └── espanol.zy
```

Four entry points, one game. `囲碁.zy`, `바둑.zy` and `围棋.zy` differ only in the
locale they preselect; `go.zy` opens on the language menu and is there for the
terminal where typing CJK is inconvenient.

`観戦.zy` is a fifth, and what it preselects is the **mode**, not the locale: the
same setup screen opens with 手番 sitting on 観戦. It exists because an entry
point is what a list of scripts can show — in the playground's picker, and in
`zyp.toml` — and a mode reachable only by arrowing through a menu is a mode most
people never find. Move 手番 back to 黒 or 白 on that screen and it is an
ordinary game again.

The board is a **flat array of `N × N` points**, 1-indexed, values `0` empty,
`1` black, `2` white. Point `(row, col)` lives at index `(row - 1) × N + col`.
A flat array beats a matrix here: it makes the neighbour arithmetic trivial and
avoids nested indexing in the innermost loop of the flood fill, which is the
hottest code in the program.

Because Zymbol functions called directly by name have **isolated scope** — only
their parameters are visible — the board is never global state. It is passed
explicitly to every function, and mutated through `<~` output parameters where
mutation is intended. See [DESIGN.md](DESIGN.md) for the full module contract.

---

## Internationalization

囲碁 uses **both** of Zymbol's i18n mechanisms, which solve different problems:

**Runtime UI strings** (`言語/`) — the text a player reads, in five languages.
`言語::設定(コード)` selects a locale by ISO 639-1 code and `言語::語(鍵)` returns
the string; the choice persists for the whole session as module state, so no
render function has to carry a language parameter.

Every locale implements the same four-function contract. `語(鍵)` is a static
lookup, and the other three compose sentences — because a static table cannot
express "White wins by 1.5 points" in five grammars:

| Function | Purpose |
|----------|---------|
| `語(鍵)` | static string for a key |
| `路盤名(路)` | board name — 九路盤 · 9줄 바둑판 · 九路棋盘 · 9×9 |
| `結果文(勝色, 差, 中押)` | the result sentence — 白の1目半勝ち · 백 1집반승 · 白胜1目半 · White wins by 1.5 points · las blancas ganan por 1,5 puntos |
| `取石文(数)` | capture announcement, with plural agreement where the language needs it |

Keys are Japanese concepts with a domain prefix (`区画.アゲハマ`, `報せ.コウ`),
because the base of the system is Japanese and every other language sits on top
of it — asking for `区画.アゲハマ` asks for a concept, not for an English
identifier. The prefix is what keeps the system verifiable: a key can never
equal its own Japanese translation (`終局.石`, never plain `石`), so a locale
missing a key returns the key itself and `試験/言語検証.zy` walks the master
catalogue against every locale — Japanese included — and fails on any string
that comes back unchanged. Adding a language is three edits and the gate tells
you immediately what you forgot.

**Identifier-level API translation** (`api/`) — pure re-export layers that expose
the engine's public API under English and Spanish names, with zero logic and
zero runtime cost. A developer who does not read Japanese can write their own
front-end against `en::play(...)` or `es::jugar(...)` and never open a Japanese
source file. Constants re-export with `.` and functions with `::`, and they read
the same way — `en.BLACK`, `en::play(…)`. The two layers cover the whole public
surface of `核/`: 21 names from `盤`, 6 from `規則`, 4 from `計算`.

Because a re-export layer carries no logic, there is one thing worth testing:
that a call under the English or Spanish name returns what the Japanese name
returns. `試験/api試験.zy` plays the same move under both names and compares the
board, the capture count and the ko point — including the output parameters of
`着手`, which is where a broken re-export would show up first.

This is the three-layer pattern from `zymbol-design/I18N.md`, applied
to a real engine rather than a test fixture.

**Vocabulary for the instruments** (`言語/道具.zy`) — `棋戦` and `集計` are not the
game, and folding fifty benchmark labels into a catalogue that exists for what a
*player* reads would dilute it, so their words live in a separate catalogue that
answers in Japanese, English and Spanish — Japanese by default, as the game does. Only the catalogue is separate: the active locale
still comes from `言語/取次`, and the gate walks it the same way. The records under
`棋譜/` are not translated at all — a dataset split across two languages is two
datasets.

The architecture described here is written up as project-wide doctrine in
[USERAPPI18N.md](https://github.com/zymbol-lang/interpreter/blob/main/USERAPPI18N.md);
where 囲碁 does not yet meet it, [AUDITORIA_I18N_ES.md](AUDITORIA_I18N_ES.md) says
so.

---

## Limitations

1. **Dead stones count as alive.** Area scoring assumes dead stones have actually
   been captured. If the game ends with dead stones still on the board, they
   count for their owner. Standard practice applies: keep playing until the dead
   groups are off the board. Heuristic dead-group detection is on the roadmap.
2. **Beginner-strength AI.** See above. No ladder reading, no life-and-death
   solving, no endgame counting.
3. **Simple ko only by default.** Positional superko is opt-in.
4. **Emoji width depends on your terminal and font.** If stones straddle their
   cells, switch to the 字 theme with `t`.
5. **Both engines now.** The project shipped tree-walker only because `--vm`
   silently dropped output parameters of module functions (HLZ-008) and could
   not slice a String inside one (HLZ-009). Both are fixed in the interpreter,
   and all six suites — plus the game itself — now run identically under
   `zymbol run --tw` and `zymbol run --vm`. Name the engine: since Zymbol
   v0.0.11 a bare `zymbol run` is the VM, and before it was the tree-walker.

---

## Status

| Phase | Content | State |
|-------|---------|-------|
| 1 | i18n foundation: five locales, dispatcher, key catalogue, completeness gate | **done** |
| 2 | 表示/文字: display-width metrics for CJK, emoji and fullwidth glyphs | **done** |
| 3 | 核/盤 + 核/規則: chains, liberties, capture, suicide, ko, legality | **done** |
| 4 | 核/計算: area scoring, komi, 持碁, ownership map | **done** |
| 5 | 表示/描画 + 表示/主題: board, themes, cursor, panel, `>>?` gating | **done** |
| 6 | 対局 + entry points: turn loop, history, 待った, the four launchers | **done** — hot-seat |
| 7 | 核/思考: eye detection (眼) and useful-move enumeration (有用手) | **done** |
| 8 | 核/思考: the AI and its three levels | **done** |
| 9 | 棋戦: AI vs AI harness — timing, memory, level and personality statistics, replayable game records | **done** |
|   | *400 games: Beginner loses 90% to both other levels, but Intermediate against Advanced is a coin flip. Memory moved 96 KB over 200 games.* | |
|   | *and the register VM turns out to be 8–14× faster than the tree-walker on this workload, not the ~4× the docs claim* | |
| 10 | api/: identifier-level API translation layers | pending |
| 11 | 棋譜 (SGF export), 置き碁 (handicap), positional superko, TW vs VM benchmark | pending |

Everything marked done is covered by `試験/全試験.sh`:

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

There is an opponent now. Measured on the machine that built it: **0.18 s per
move on 9 × 9**, 0.62 s on 19 × 19 — a full self-play game of 93 moves ran in
16 seconds and proposed **zero illegal moves**.

Rule cases are written as text diagrams so they can be checked by eye:

```zymbol
局面 = 図::読図([
    ".OX..",
    "O.OX.",      // black plays 7 and captures the white stone at 8;
    ".OX..",      // white may not recapture at 8 — that is the ko
    ".....",
    "....."
])
```

---

## Zymbol primitives used

| Primitive | Use in 囲碁 |
|-----------|-------------|
| `>>\| { }` | TUI block — alternate screen, raw mode |
| `>>~ (r, c, BKS, fg, bg) > items` | Positioned output; the entire board, panel, and cursor |
| `>>!` | Clear screen (screen transitions) |
| `>>?` | Real terminal size — board availability and layout selection |
| `<<\| var` | Blocking key read (the game is turn-based, not real-time) |
| `fn(x<~)` | Output parameters — board mutation across module boundaries |
| `<# ./path => alias` | Module imports across three subdirectories |
| `#> { alias::fn => name }` | Re-export — the API translation layers |
| Module state | Language selection, prisoner counts, position history |
| `??` match | String tables, result phrasing, pattern classification |

---

## Language findings

Bugs, gaps, and ideas found while building 囲碁 are documented in
[HALLAZGOS_ES.md](HALLAZGOS_ES.md) (Spanish), following the convention of
Serpiente and Hov veS.

| ID | Type | Description | State |
|----|------|-------------|-------|
| HLZ-001 | Gap | `CONST := -1` inside a module is E013 — a signed literal parses as an expression | API redesigned around it |
| HLZ-002 | Bug | An array index computed from function parameters fails analysis with "must be Int, got Float" | Workaround: `##!` cast in one place |
| HLZ-003 | Bug | `##.0 == 0` is `#0` while `##.0 >= 0` and `##.0 <= 0` are both `#1` | Open |
| HLZ-004 | Bug (LSP) | The documented dot convention for subfolder modules is flagged E001 by the language server, though the interpreter runs it | Open |
| HLZ-005 | Gap | `<# ./../x` does not parse; `<# ../x` is required, and the error does not say so | Documented |
| IDEA-001 | Idea | No primitive measures display width; `0d\|c\|` string-parsing is the only Char→Int route | Proposed |

**Seven of the nine are now fixed in the interpreter**, each with a regression
test, and the parity suite runs them in both engines so they cannot diverge
again unnoticed. See the interpreter CHANGELOG for v0.0.8.

HLZ-003 is the sharp one: both values print identically, so a failing assertion
reads `expected 0, got 0`. Go scores are half-integers because of komi, which
puts every score on the Float side of that divide.

The double-width problem that bit Serpiente as
[BUG-004](https://github.com/zymbol-lang/zySerpiente) — a two-column emoji stored
at a single coordinate — is answered here structurally rather than by special
case: **every board cell is two columns wide in every theme**, so a stone fills
its cell exactly and the grid arithmetic has no seams. `試験/文字試験.zy` asserts
it directly, checking that a board row measures the same in all three themes.

### What did not fail

These were the declared risks in [DESIGN.md](DESIGN.md), and the engine cleared
all four:

| Risk | Measured |
|------|----------|
| Flood-fill recursion depth | A 360-stone chain on 19 × 19 traverses fine in the tree-walker |
| Full legality scan cost | 287 points evaluated in 0.38 s total, board copy included per point |
| Output parameters across module boundaries | `局面<~` mutates correctly through modules, recursion and nested calls |
| Module state for the active locale | Persists per file path; no module needs a language parameter |
