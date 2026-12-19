#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Officina del Romanzo · server locale
di Baucettiii · https://github.com/Baucettiii/Officina_del_romanzo · licenza CC BY 4.0

Avvio: doppio clic su avvia_officina.bat (oppure: python officina_server.py).
Il server:
  - risponde solo a questo computer (127.0.0.1), mai alla rete;
  - legge e scrive solo dentro la cartella "libri" accanto a questo file;
  - non si collega a internet;
  - usa solo la libreria standard di Python; git, se installato, per lo storico.
Per chiuderlo chiudi questa finestra (o Ctrl+C).
"""
import datetime, http.server, json, os, re, shutil, socket, subprocess, sys, threading, time, urllib.parse, urllib.request, webbrowser

VERSIONE_SERVER = "2"
PORTA = int(os.environ.get("OFFICINA_PORTA", "8765"))
BASE = os.path.dirname(os.path.abspath(__file__))
LIBRI = os.path.join(BASE, "libri")
PAGINE = ("officina-romanzo.html", "index.html")
OGNI_QUANTO_STORICO = 10 * 60  # secondi tra un salvataggio automatico dello storico e l'altro
RX_ID = re.compile(r"\((s_[A-Za-z0-9]+)\)\.md$")
RISERVATI = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}
LOCK = threading.RLock()
GIT = shutil.which("git")
NO_WIN = 0x08000000 if os.name == "nt" else 0

try:
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass


def ora():
    return datetime.datetime.now().strftime("%d/%m/%Y %H:%M")


def nome_sicuro(s, vuoto="Senza titolo"):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', " ", str(s or "")).strip().strip(".").strip()
    s = re.sub(r"\s+", " ", s)[:80].strip()
    if not s:
        s = vuoto
    if s.split(".")[0].upper() in RISERVATI:
        s = "_" + s
    return s


def dentro(radice, percorso):
    r, p = os.path.realpath(radice), os.path.realpath(percorso)
    return os.path.commonpath([r, p]) == r


def cartella_libro(c):
    if not c or c != nome_sicuro(c, ""):
        raise Errore(400, "Nome della cartella non valido.")
    p = os.path.join(LIBRI, c)
    if not dentro(LIBRI, p) or not os.path.isdir(p):
        raise Errore(404, "Libro non trovato: " + c)
    return p


def file_libro(p):
    c = os.path.basename(p)
    f = os.path.join(p, c + ".json")
    if os.path.isfile(f):
        return f
    for n in sorted(os.listdir(p)):
        if n.lower().endswith(".json"):
            return os.path.join(p, n)
    return f


def scrivi_atomico(percorso, testo):
    tmp = percorso + ".~tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        fh.write(testo)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, percorso)


def mtime(percorso):
    return int(os.stat(percorso).st_mtime_ns // 1_000_000)


def parole(testo):
    return len(re.findall(r"\S+", testo))


def leggi(percorso):
    with open(percorso, "r", encoding="utf-8-sig", newline="") as fh:
        return fh.read()


class Errore(Exception):
    def __init__(self, codice, messaggio, extra=None):
        super().__init__(messaggio)
        self.codice, self.messaggio, self.extra = codice, messaggio, extra or {}


# ---------- manoscritto ----------
def man(p, cestino=False):
    d = os.path.join(p, "manoscritto", "_cestino") if cestino else os.path.join(p, "manoscritto")
    os.makedirs(d, exist_ok=True)
    return d


def trova(p, sid, cestino=False):
    d = man(p, cestino)
    for n in os.listdir(d):
        m = RX_ID.search(n)
        if m and m.group(1) == sid and os.path.isfile(os.path.join(d, n)):
            return os.path.join(d, n)
    return None


def elenco_testi(p):
    d, out = man(p), []
    for n in sorted(os.listdir(d)):
        f = os.path.join(d, n)
        if not n.lower().endswith(".md") or not os.path.isfile(f):
            continue
        m = RX_ID.search(n)
        try:
            t = leggi(f)
        except Exception:
            t = ""
        out.append({"id": m.group(1) if m else None, "file": n, "mtime": mtime(f), "parole": parole(t)})
    return out


def nome_testo(titolo, sid):
    return nome_sicuro(titolo, "Scena") + " (" + sid + ").md"


def rinomina(p, sid, titolo):
    f = trova(p, sid)
    if not f:
        return None
    nuovo = os.path.join(os.path.dirname(f), nome_testo(titolo, sid))
    if os.path.normcase(f) != os.path.normcase(nuovo):
        if os.path.exists(nuovo):
            raise Errore(409, "Esiste già un file con quel nome.")
        os.replace(f, nuovo)
    elif f != nuovo:  # solo maiuscole/minuscole diverse (Windows)
        tmp = f + ".~ren"
        os.replace(f, tmp)
        os.replace(tmp, nuovo)
    return nuovo


# ---------- storico (git) ----------
def git(p, *args):
    r = subprocess.run([GIT, "-c", "core.quotepath=false", *args], cwd=p, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", creationflags=NO_WIN)
    return r.returncode, r.stdout, r.stderr


def prepara_storico(p):
    if not GIT:
        return False
    if not os.path.isdir(os.path.join(p, ".git")):
        git(p, "init", "-q")
        git(p, "config", "user.name", "Officina del Romanzo")
        git(p, "config", "user.email", "officina@localhost")
        gi = os.path.join(p, ".gitignore")
        if not os.path.exists(gi):
            scrivi_atomico(gi, "backup/\n.obsidian/\n*.~tmp\n*.~ren\n")
    return True


def salva_storico(p, messaggio):
    if not prepara_storico(p):
        return False
    with LOCK:
        git(p, "add", "-A")
        rc, _, _ = git(p, "diff", "--cached", "--quiet")
        if rc == 0:
            return False
        rc, _, err = git(p, "commit", "-q", "-m", messaggio)
        return rc == 0


def rel(p, f):
    return os.path.relpath(f, p).replace(os.sep, "/")


def storico_testo(p, sid):
    if not prepara_storico(p):
        return []
    f = trova(p, sid) or trova(p, sid, True)
    if not f:
        return []
    rc, out, _ = git(p, "log", "--follow", "-n", "60", "--format=@@%H|%cI|%s", "--name-only", "--", rel(p, f))
    voci, cur = [], None
    for riga in out.splitlines():
        if riga.startswith("@@"):
            h, data, msg = riga[2:].split("|", 2)
            cur = {"hash": h, "data": data, "messaggio": msg, "file": None}
            voci.append(cur)
        elif riga.strip() and cur and not cur["file"]:
            cur["file"] = riga.strip()
    return [v for v in voci if v["file"]]


def versione_testo(p, sid, h):
    if not re.fullmatch(r"[0-9a-f]{7,40}", h or ""):
        raise Errore(400, "Versione non valida.")
    for v in storico_testo(p, sid):
        if v["hash"] == h:
            rc, out, err = git(p, "show", h + ":" + v["file"])
            if rc != 0:
                raise Errore(404, "Versione non leggibile.")
            return out
    raise Errore(404, "Versione non trovata.")


def storico_periodico():
    while True:
        time.sleep(OGNI_QUANTO_STORICO)
        salva_tutti("Salvataggio automatico " + ora())


def salva_tutti(msg):
    if not GIT or not os.path.isdir(LIBRI):
        return
    for c in sorted(os.listdir(LIBRI)):
        p = os.path.join(LIBRI, c)
        if os.path.isdir(p):
            try:
                salva_storico(p, msg)
            except Exception as e:
                print("Storico non salvato per", c, ":", e)


# ---------- HTTP ----------
class Gestore(http.server.BaseHTTPRequestHandler):
    server_version = "Officina/" + VERSIONE_SERVER
    sys_version = ""

    def log_message(self, fmt, *args):
        pass

    def host_ok(self):
        h = (self.headers.get("Host") or "").lower()
        return h in (f"127.0.0.1:{PORTA}", f"localhost:{PORTA}")

    def api_ok(self):
        if self.headers.get("X-Officina") != "1":
            return False
        o = self.headers.get("Origin")
        return o in (None, f"http://127.0.0.1:{PORTA}", f"http://localhost:{PORTA}")

    def invia(self, codice, corpo, tipo="application/json; charset=utf-8"):
        b = corpo if isinstance(corpo, bytes) else json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(b)

    def corpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 64 * 1024 * 1024:
            raise Errore(413, "Dati troppo grandi.")
        return self.rfile.read(n).decode("utf-8") if n else ""

    def do_OPTIONS(self):
        self.send_response(403)
        self.end_headers()

    def do_GET(self):
        self.gestisci("GET")

    def do_PUT(self):
        self.gestisci("PUT")

    def do_POST(self):
        self.gestisci("POST")

    def gestisci(self, metodo):
        try:
            if not self.host_ok():
                raise Errore(403, "Accesso non consentito.")
            u = urllib.parse.urlparse(self.path)
            q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
            if metodo == "GET" and u.path in ("/", "/index.html", "/officina-romanzo.html"):
                for n in PAGINE:
                    f = os.path.join(BASE, n)
                    if os.path.isfile(f):
                        with open(f, "rb") as fh:
                            return self.invia(200, fh.read(), "text/html; charset=utf-8")
                raise Errore(404, "Manca officina-romanzo.html accanto al server.")
            if not u.path.startswith("/api/"):
                raise Errore(404, "Non trovato.")
            if not self.api_ok():
                raise Errore(403, "Richiesta non consentita.")
            with LOCK:
                return self.invia(200, self.api(metodo, u.path[5:], q))
        except Errore as e:
            self.invia(e.codice, {"errore": e.messaggio, **e.extra})
        except Exception as e:
            self.invia(500, {"errore": "Errore del server: " + str(e)})

    def api(self, metodo, via, q):
        os.makedirs(LIBRI, exist_ok=True)
        if via == "info" and metodo == "GET":
            libri = []
            for c in sorted(os.listdir(LIBRI), key=str.lower):
                p = os.path.join(LIBRI, c)
                if not os.path.isdir(p) or c.startswith("."):
                    continue
                f, titolo = file_libro(p), ""
                if os.path.isfile(f):
                    try:
                        titolo = (json.loads(leggi(f)).get("progetto") or {}).get("titolo") or ""
                    except Exception:
                        titolo = ""
                libri.append({"cartella": c, "titolo": titolo, "mtime": mtime(f) if os.path.isfile(f) else 0})
            return {"app": "officina", "versione": VERSIONE_SERVER, "git": bool(GIT), "libri": libri}

        if via == "libri" and metodo == "POST":
            d = json.loads(self.corpo() or "{}")
            c = nome_sicuro(d.get("nome"), "")
            if not c:
                raise Errore(400, "Scrivi un nome per il libro.")
            p = os.path.join(LIBRI, c)
            if os.path.exists(p):
                raise Errore(409, "Esiste già un libro con questo nome: " + c)
            os.makedirs(os.path.join(p, "manoscritto"))
            prepara_storico(p)
            return {"cartella": c}

        p = cartella_libro(q.get("c"))
        if via == "libro":
            f = file_libro(p)
            if metodo == "GET":
                if not os.path.isfile(f):
                    return {"dati": None, "mtime": 0}
                return {"dati": leggi(f), "mtime": mtime(f)}
            if metodo == "PUT":
                t = self.corpo()
                try:
                    d = json.loads(t)
                except Exception:
                    raise Errore(400, "Dati del libro non validi.")
                if not isinstance(d, dict) or d.get("formato") != "officina-romanzo":
                    raise Errore(400, "Non è un libro dell'Officina del Romanzo.")
                scrivi_atomico(f, t)
                return {"mtime": mtime(f)}

        if via == "testi" and metodo == "GET":
            f = file_libro(p)
            return {"testi": elenco_testi(p), "libro_mtime": mtime(f) if os.path.isfile(f) else 0}

        if via == "manoscritto" and metodo == "GET":
            out = []
            for d in (man(p), man(p, True)):
                for n in sorted(os.listdir(d)):
                    f = os.path.join(d, n)
                    m = RX_ID.search(n)
                    if m and os.path.isfile(f) and not any(x["id"] == m.group(1) for x in out):
                        out.append({"id": m.group(1), "testo": leggi(f)})
            return {"testi": out}

        if via == "testo":
            sid = q.get("id") or ""
            if not re.fullmatch(r"s_[A-Za-z0-9]+", sid):
                raise Errore(400, "Scena non valida.")
            if metodo == "GET":
                f = trova(p, sid)
                if not f:
                    return {"testo": "", "mtime": 0, "file": None}
                return {"testo": leggi(f), "mtime": mtime(f), "file": os.path.basename(f)}
            if metodo == "PUT":
                d = json.loads(self.corpo() or "{}")
                testo, titolo, base = str(d.get("testo") or ""), d.get("titolo") or "", int(d.get("base") or 0)
                f = trova(p, sid)
                if f and base and mtime(f) > base and not d.get("forza"):
                    raise Errore(409, "Il file è stato modificato fuori dal programma.",
                                 {"testo": leggi(f), "mtime": mtime(f)})
                f = rinomina(p, sid, titolo) if f else os.path.join(man(p), nome_testo(titolo, sid))
                scrivi_atomico(f, testo)
                return {"mtime": mtime(f), "file": os.path.basename(f), "parole": parole(testo)}
            if metodo == "POST":
                azione = q.get("azione")
                if azione == "rinomina":
                    d = json.loads(self.corpo() or "{}")
                    f = rinomina(p, sid, d.get("titolo") or "")
                    return {"file": os.path.basename(f) if f else None}
                if azione == "cestino":
                    f = trova(p, sid)
                    if not f:
                        return {"spostato": False}
                    dest = os.path.join(man(p, True), os.path.basename(f))
                    if os.path.exists(dest):
                        os.replace(dest, dest[:-3] + " " + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".old.md")
                    os.replace(f, dest)
                    return {"spostato": True}
                if azione == "ripristina":
                    f = trova(p, sid, True)
                    if not f:
                        return {"ripristinato": False}
                    if trova(p, sid):
                        raise Errore(409, "Il testo di questa scena esiste già nel manoscritto.")
                    os.replace(f, os.path.join(man(p), os.path.basename(f)))
                    return {"ripristinato": True}
                raise Errore(400, "Azione non valida.")

        if via == "storico":
            if metodo == "GET" and q.get("id"):
                if q.get("hash"):
                    return {"testo": versione_testo(p, q["id"], q["hash"])}
                return {"versioni": storico_testo(p, q["id"]), "git": bool(GIT)}
            if metodo == "POST":
                d = json.loads(self.corpo() or "{}")
                nota = str(d.get("nota") or "").strip()[:200]
                ok = salva_storico(p, (nota + " · " if nota else "") + "Versione salvata a mano " + ora())
                return {"salvato": ok, "git": bool(GIT)}
        raise Errore(404, "Richiesta sconosciuta.")


def main():
    url = f"http://127.0.0.1:{PORTA}/"
    print("Officina del Romanzo · server locale", VERSIONE_SERVER)
    print("Cartella:", BASE)
    if not any(os.path.isfile(os.path.join(BASE, n)) for n in PAGINE):
        print("ATTENZIONE: manca officina-romanzo.html accanto a questo file.")
    if not GIT:
        print("Git non trovato: lo storico delle versioni non è disponibile.")
    os.makedirs(LIBRI, exist_ok=True)
    try:
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), Gestore)
    except OSError:
        print(f"La porta {PORTA} è già occupata: probabilmente l'Officina è già aperta. Apro il browser.")
        webbrowser.open(url)
        return
    salva_tutti("Modifiche precedenti all'avvio " + ora())
    threading.Thread(target=storico_periodico, daemon=True).start()
    print("Aperto su", url, "· chiudi questa finestra per fermarlo.")
    if os.environ.get("OFFICINA_NO_BROWSER") != "1":
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        salva_tutti("Chiusura " + ora())
        print("Server fermato.")


if __name__ == "__main__":
    main()
