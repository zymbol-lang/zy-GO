#!/usr/bin/env python3
"""試験/通信対局試験.py — two real ends, one network.

    python3 試験/通信対局試験.py [zymbol]

Starts net.zy as host and as guest, on this machine's loopback, and checks that
both ends finish the same game with the same record, whichever engine of the
language each one runs in. Then it plays the guest itself, to ask for what has to
be refused. 試験/通信試験.zy checks the protocol without a network.

The binary is the argument, or ZYMBOL_BIN, or `zymbol` on the PATH.
Exit status: 0 everything held, 1 something did not.
"""
import http.client, json, os, pty, re, select, socket, subprocess, sys, tempfile, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZY = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ZYMBOL_BIN", "zymbol")
if "/" in ZY:               # the ends run from the project's own directory
    ZY = os.path.abspath(ZY)
fallos = 0


def ok(nombre, real, esperado):
    global fallos
    if real == esperado:
        print(f"  ok    {nombre}")
    else:
        fallos += 1
        print(f"  FAIL  {nombre}   expected {esperado!r}, got {real!r}")


def puerto():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def anfitrion(p, *mas, motor="--vm"):
    h = subprocess.Popen([ZY, "run", motor, "net.zy", "host", "--port", str(p), "--text", *mas],
                         cwd=RAIZ, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for _ in range(100):                    # until it listens
        try:
            socket.create_connection(("127.0.0.1", p), 1).close()
            break
        except OSError:
            time.sleep(.1)
    return h


def partida(m1, m2, lado, tmp):
    p = puerto()
    a, b = f"{tmp}/a", f"{tmp}/b"
    h = anfitrion(p, "--board", str(lado), "--name", "one", "--record", a, motor=m1)
    g = subprocess.run([ZY, "run", m2, "net.zy", "join", f"127.0.0.1:{p}", "--name", "two", "--text",
                        "--engine", "2", "--record", b], cwd=RAIZ, capture_output=True, text=True, timeout=100)
    try:
        sal, _ = h.communicate(timeout=30)
    except subprocess.TimeoutExpired:       # say what the guest did, or nobody can tell why
        h.kill()
        sal = h.communicate()[0]
        print(f"  the host is still there 30 s after the guest left with {g.returncode}\n--- host\n{sal}\n--- guest\n{g.stdout}{g.stderr}")
    titulo = f"{m1[2:]} against {m2[2:]}, {lado}x{lado}"
    ok(f"{titulo}: both leave with 0", (h.returncode, g.returncode), (0, 0))
    ok(f"{titulo}: the boards match", ("the two boards match" in sal, "the two boards match" in g.stdout), (True, True))
    ra, rb = open(a).read(), open(b).read()
    cuerpo = lambda r: r[r.index("---"):]   # the header says each end's own level
    ok(f"{titulo}: the same record", cuerpo(ra) == cuerpo(rb) and "\nresult " in ra, True)


def rechazos():
    p = puerto()
    h = anfitrion(p, "--colour", "white", "--name", "H")

    def pide(m, ruta, cuerpo=None, clave="k" * 20, crudo=None):
        c = http.client.HTTPConnection("127.0.0.1", p, timeout=30)
        c.request(m, ruta, crudo if crudo is not None else json.dumps(cuerpo) if cuerpo is not None else None,
                  {"X-Key": clave})
        r = c.getresponse()
        t = r.read().decode()
        c.close()
        v = json.loads(t)
        return r.status, v.get("error", v)

    entra = {"protocol": 1, "name": "\x1b[31mX\x07", "engine": "z"}
    sitio = {"protocol": 1, "name": "H", "engine": 3, "colour": 1, "board": 9, "komi": 6.5}
    ok("asking before sitting down", pide("GET", "/moves"), (403, "key"))
    ok("a short key", pide("POST", "/join", entra, "abc"), (400, "body"))
    ok("a body that is not JSON", pide("POST", "/join", crudo="[1,"), (400, "body"))
    ok("a body that is not text", pide("POST", "/join", crudo=b"\xff\xfe"), (400, "body"))
    ok("another protocol", pide("POST", "/join", {**entra, "protocol": 9}), (426, "protocol"))
    ok("the guest sits down", pide("POST", "/join", entra), (200, sitio))
    ok("and asks twice", pide("POST", "/join", entra), (200, sitio))
    ok("a third player", pide("POST", "/join", entra, "j" * 20), (409, "full"))
    ok("a third player moves", pide("POST", "/move", {"number": 1, "point": 1, "ms": 0}, "j" * 20), (403, "key"))
    ok("a point off the board", pide("POST", "/move", {"number": 1, "point": 82, "ms": 0}), (400, "move"))
    ok("a move out of order", pide("POST", "/move", {"number": 7, "point": 1, "ms": 0}), (409, "order"))
    ok("the first move", pide("POST", "/move", {"number": 1, "point": 41, "ms": 3}), (200, {"ok": 1}))
    ok("sent again: its answer was lost", pide("POST", "/move", {"number": 1, "point": 41, "ms": 3}), (200, {"ok": 1}))
    ok("sent again, changed", pide("POST", "/move", {"number": 1, "point": 42, "ms": 3}), (409, "order"))
    respuesta = pide("GET", "/moves?after=1")[1]["moves"]
    ok("the host answers with one move", len(respuesta), 1)
    ok("on an occupied point", pide("POST", "/move", {"number": 3, "point": 41, "ms": 0}), (409, "illegal"))
    ok("after what", pide("GET", "/moves?after=x"), (400, "after"))
    ok("nothing new yet", pide("GET", "/moves?after=2"), (200, {"moves": [], "resigned": 0}))
    ok("no such path", pide("GET", "/../etc"), (404, "path"))
    ok("the guest resigns", pide("POST", "/move", {"number": 0, "point": -1, "ms": 0}), (200, {"ok": 1}))
    estado, fin = pide("POST", "/end", {"moves": 2, "board": "0"})
    ok("the host shows its board", (estado, fin["moves"], fin["board"].count("0")), (200, 2, 79))
    sal, _ = h.communicate(timeout=30)
    ok("and says they differ", ("the two boards differ" in sal, "White wins by resignation" in sal, h.returncode), (True, True, 1))
    ok("no escape reached the terminal", "\x1b" in sal, False)


def abandono():
    """A guest that says goodbye in mid-game: the host answers and leaves too."""
    p = puerto()
    h = anfitrion(p, "--colour", "white")

    def pide(m, ruta, cuerpo):
        c = http.client.HTTPConnection("127.0.0.1", p, timeout=30)
        c.request(m, ruta, json.dumps(cuerpo), {"X-Key": "k" * 20})
        r = c.getresponse()
        t = json.loads(r.read())
        c.close()
        return r.status, t

    pide("POST", "/join", {"protocol": 1, "name": "g", "engine": 1})
    estado, fin = pide("POST", "/end", {"moves": 0, "board": "0" * 81})
    ok("a guest leaves in mid-game, and is answered", (estado, fin["moves"]), (200, 0))
    t = time.time()
    sal, _ = h.communicate(timeout=30)
    ok("and the host does not wait for it", (h.returncode, "connection was lost" in sal, time.time() - t < 10), (1, True, True))


def persona():
    """A person at the guest's end, through a real terminal."""
    import fcntl, struct, termios
    p = puerto()
    h = anfitrion(p, "--name", "H")
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(RAIZ)
        time.sleep(.3)
        os.execvp(ZY, [ZY, "run", "net.zy", "join", f"127.0.0.1:{p}", "--seat", "human"])
    fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
    visto = b""

    def lee(s):
        nonlocal visto
        fin = time.time() + s
        while time.time() < fin:
            if select.select([fd], [], [], .05)[0]:
                try:
                    visto += os.read(fd, 65536)
                except OSError:
                    return

    lee(2)
    for t in ("\x1b[A", "\r", "p", "q", "k"):
        os.write(fd, t.encode())
        lee(1.5)
    _, estado = os.waitpid(pid, 0)
    sal, _ = h.communicate(timeout=30)
    texto = visto.decode("utf-8", "replace")
    fuera = texto[texto.rindex("\x1b[?1049l"):]
    ok("a person plays, passes and resigns", (os.waitstatus_to_exitcode(estado), h.returncode), (0, 0))
    ok("the record holds the stone and the pass", bool(re.search(r"\n2 W [A-J]\d.*\n3 B .*\n4 W pass", fuera)), True)
    ok("both ends saw it", ("the two boards match" in fuera, "the two boards match" in sal), (True, True))


print("囲碁 — two real ends\n")
with tempfile.TemporaryDirectory() as tmp:
    partida("--vm", "--vm", 9, tmp)
    partida("--tw", "--vm", 9, tmp)
    partida("--vm", "--tw", 13, tmp)
print()
rechazos()
print()
abandono()
print()
persona()
print()
r = subprocess.run([ZY, "run", "net.zy", "host", "--board", "11"], cwd=RAIZ, capture_output=True, text=True)
ok("what makes no sense shows the usage", (r.returncode, r.stdout.startswith("usage:")), (1, True))
r = subprocess.run([ZY, "run", "net.zy", "host", "--seat", "human", "--text"], cwd=RAIZ, capture_output=True, text=True)
ok("a person needs the screen", (r.returncode, "screen" in r.stdout), (1, True))
print("\nPASS — two ends, one game" if fallos == 0 else f"\nFAIL — {fallos} case(s) failed")
sys.exit(1 if fallos else 0)
