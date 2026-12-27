# Erzeugt inhalte/mathe/k2-*.json (Mathe 2. Klasse, Zahlenraum bis 100). Eigene Aufgaben,
# Gliederung nach LehrplanPLUS Bayern Jgst. 1/2 (Inhaltsverzeichnis vom 2026-12-27).
# Übungslektionen haben einen doppelt so großen Vorrat; "draw" = so viele Aufgaben pro Durchgang.
import json, random, sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else "inhalte/mathe"
R = random.Random(2702)
M = "−"
ids = set()

def uid(i):
    return i  # Eindeutigkeit wird am Ende geprüft, doppelte Aufgaben fallen in gen() weg

def nopts(ans, lo, hi, k=3, steps=(-2, -1, 1, 2, 10, -10)):
    s = {ans}
    while len(s) < k:
        v = ans + R.choice(steps)
        if lo <= v <= hi: s.add(v)
    return [str(x) for x in s]

def ch(i, task, ans, options, **kw):
    t = {"kind": "choice", "id": uid(i), "task": task, "options": options, "answer": ans}
    t.update(kw); return t

def ty(i, task, prompt, ans, **kw):
    t = {"kind": "type", "id": uid(i), "task": task, "prompt": prompt, "answer": str(ans), "num": True}
    t.update(kw); return t

def photo(i, task, show=None):
    t = {"kind": "photo", "id": uid(i), "task": task, "say": task}
    if show: t["show"] = show
    return t

def lesson(title, icon, tasks=None, draw=None, **kw):
    l = {"title": title, "icon": icon}
    if tasks is not None:
        # doppelte Aufgaben (gleicher Text, gleiches Bild) entfernen
        seen, out = set(), []
        for t in tasks:
            k = (t.get("task"), t.get("prompt"), t.get("vis"), json.dumps(t.get("rows")), json.dumps(t.get("lines")), json.dumps(t.get("inner")))
            if k in seen: continue
            seen.add(k); out.append(t)
        l["tasks"] = out
        if draw and len(out) > draw: l["draw"] = draw
    l.update(kw); return l

def test(n=12): return lesson("Test", "⭐", test=True, count=n)

def unit(uid_, title, image, color, lessons):
    return {"id": uid_, "type": "schule", "title_de": title, "image": image, "color": color, "lessons": lessons}

def gen(n, f):
    """Ruft f(k) bis zu 6n-mal auf und sammelt n verschiedene Aufgaben (f liefert Aufgabe oder None)."""
    out, seen = [], set()
    k = 0
    while len(out) < n and k < 6 * n:
        t = f(k); k += 1
        if t is None: continue
        key = (t.get("task"), t.get("prompt"), t.get("vis"), json.dumps(t.get("rows")), json.dumps(t.get("lines")), json.dumps(t.get("inner")))
        if key in seen or t["id"] in ids: continue
        seen.add(key); ids.add(t["id"]); out.append(t)
    return out

units = []
N = 20  # Vorrat je Lektion
D = 10  # pro Durchgang

def no_carry_plus(a, b): return a % 10 + b % 10 < 10 and a + b <= 100
def no_carry_minus(a, b): return a % 10 >= b % 10 and a > b

# ---------------- 1. Fit aus Klasse 1 ----------------
L = []
def f(k):
    a = R.randint(2, 9); b = R.randint(11 - a, 9) if k % 2 == 0 else R.randint(1, 9)
    if k % 2 == 0: return ty(f"m2-wdh-p{a}-{b}", "Rechne.", f"{a} + {b} =", a + b)
    x = R.randint(11, 18); y = R.randint(x - 9, 9)
    return ty(f"m2-wdh-m{x}-{y}", "Rechne minus.", f"{x} {M} {y} =", x - y)
L.append(lesson("Plus und minus bis 20", "🔁", gen(N, f), D))
def f(k):
    a, b = R.randint(3, 9), R.randint(3, 9)
    if a + b > 20: return None
    if k % 2: return ty(f"m2-wdh-tausch-{a}-{b}", "Tauschaufgabe: Die Zahlen tauschen den Platz.", f"{a} + {b} = {a + b}\n{b} + {a} =", a + b)
    return ty(f"m2-wdh-umk-{a}-{b}", "Umkehraufgabe: Rechne zurück.", f"{a} + {b} = {a + b}\n{a + b} {M} {b} =", a)
L.append(lesson("Tausch- und Umkehraufgaben", "↔️", gen(N, f), D))
def f(k):
    s = R.randint(11, 20); a = R.randint(2, 9)
    if s - a > 9 or s - a < 1: return None
    return ty(f"m2-wdh-erg-{a}-{s}", "Welche Zahl fehlt?", f"{a} + ☐ = {s}", s - a)
L.append(lesson("Ergänzen bis 20", "❓", gen(N, f), D))
def f(k):
    n = R.randint(1, 10)
    if k % 2: return ty(f"m2-wdh-dop-{n}", "Verdopple.", f"{n} + {n} =", 2 * n)
    return ty(f"m2-wdh-hal-{n}", "Halbiere. Was ist die Hälfte?", f"Die Hälfte von {2 * n} ist", n)
L.append(lesson("Verdoppeln und halbieren", "✖️", gen(N, f), D))
L.append(test(12))
units.append(("k2-wdh20.json", unit("m2-wdh20", "Fit aus Klasse 1", "🔁", "#2a9d8f", L)))

# ---------------- 2. Zahlen bis 100 ----------------
L = []
def f(k):
    n = R.randint(11, 99)
    if k % 2 == 0: return ch(f"m2-z100-hze-{n}", "Welche Zahl ist das? Eine Stange ist ein Zehner, ein Würfel ist ein Einer.", str(n), list(dict.fromkeys([str(n), str(n % 10 * 10 + n // 10) if n % 10 and n % 11 else str(n + 1), str(n + 10 if n < 90 else n - 10)])), vis=f"hze:{n}", bigOptions=True)
    return ty(f"m2-z100-ze-{n}", "Wie viele Zehner und Einer? Schreib die Zahl.", f"{n // 10} Zehner und {n % 10} Einer =", n)
L.append(lesson("Zehner und Einer", "🧱", gen(N, f), D))
def f(k):
    n = R.randint(11, 99)
    if k % 2: return ty(f"m2-z100-zer-{n}", "Zerlege in Zehner und Einer.", f"{n} = {n // 10 * 10} + ☐", n % 10)
    return ty(f"m2-z100-zahlw-{n}", "Wie viele Zehner hat die Zahl?", f"{n} hat ☐ Zehner", n // 10)
L.append(lesson("Zahlen zerlegen", "✂️", gen(N, f), D))
def f(k):
    st = R.choice([1, 11, 21, 31, 41, 51, 61, 71]) + R.randint(0, 4)
    q = st + R.randint(0, 2) * 10 + R.randint(0, 4)
    if q == st: return None
    return ty(f"m2-z100-tafel-{st}-{q}", "Hundertertafel: Welche Zahl gehört in das gelbe Feld? Nach rechts: 1 mehr. Nach unten: 10 mehr.", "", q, vis=f"tafel:{st}:{q}")
L.append(lesson("Hundertertafel", "🔢", gen(N, f), D))
def f(k):
    if k % 2:
        q = R.choice(range(10, 100, 10)) if k % 4 == 1 else R.choice(range(5, 100, 5))
        return ch(f"m2-z100-strahl-{q}", "Zahlenstrahl: Auf welche Zahl zeigt der Pfeil?", str(q), nopts(q, 0, 100, steps=(-10, 10, -5, 5)), vis=f"strahl:0:100:{q}", bigOptions=True)
    a = R.choice(range(10, 90, 10)); q = a + R.randint(1, 19)
    if q > 100: return None
    return ch(f"m2-z100-strahl2-{a}-{q}", "Zahlenstrahl: Auf welche Zahl zeigt der Pfeil? Jeder kleine Strich ist 1.", str(q), nopts(q, a, a + 20, steps=(-1, 1, -2, 2)), vis=f"strahl:{a}:{a + 20}:{q}:1", bigOptions=True)
L.append(lesson("Zahlenstrahl", "📏", gen(N, f), D))
def f(k):
    n = R.randint(2, 98)
    if k % 3 == 0: return ty(f"m2-z100-nach-{n}", "Welche Zahl kommt danach?", "", n + 1, vis=f"zug:{n},?")
    if k % 3 == 1: return ty(f"m2-z100-vor-{n}", "Welche Zahl kommt davor?", "", n - 1, vis=f"zug:?,{n}")
    z = n // 10 * 10
    if z == n or z + 10 > 100: return None
    return ty(f"m2-z100-zn-{n}", "Zehnernachbarn: Welcher Zehner kommt nach der Zahl?", f"{z} < {n} < ☐", z + 10)
L.append(lesson("Nachbarzahlen", "🚂", gen(N, f), D))
def f(k):
    a = R.randint(10, 99); b = R.choice([a + R.randint(1, 9), a - R.randint(1, 9), a % 10 * 10 + a // 10, a]) if k % 5 else a
    if not 0 < b <= 100: return None
    ans = "<" if a < b else ">" if a > b else "="
    return ch(f"m2-z100-vgl-{a}-{b}", "Was passt? Kleiner, größer oder gleich?", ans, ["<", ">", "="], prompt=f"{a} ☐ {b}", keepOrder=True, bigOptions=True)
L.append(lesson("Vergleichen", "⚖️", gen(N, f), D))
def f(k):
    st = R.choice([2, 5, 10, -10, 3, 4]); a = R.randint(10, 60)
    if st < 0: a = R.randint(50, 99)
    seq = [a + st * i for i in range(5)]
    if max(seq) > 100 or min(seq) < 0: return None
    g = R.randint(2, 4); v = [str(x) for x in seq]; ans = seq[g]; v[g] = "?"
    return ty(f"m2-z100-folge-{a}-{st}-{g}", "Wie geht die Zahlenfolge weiter? Welche Zahl fehlt?", "", ans, vis="zug:" + ",".join(v))
L.append(lesson("Zahlenfolgen", "🔢", gen(N, f), D))
L.append(lesson("Ins Heft", "✏️", [photo("m2-z100-heft", "Schreib die Zahlen von 1 bis 100 als Hundertertafel in dein Heft: 10 Zahlen in jede Reihe.", ["1 2 3 … 10", "11 12 … 20", "…", "91 … 100"])]))
L.append(test(12))
units.append(("k2-zahlen100.json", unit("m2-zahlen100", "Zahlen bis 100", "💯", "#3b6fd8", L)))

# ---------------- 3. Rechnen bis 100 ohne Zehnerübergang ----------------
L = []
def f(k):
    a, b = R.randint(1, 9) * 10, R.randint(1, 9) * 10
    if k % 2 and a + b <= 100: return ty(f"m2-r100a-zz-{a}p{b}", "Rechne mit Zehnern. Die kleine Aufgabe hilft.", f"{a} + {b} =", a + b)
    if a > b: return ty(f"m2-r100a-zz-{a}m{b}", "Rechne mit Zehnern. Die kleine Aufgabe hilft.", f"{a} {M} {b} =", a - b)
    return None
L.append(lesson("Zehnerzahlen plus und minus", "🔟", gen(N, f), D))
def f(k):
    a = R.randint(11, 89); b = R.randint(1, 9)
    if k % 2 and no_carry_plus(a, b): return ty(f"m2-r100a-e-{a}p{b}", "Rechne. Nur die Einer ändern sich.", f"{a} + {b} =", a + b, **({"vis": f"hze:{a}"} if k % 4 == 1 else {}))
    if k % 2 == 0 and no_carry_minus(a, b): return ty(f"m2-r100a-e-{a}m{b}", "Rechne. Nur die Einer ändern sich.", f"{a} {M} {b} =", a - b)
    return None
L.append(lesson("Einer dazu und weg", "1️⃣", gen(N, f), D))
def f(k):
    a = R.randint(11, 89); b = R.randint(1, 8) * 10
    if k % 2 and a + b <= 99: return ty(f"m2-r100a-z-{a}p{b}", "Rechne. Nur die Zehner ändern sich.", f"{a} + {b} =", a + b)
    if k % 2 == 0 and a > b: return ty(f"m2-r100a-z-{a}m{b}", "Rechne. Nur die Zehner ändern sich.", f"{a} {M} {b} =", a - b)
    return None
L.append(lesson("Zehner dazu und weg", "🔟", gen(N, f), D))
def f(k):
    a = R.randint(11, 79); b = R.randint(11, 59)
    if k % 2 and no_carry_plus(a, b): return ty(f"m2-r100a-zw-{a}p{b}", "Rechne: erst die Zehner, dann die Einer.", f"{a} + {b} =", a + b)
    if k % 2 == 0 and no_carry_minus(a, b) and a - b > 0: return ty(f"m2-r100a-zw-{a}m{b}", "Rechne: erst die Zehner, dann die Einer.", f"{a} {M} {b} =", a - b)
    return None
L.append(lesson("Zweistellig plus und minus", "➕", gen(N, f), D))
def f(k):
    a = R.randint(21, 79); b = R.randint(11, 19)
    if not no_carry_plus(a, b): return None
    return {"kind": "felder", "id": uid(f"m2-r100a-sch-{a}p{b}"), "task": "Rechne in Schritten: zuerst die Zehner, dann die Einer.", "lines": [f"{a} + {b}", f"{a} + {b // 10 * 10} = [{a + b // 10 * 10}]", f"[{a + b // 10 * 10}] + {b % 10} = [{a + b}]"], "prompt": f"{a} + {b}", "answer": f"{a} + {b} = {a + b}"}
L.append(lesson("Schritt für Schritt", "👣", gen(N, f), D))
L.append(lesson("Gemischt", "🔁", pick="m2-r100a-", count=12))
L.append(test(12))
units.append(("k2-rechnen100a.json", unit("m2-rechnen100a", "Rechnen bis 100 ohne Zehnerübergang", "➕", "#2f8fb0", L)))

# ---------------- 4. Rechnen bis 100 mit Zehnerübergang ----------------
L = []
def f(k):
    a = R.randint(11, 89); z = (a // 10 + 1) * 10
    return ty(f"m2-r100b-voll-{a}", "Ergänze bis zum nächsten Zehner.", f"{a} + ☐ = {z}", z - a)
L.append(lesson("Bis zum Zehner", "🎯", gen(N, f), D))
def f(k):
    a = R.randint(12, 88); b = R.randint(2, 9)
    if a % 10 + b < 10 or a + b > 100: return None
    if k % 2: return ty(f"m2-r100b-e-{a}p{b}", "Rechne über den Zehner.", f"{a} + {b} =", a + b)
    r = 10 - a % 10
    return {"kind": "felder", "id": uid(f"m2-r100b-ef-{a}p{b}"), "task": "Rechne in zwei Schritten: erst bis zum Zehner, dann weiter.", "lines": [f"{a} + {b}", f"{a} + [{r}] = [{a + r}]", f"[{a + r}] + [{b - r}] = [{a + b}]"], "prompt": f"{a} + {b}", "answer": f"{a} + {b} = {a + b}"}
L.append(lesson("Plus über den Zehner", "🚀", gen(N, f), D))
def f(k):
    a = R.randint(21, 98); b = R.randint(2, 9)
    if a % 10 >= b: return None
    if k % 2: return ty(f"m2-r100b-e-{a}m{b}", "Rechne über den Zehner.", f"{a} {M} {b} =", a - b)
    r = a % 10
    if r == 0: return None
    return {"kind": "felder", "id": uid(f"m2-r100b-ef-{a}m{b}"), "task": "Rechne in zwei Schritten: erst zurück zum Zehner, dann weiter.", "lines": [f"{a} {M} {b}", f"{a} {M} [{r}] = [{a - r}]", f"[{a - r}] {M} [{b - r}] = [{a - b}]"], "prompt": f"{a} {M} {b}", "answer": f"{a} {M} {b} = {a - b}"}
L.append(lesson("Minus über den Zehner", "🛝", gen(N, f), D))
def f(k):
    a = R.randint(15, 69); b = R.randint(12, 39)
    if a % 10 + b % 10 < 10 or a + b > 100: return None
    if k % 2: return ty(f"m2-r100b-zw-{a}p{b}", "Rechne. Zuerst die Zehner, dann die Einer.", f"{a} + {b} =", a + b)
    return {"kind": "felder", "id": uid(f"m2-r100b-zwf-{a}p{b}"), "task": "Rechne in Schritten: zuerst die Zehner, dann die Einer.", "lines": [f"{a} + {b}", f"{a} + {b // 10 * 10} = [{a + b // 10 * 10}]", f"[{a + b // 10 * 10}] + {b % 10} = [{a + b}]"], "prompt": f"{a} + {b}", "answer": f"{a} + {b} = {a + b}"}
L.append(lesson("Zweistellig plus", "➕", gen(N, f), D))
def f(k):
    a = R.randint(31, 99); b = R.randint(12, a - 10)
    if a % 10 >= b % 10: return None
    if k % 2: return ty(f"m2-r100b-zw-{a}m{b}", "Rechne. Zuerst die Zehner, dann die Einer.", f"{a} {M} {b} =", a - b)
    return {"kind": "felder", "id": uid(f"m2-r100b-zwf-{a}m{b}"), "task": "Rechne in Schritten: zuerst die Zehner weg, dann die Einer.", "lines": [f"{a} {M} {b}", f"{a} {M} {b // 10 * 10} = [{a - b // 10 * 10}]", f"[{a - b // 10 * 10}] {M} {b % 10} = [{a - b}]"], "prompt": f"{a} {M} {b}", "answer": f"{a} {M} {b} = {a - b}"}
L.append(lesson("Zweistellig minus", "➖", gen(N, f), D))
def f(k):
    a = R.randint(11, 89); s = R.choice(range(a // 10 * 10 + 20, 101, 10)) if a < 80 else 100
    if s - a <= 0: return None
    return ty(f"m2-r100b-erg-{a}-{s}", "Welche Zahl fehlt?", f"{a} + ☐ = {s}", s - a)
L.append(lesson("Ergänzen bis 100", "❓", gen(N, f), D))
L.append(lesson("Gemischt", "🔁", pick="m2-r100b-", count=12))
L.append(lesson("Ins Heft", "✏️", [photo("m2-r100b-heft", "Rechne im Heft mit Rechenweg: 37 + 25, 48 + 36, 63 − 27, 82 − 45.", ["37 + 25", "48 + 36", "63 − 27", "82 − 45"])]))
L.append(test(14))
units.append(("k2-rechnen100b.json", unit("m2-rechnen100b", "Rechnen bis 100 mit Zehnerübergang", "🚀", "#e5484d", L)))

# ---------------- 5. Verdoppeln und Halbieren ----------------
L = []
def f(k):
    n = R.choice(list(range(1, 11)) + [15, 20, 25, 30, 40, 50, 11, 12, 13, 14, 21, 22, 23, 24, 31, 32, 33, 41, 42, 43, 44])
    return ty(f"m2-dh-dop-{n}", "Verdopple die Zahl.", f"Das Doppelte von {n} ist", 2 * n)
L.append(lesson("Verdoppeln", "✖️", gen(N, f), D))
def f(k):
    n = R.choice([2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 30, 40, 50, 60, 80, 100, 22, 24, 26, 28, 42, 44, 46, 48, 64, 66, 86, 88])
    return ty(f"m2-dh-hal-{n}", "Halbiere die Zahl.", f"Die Hälfte von {n} ist", n // 2)
L.append(lesson("Halbieren", "➗", gen(N, f), D))
def f(k):
    n = R.randint(1, 20)
    if k % 2: return ch(f"m2-dh-gu-{n}", "Gerade oder ungerade?", "gerade" if n % 2 == 0 else "ungerade", ["gerade", "ungerade"], prompt=str(n), showText=True, keepOrder=True, vis=f"feld:{n}" if n <= 10 else f"zf:{n}")
    m_ = R.randint(21, 99)
    return ch(f"m2-dh-gu-{m_}", "Gerade oder ungerade? Schau auf die Einer.", "gerade" if m_ % 2 == 0 else "ungerade", ["gerade", "ungerade"], prompt=str(m_), showText=True, keepOrder=True, bigOptions=True)
L.append(lesson("Gerade und ungerade", "⚪", gen(N, f), D))
L.append(test(10))
units.append(("k2-verdoppeln.json", unit("m2-verdoppeln", "Verdoppeln und Halbieren", "✖️", "#7b3fe4", L)))

# ---------------- 6. Malnehmen verstehen ----------------
L = []
E = ["🍎", "⭐", "🐟", "🍓", "🎈", "🍪"]
def f(k):
    a, b = R.randint(2, 5), R.randint(2, 5)
    e = E[k % len(E)]
    return ch(f"m2-mal-bild-{a}-{b}-{e}", f"Wie viele sind es? {a} Reihen mit je {b}.", str(a * b), nopts(a * b, 1, 30, steps=(-2, -1, 1, 2, b, -b)), vis="menge:" + "+".join([f"{e}*{b}"] * 2) if a == 2 else f"flaeche:{b}x{a}", prompt=f"{a} · {b}", bigOptions=True)
L.append(lesson("Gleich viele zählen", "🍎", gen(N, f), D))
def f(k):
    a, b = R.randint(2, 6), R.randint(2, 9)
    if k % 2: return ty(f"m2-mal-plus-{a}-{b}", "Schreib als Malaufgabe und rechne.", " + ".join([str(b)] * a) + f" = {a} · {b} =", a * b)
    opts = [f"{a} · {b}", f"{a} + {b}", f"{b} · {b}" if a != b else f"{a + 1} · {b}"]
    return ch(f"m2-mal-pa-{a}-{b}", "Welche Malaufgabe passt?", f"{a} · {b}", opts, prompt=" + ".join([str(b)] * a), bigOptions=True)
L.append(lesson("Plus wird mal", "🔁", gen(N, f), D))
def f(k):
    a, b = R.randint(2, 6), R.randint(2, 6)
    if a == b: return None
    return ch(f"m2-mal-feld-{a}-{b}", "Welche Malaufgabe zeigt das Feld? Zähle Reihen und Spalten.", f"{b} · {a}", [f"{b} · {a}", f"{a} + {b}", f"{b} · {a + 1}"], vis=f"flaeche:{a}x{b}", prompt=f"Feld {a} x {b}", bigOptions=True)
L.append(lesson("Punktefelder", "🟦", gen(N, f), D))
def f(k):
    a, b = R.randint(2, 9), R.randint(2, 9)
    if a == b: return None
    return ty(f"m2-mal-tausch-{a}-{b}", "Tauschaufgabe: gleiches Ergebnis!", f"{a} · {b} = {a * b}\n{b} · {a} =", a * b)
L.append(lesson("Tauschaufgaben", "↔️", gen(N, f), D))
L.append(test(10))
units.append(("k2-mal.json", unit("m2-mal", "Malnehmen verstehen", "✖️", "#c2417a", L)))

# ---------------- 7. Einmaleins Teil 1: Kernaufgaben ----------------
def reihe_lessons(prefix, nums, title):
    out = []
    for r in nums:
        def f(k, r=r):
            a = R.randint(0, 10)
            if k % 3 == 2: return ty(f"{prefix}-{r}-luecke-{a}", "Welche Zahl fehlt?", f"☐ · {r} = {a * r}", a) if a else None
            return ty(f"{prefix}-{r}-{a}", "Rechne.", f"{a} · {r} =" if k % 2 else f"{r} · {a} =", a * r)
        out.append(lesson(f"{r}er-Reihe", f"{r}️⃣" if r < 10 else "🔟", gen(N, f), D))
    return out
L = reihe_lessons("m2-1x1a", [2, 10, 5], "")
def f(k):
    a = R.randint(1, 10)
    return ty(f"m2-1x1a-eins-{a}", "Rechne. Mal 1 bleibt gleich.", f"1 · {a} =" if k % 2 else f"{a} · 1 =", a)
L.insert(0, lesson("1er-Reihe", "1️⃣", gen(N, f), D))
def f(k):
    r = R.choice([2, 5, 10]); a = R.randint(1, 10)
    return ch(f"m2-1x1a-reihe-{r}-{a}", f"Gehört die Zahl zur {r}er-Reihe?", "✅" if True else "❌", ["✅", "❌"], prompt=str(r * a), picOptions=True, keepOrder=True) if k % 2 else ch(f"m2-1x1a-reiheN-{r}-{a}", f"Gehört die Zahl zur {r}er-Reihe?", "❌", ["✅", "❌"], prompt=str(r * a + 1), picOptions=True, keepOrder=True) if (r * a + 1) % r else None
L.append(lesson("Welche Reihe?", "🤔", gen(N, f), D))
L.append(lesson("Gemischt", "🔁", pick="m2-1x1a-", count=12))
L.append(lesson("Ins Heft", "✏️", [photo("m2-1x1a-heft", "Schreib die 2er-, 5er- und 10er-Reihe in dein Heft: 1 · 2 = 2 bis 10 · 2 = 20.", ["1 · 2 = 2", "2 · 2 = 4", "…", "10 · 10 = 100"])]))
L.append(test(14))
units.append(("k2-1x1-kern.json", unit("m2-1x1-kern", "Einmaleins: 1, 2, 5, 10", "✖️", "#f2a33a", L)))

# ---------------- 8. Einmaleins Teil 2 ----------------
L = reihe_lessons("m2-1x1b", [3, 4, 6, 7, 8, 9], "")
def f(k):
    a = R.randint(1, 10)
    return ty(f"m2-1x1b-q-{a}", "Quadratzahl: Die Zahl mal sich selbst.", f"{a} · {a} =", a * a)
L.append(lesson("Quadratzahlen", "🟪", gen(10, f), None))
def f(k):
    r = R.choice([3, 4, 6, 7, 8, 9]); a = R.randint(3, 9)
    return {"kind": "felder", "id": uid(f"m2-1x1b-kern-{r}-{a}"), "task": "Kernaufgaben helfen: Rechne erst die leichte Aufgabe.", "lines": [f"5 · {r} = [{5 * r}]", f"{a} · {r} = [{a * r}]"] if a in (4, 6) else [f"10 · {r} = [{10 * r}]", f"{a} · {r} = [{a * r}]"] if a == 9 else [f"2 · {r} = [{2 * r}]", f"{a} · {r} = [{a * r}]"] if a == 3 else [f"5 · {r} = [{5 * r}]", f"{a} · {r} = [{a * r}]"], "prompt": f"{a} · {r}", "answer": f"{a} · {r} = {a * r}"}
L.append(lesson("Mit Kernaufgaben rechnen", "🧠", gen(N, f), D))
L.append(lesson("Gemischt", "🔁", pick="m2-1x1b-", count=14))
L.append(test(15))
units.append(("k2-1x1-reihen.json", unit("m2-1x1-reihen", "Einmaleins: alle Reihen", "🧮", "#5b3fa6", L)))

# ---------------- 9. Teilen verstehen ----------------
L = []
def f(k):
    g = R.randint(2, 5); n = g * R.randint(2, 5)
    return ch(f"m2-teil-pack-{n}-{g}", f"Aufteilen: {n} Kekse kommen in Tüten zu je {g}. Wie viele Tüten sind es?", str(n // g), nopts(n // g, 1, 12, steps=(-1, 1, 2)), vis=f"pack:{n}:{g}", prompt=f"{n} : {g}", bigOptions=True)
L.append(lesson("Aufteilen", "📦", gen(N, f), D))
def f(k):
    kids = R.randint(2, 5); each = R.randint(2, 5); n = kids * each
    return ch(f"m2-teil-vert-{n}-{kids}", f"Verteilen: {n} Äpfel werden gerecht an {kids} Kinder verteilt. Wie viele bekommt jedes Kind?", str(each), nopts(each, 1, 12, steps=(-1, 1, 2)), vis=f"menge:🍎*{n}", prompt=f"{n} : {kids}", bigOptions=True)
L.append(lesson("Verteilen", "🍎", gen(N, f), D))
def f(k):
    r = R.choice([2, 5, 10, 3, 4]); a = R.randint(1, 10)
    return ty(f"m2-teil-{a * r}d{r}", "Rechne geteilt. Denk an die Malaufgabe.", f"{a} · {r} = {a * r}\n{a * r} : {r} =", a) if k % 2 else ty(f"m2-teil-o-{a * r}d{r}", "Rechne geteilt.", f"{a * r} : {r} =", a)
L.append(lesson("Geteilt rechnen", "➗", gen(N, f), D))
L.append(test(10))
units.append(("k2-teilen.json", unit("m2-teilen", "Teilen verstehen", "➗", "#2a9d8f", L)))

# ---------------- 10. Geld bis 100 € ----------------
L = []
def f(k):
    items = sorted(R.sample([50, 20, 20, 10, 10, 5, 5, 2, 2, 1, 1], R.randint(2, 5)), reverse=True)
    if sum(items) > 100: return None
    return ty(f"m2-geld-z-{'-'.join(map(str, items))}", "Wie viel Euro sind das zusammen?", "", sum(items), vis="geld:" + ",".join(map(str, items)))
L.append(lesson("Geld zählen", "💶", gen(N, f), D))
def f(k):
    items = sorted(R.sample([0.5, 0.5, 0.2, 0.2, 0.1, 0.1, 0.05, 0.02, 0.01], R.randint(2, 4)), reverse=True)
    c = round(sum(items) * 100)
    return ty(f"m2-geld-ct-{c}-{len(items)}", "Wie viel Cent sind das zusammen?", "", c, vis="geld:" + ",".join(str(x) for x in items))
L.append(lesson("Cent zählen", "🪙", gen(N, f), D))
def f(k):
    p = R.randint(3, 95)
    pay = 100 if p > 50 else 50 if p > 20 else 20 if p > 10 else 10
    return ty(f"m2-geld-rueck-{p}-{pay}", f"Du kaufst etwas für {p} €. Du bezahlst mit {pay} €. Wie viel Euro bekommst du zurück?", f"{p} € + ☐ € = {pay} €", pay - p, vis=f"geld:{pay}")
L.append(lesson("Rückgeld", "🛒", gen(N, f), D))
SHOP = [("Ball", "⚽", 12), ("Buch", "📖", 9), ("Teddy", "🧸", 18), ("Spiel", "🎲", 24), ("Rucksack", "🎒", 35), ("Eis", "🍦", 2), ("Kuchen", "🍰", 15), ("Roller", "🛴", 45), ("Malkasten", "🎨", 8), ("Drachen", "🪁", 16)]
def f(k):
    (a, ea, pa), (b, eb, pb) = R.sample(SHOP, 2)
    return ch(f"m2-geld-kauf-{a}-{b}", f"{a} kostet {pa} €, {b} kostet {pb} €. Wie viel kostet beides zusammen?", f"{pa + pb} €", [f"{x} €" for x in nopts(pa + pb, 1, 100)], vis=f"menge:{ea}*1+{eb}*1", prompt=f"{a} {pa} € + {b} {pb} €", bigOptions=True)
L.append(lesson("Einkaufen", "🛍️", gen(N, f), D))
L.append(test(12))
units.append(("k2-geld.json", unit("m2-geld", "Geld bis 100 €", "💶", "#f2a33a", L)))

# ---------------- 11. Uhr und Zeit ----------------
L = []
def name_h(h): return 12 if h % 12 == 0 else h % 12
def f(k):
    h = R.randint(1, 12); m_ = R.choice([0, 30, 15, 45])
    nxt = name_h(h + 1)
    txt = {0: f"{h} Uhr", 30: f"halb {nxt}", 15: f"Viertel nach {h}", 45: f"Viertel vor {nxt}"}[m_]
    wrong = {f"{h} Uhr", f"halb {nxt}", f"Viertel nach {h}", f"Viertel vor {nxt}", f"halb {h}", f"Viertel nach {nxt}"} - {txt}
    return ch(f"m2-uhr-v-{h}-{m_}", "Wie spät ist es?", txt, [txt] + R.sample(sorted(wrong), 2), vis=f"uhr:{h}:{m_}")
L.append(lesson("Viertel und halb", "⏰", gen(N, f), D))
def f(k):
    h = R.randint(1, 12); m_ = R.choice(range(5, 60, 5))
    txt = f"{h}:{m_:02d} Uhr"
    o = {txt}
    while len(o) < 3: o.add(f"{R.choice([h, name_h(h + 1)])}:{R.choice(range(0, 60, 5)):02d} Uhr")
    return ch(f"m2-uhr-min-{h}-{m_}", "Wie spät ist es? Der lange blaue Zeiger zeigt die Minuten. Von Zahl zu Zahl sind es 5 Minuten.", txt, list(o), vis=f"uhr:{h}:{m_}")
L.append(lesson("Minuten lesen", "⏱️", gen(N, f), D))
def f(k):
    h = R.randint(6, 18); d = R.choice([1, 2, 3])
    if k % 2: return ty(f"m2-uhr-dauer-{h}-{d}", f"Die Schule beginnt um {h} Uhr und dauert {d} Stunden. Wann ist sie aus?", "um ☐ Uhr", h + d)
    m1 = R.choice([0, 15, 30]); dm = R.choice([15, 30, 45])
    if m1 + dm > 60: return None
    return ty(f"m2-uhr-min-d-{h}-{m1}-{dm}", f"Der Film beginnt um {h}:{m1:02d} Uhr und endet um {h}:{m1 + dm:02d} Uhr." if m1 + dm < 60 else f"Der Film beginnt um {h}:{m1:02d} Uhr und endet um {h + 1}:00 Uhr.", "Er dauert ☐ Minuten.", dm)
L.append(lesson("Wie lange dauert es?", "⏳", gen(N, f), D))
def f(k):
    q = R.choice([("Wie viele Minuten hat eine Stunde?", 60), ("Wie viele Stunden hat ein Tag?", 24), ("Wie viele Tage hat eine Woche?", 7), ("Wie viele Monate hat ein Jahr?", 12),
                  ("Wie viele Minuten sind eine halbe Stunde?", 30), ("Wie viele Minuten sind eine Viertelstunde?", 15), ("Wie viele Tage hat der Januar?", 31), ("Wie viele Tage hat der Februar meistens?", 28)])
    return ty(f"m2-uhr-wissen-{q[1]}-{q[0][:12]}", q[0], "", q[1])
L.append(lesson("Zeit-Wissen", "📅", gen(8, f), None))
L.append(test(12))
units.append(("k2-uhr.json", unit("m2-uhr", "Uhr und Zeit", "⏰", "#e5484d", L)))

# ---------------- 12. Längen ----------------
L = []
EST = [("ein Bleistift", "15 cm", ["15 m", "150 cm"]), ("eine Tür", "2 m", ["2 cm", "20 m"]), ("ein Daumen", "5 cm", ["5 m", "50 cm"]), ("ein Auto", "4 m", ["4 cm", "40 m"]),
       ("ein Heft", "30 cm", ["30 m", "3 cm"]), ("ein Klassenzimmer", "8 m", ["8 cm", "80 m"]), ("ein Radiergummi", "4 cm", ["4 m", "40 cm"]), ("ein Bett", "2 m", ["2 cm", "20 cm"]),
       ("ein Kind", "130 cm", ["13 cm", "13 m"]), ("ein Schulbus", "12 m", ["12 cm", "120 m"]), ("eine Gabel", "20 cm", ["2 m", "2 cm"]), ("ein Fußballtor", "7 m", ["7 cm", "70 m"])]
L.append(lesson("Schätzen", "🤔", [ch(f"m2-laenge-sch-{k}", f"Wie lang ist {x}?", a, [a] + w) for k, (x, a, w) in enumerate(EST)], D))
def f(k):
    m_ = R.randint(1, 9)
    if k % 3 == 0: return ty(f"m2-laenge-um-{m_}", "Rechne um. 1 m = 100 cm", f"{m_} m = ☐ cm", m_ * 100)
    if k % 3 == 1: return ty(f"m2-laenge-umr-{m_}", "Rechne um. 100 cm = 1 m", f"{m_ * 100} cm = ☐ m", m_)
    c = R.randint(1, 9) * 10
    return ty(f"m2-laenge-meter-{c}", "Wie viele Zentimeter fehlen bis zu 1 Meter?", f"{c} cm + ☐ cm = 1 m", 100 - c)
L.append(lesson("Meter und Zentimeter", "📏", gen(N, f), D))
def f(k):
    q = R.randint(1, 19)
    return ch(f"m2-laenge-lin-{q}", "Lineal: Wie lang ist das Band? Es beginnt bei 0.", f"{q} cm", [f"{x} cm" for x in nopts(q, 1, 20, steps=(-1, 1, 2, -2))], vis=f"strahl:0:20:{q}:1", bigOptions=True)
L.append(lesson("Am Lineal ablesen", "📐", gen(N, f), D))
def f(k):
    a, b = R.randint(5, 60), R.randint(5, 39)
    if k % 2: return ty(f"m2-laenge-p-{a}-{b}", "Rechne mit Zentimetern.", f"{a} cm + {b} cm = ☐ cm", a + b)
    if a <= b: return None
    return ty(f"m2-laenge-m-{a}-{b}", "Rechne mit Zentimetern.", f"{a} cm {M} {b} cm = ☐ cm", a - b)
L.append(lesson("Rechnen mit Längen", "➕", gen(N, f), D))
L.append(lesson("Ins Heft", "✏️", [photo("m2-laenge-heft", "Miss mit dem Lineal: dein Heft, deinen Bleistift, dein Radiergummi und deine Hand. Schreib die Längen in dein Heft.", ["Heft: … cm", "Bleistift: … cm", "Radiergummi: … cm", "Hand: … cm"])]))
L.append(test(10))
units.append(("k2-laengen.json", unit("m2-laengen", "Längen: m und cm", "📏", "#2f8fb0", L)))

# ---------------- 13. Formen und Körper ----------------
L = []
KN = {"wuerfel": "Würfel", "quader": "Quader", "kugel": "Kugel", "zylinder": "Zylinder", "kegel": "Kegel", "pyramide": "Pyramide"}
def f(k):
    kk = list(KN)[k % 6]; o = [x for x in KN if x != kk]; R.shuffle(o)
    if k % 2: return ch(f"m2-geo-koer-{kk}-{k}", f"Tipp auf: {KN[kk]}", f"koerper:{kk}", [f"koerper:{x}" for x in [kk] + o[:2]], visOptions=True, prompt=KN[kk])
    return ch(f"m2-geo-koern-{kk}-{k}", "Wie heißt der Körper?", KN[kk], [KN[kk]] + [KN[x] for x in o[:2]], vis=f"koerper:{kk}")
L.append(lesson("Körper erkennen", "🧊", gen(N, f), D))
ALLTAG = [("🎲", "Würfel"), ("⚽", "Kugel"), ("📦", "Quader"), ("🥫", "Zylinder"), ("🍦", "Kegel"), ("🎁", "Quader"), ("🏐", "Kugel"), ("🧱", "Quader"), ("🕯️", "Zylinder"), ("🎈", "Kugel")]
L.append(lesson("Körper im Alltag", "🏠", [ch(f"m2-geo-all-{k}", "Welcher Körper ist das?", n, [n] + R.sample([x for x in ["Würfel", "Kugel", "Quader", "Zylinder", "Kegel"] if x != n], 2), pic=e) for k, (e, n) in enumerate(ALLTAG)], None))
def f(k):
    h = [R.randint(1, 3) for _ in range(R.choice([2, 3, 4]))]
    if len(h) == 4: code = f"{h[0]},{h[1]};{h[2]},{h[3]}"
    else: code = ",".join(map(str, h))
    n = sum(h)
    return ch(f"m2-geo-bau-{code}", "Würfelgebäude: Aus wie vielen Würfeln ist es gebaut?", str(n), nopts(n, 1, 14, steps=(-1, 1, 2, -2)), vis=f"bau:{code}", bigOptions=True)
L.append(lesson("Würfelgebäude", "🧱", gen(N, f), D))
FIG = [("herz", True), ("haus", True), ("stern", True), ("blatt", True), ("schief", False), ("welle", False), ("fahne", False), ("stiefel", False)]
L.append(lesson("Spiegeln", "🦋", [ch(f"m2-geo-sym-{s}", "Ist die Figur symmetrisch? Kann man sie in der Mitte falten, sodass beide Hälften genau aufeinander passen?", "✅" if y else "❌", ["✅", "❌"], vis=f"sym:{s}", picOptions=True, keepOrder=True, prompt=s) for s, y in FIG], None, mix=True))
FN = {"kreis": "Kreis", "dreieck": "Dreieck", "quadrat": "Quadrat", "rechteck": "Rechteck"}
ECK = {"kreis": 0, "dreieck": 3, "quadrat": 4, "rechteck": 4}
def f(k):
    fo = list(FN)[k % 4]
    if k % 2: return ty(f"m2-geo-ecken-{fo}", "Wie viele Ecken hat die Form?", FN[fo], ECK[fo], vis=f"form:{fo}")
    seq = [R.choice(list(FN)) for _ in range(6)]
    n = seq.count(fo)
    if not n: return None
    return ch(f"m2-geo-fz-{fo}-{''.join(x[0] for x in seq)}", f"Wie viele Formen sind ein {FN[fo]}?", str(n), nopts(n, 0, 6, steps=(-1, 1, 2)), vis="formen:" + ",".join(seq), bigOptions=True)
L.append(lesson("Flächen", "🔺", gen(N, f), D))
def f(k):
    units_ = [["🔴", "🟦", "🟨"], ["🟦", "🟦", "🔴"], ["⭐", "🌙", "🌙", "⭐"], ["🟩", "🔴", "🔴", "🟨"], ["🍎", "🍌", "🍓"], ["🟪", "🟨"]]
    cs = units_[k % len(units_)]; ln = len(cs) * 2 + R.randint(0, len(cs) - 1); seq = (cs * 4)[:ln]; nx = cs[ln % len(cs)]
    opts = list(dict.fromkeys(cs + ["⭐", "🟦", "🍌"]))[:3]
    if nx not in opts: opts[0] = nx
    return ch(f"m2-geo-mus-{k}", "Was kommt als Nächstes?", nx, opts, vis="reihe:" + "".join(seq) + "?", picOptions=True, prompt="".join(seq))
L.append(lesson("Muster fortsetzen", "🧩", gen(12, f), None))
L.append(test(12))
units.append(("k2-formen.json", unit("m2-formen", "Formen und Körper", "🧊", "#c2417a", L)))

# ---------------- 14. Daten und Zufall ----------------
L = []
def f(k):
    es = R.sample(["🍎", "🍌", "🍓", "🐶", "🐱", "🐰", "⚽", "🎈", "🚗", "🍦"], 3); vs = R.sample(range(1, 10), 3)
    c = ",".join(f"{e}={v}" for e, v in zip(es, vs))
    if k % 3 == 0: return ch(f"m2-dat-max-{c}", "Wovon gibt es am meisten?", es[vs.index(max(vs))], es, vis=f"balken:{c}", picOptions=True, prompt=c)
    if k % 3 == 1: return ty(f"m2-dat-diff-{c}", f"Wie viele mehr sind es? Vergleiche die höchste und die niedrigste Säule.", "", max(vs) - min(vs), vis=f"balken:{c}")
    return ty(f"m2-dat-sum-{c}", "Wie viele sind es zusammen?", "", sum(vs), vis=f"balken:{c}")
L.append(lesson("Säulenbilder lesen", "📊", gen(N, f), D))
def f(k):
    n = R.randint(4, 23)
    return ch(f"m2-dat-strich-{n}", "Strichliste: Wie viele sind es? Ein Bündel hat 5 Striche.", str(n), nopts(n, 1, 25, steps=(-1, 1, 5, -5)), vis=f"strich:{n}", bigOptions=True)
L.append(lesson("Strichlisten", "🔢", gen(N, f), D))
ZUF = [("In der Kiste sind nur rote Kugeln. Du ziehst eine Kugel. Sie ist rot.", "menge:🔴*6", "sicher"),
       ("In der Kiste sind nur rote Kugeln. Du ziehst eine blaue Kugel.", "menge:🔴*6", "unmöglich"),
       ("In der Kiste sind rote und blaue Kugeln. Du ziehst eine blaue Kugel.", "menge:🔴*3+🔵*3", "möglich"),
       ("In der Kiste sind rote und blaue Kugeln. Du ziehst eine gelbe Kugel.", "menge:🔴*3+🔵*3", "unmöglich"),
       ("Du würfelst mit einem normalen Würfel. Du würfelst eine 6.", "", "möglich"),
       ("Du würfelst mit einem normalen Würfel. Du würfelst eine 7.", "", "unmöglich"),
       ("Du würfelst. Die Zahl ist kleiner als 7.", "", "sicher"),
       ("Morgen geht die Sonne auf.", "", "sicher"),
       ("Im Sommer schneit es in Bayern.", "", "möglich"),
       ("In der Tüte sind nur grüne Bonbons. Du nimmst ein grünes.", "menge:🟢*5", "sicher"),
       ("In der Tüte sind gelbe und grüne Bonbons. Du nimmst ein gelbes.", "menge:🟡*4+🟢*2", "möglich"),
       ("Ein Hund lernt fliegen.", "", "unmöglich")]
ZUF = [z for z in ZUF if z[0] != "Im Sommer schneit es in Bayern."]
L.append(lesson("Sicher, möglich, unmöglich", "🎲", [ch(f"m2-dat-zuf-{k}", t, a, ["sicher", "möglich", "unmöglich"], keepOrder=True, prompt=t, **({"vis": v} if v else {})) for k, (t, v, a) in enumerate(ZUF)], D))
L.append(test(10))
units.append(("k2-daten.json", unit("m2-daten", "Daten und Zufall", "📊", "#7b3fe4", L)))

# ---------------- 15. Sachaufgaben ----------------
L = []
SACH = [
    ("Im Bus sitzen 34 Kinder. An der Haltestelle steigen 12 ein.", (34, "+", 12), "Wie viele Kinder sitzen jetzt im Bus?", "Jetzt sitzen [{r}] Kinder im Bus."),
    ("Eleanor hat 45 Sticker. Sie schenkt Nathan 20.", (45, "−", 20), "Wie viele Sticker hat Eleanor noch?", "Eleanor hat noch [{r}] Sticker."),
    ("Ein Buch hat 60 Seiten. Mia hat schon 35 gelesen.", (60, "−", 35), "Wie viele Seiten muss Mia noch lesen?", "Mia muss noch [{r}] Seiten lesen."),
    ("In der Klasse sind 13 Mädchen und 12 Jungen.", (13, "+", 12), "Wie viele Kinder sind in der Klasse?", "In der Klasse sind [{r}] Kinder."),
    ("Oma backt 4 Bleche mit je 5 Brezeln.", (4, "·", 5), "Wie viele Brezeln sind es?", "Es sind [{r}] Brezeln."),
    ("Papa kauft ein Spiel für 27 € und ein Buch für 15 €.", (27, "+", 15), "Wie viel muss er bezahlen?", "Er muss [{r}] € bezahlen."),
    ("Am Baum hängen 52 Äpfel. 18 fallen herunter.", (52, "−", 18), "Wie viele Äpfel hängen noch am Baum?", "Es hängen noch [{r}] Äpfel am Baum."),
    ("3 Kinder teilen sich 15 Murmeln gerecht.", (15, ":", 3), "Wie viele Murmeln bekommt jedes Kind?", "Jedes Kind bekommt [{r}] Murmeln."),
    ("Ein Auto hat 4 Räder. Auf dem Parkplatz stehen 6 Autos.", (6, "·", 4), "Wie viele Räder sind es?", "Es sind [{r}] Räder."),
    ("Nathan hat 38 € gespart. Er bekommt 20 € geschenkt.", (38, "+", 20), "Wie viel Geld hat er jetzt?", "Nathan hat jetzt [{r}] €."),
    ("Im Zoo sind 25 Affen. 9 schlafen.", (25, "−", 9), "Wie viele Affen sind wach?", "[{r}] Affen sind wach."),
    ("Lea legt 7 Reihen mit je 3 Plätzchen.", (7, "·", 3), "Wie viele Plätzchen sind es?", "Es sind [{r}] Plätzchen."),
    ("20 Kinder machen Gruppen zu je 5.", (20, ":", 5), "Wie viele Gruppen sind es?", "Es sind [{r}] Gruppen."),
    ("Ein Zug hat 48 Plätze. 29 sind besetzt.", (48, "−", 29), "Wie viele Plätze sind frei?", "Es sind [{r}] Plätze frei."),
    ("Am Morgen sind 16 Enten am Teich. Mittags kommen 17 dazu.", (16, "+", 17), "Wie viele Enten sind jetzt am Teich?", "Jetzt sind [{r}] Enten am Teich."),
    ("Ein Eis kostet 2 €. Mama kauft 5 Eis.", (5, "·", 2), "Wie viel muss Mama bezahlen?", "Mama muss [{r}] € bezahlen."),
]
def calc(a, op, b): return {"+": a + b, "−": a - b, "·": a * b, ":": a // b}[op]
t = []
for k, (txt, (a, op, b), frage, antw) in enumerate(SACH):
    r_ = calc(a, op, b)
    t.append({"kind": "sach", "id": uid(f"m2-sach-{k}"), "text": txt, "rechnung": [[a, op, b, r_]], "antwort": antw.format(r=r_), "frage": frage, "say": f"{txt} {frage}", "prompt": txt, "answer": f"{a} {op} {b} = {r_} – " + antw.format(r=r_).replace("[", "").replace("]", "")})
L.append(lesson("Frage, Rechnung, Antwort", "💬", t, 8))
t = []
for k, (txt, (a, op, b), frage, antw) in enumerate(SACH):
    r_ = calc(a, op, b)
    opts = [f"{a} {op} {b}"] + [f"{a} {o} {b}" for o in ["+", "−", "·"] if o != op and not (o == "−" and a < b)][:2]
    t.append(ch(f"m2-sach-wahl-{k}", f"{txt} {frage} Welche Rechnung passt?", f"{a} {op} {b}", opts, prompt=f"{txt} {frage}", say=f"{txt} {frage} Welche Rechnung passt?"))
L.append(lesson("Welche Rechnung passt?", "🤔", t, 8))
L.append(test(8))
units.append(("k2-sach.json", unit("m2-sach", "Sachaufgaben", "💬", "#2a9d8f", L)))

# ---------------- 16. Rechenrätsel ----------------
L = []
def f(k):
    a, b, c = R.randint(2, 15), R.randint(2, 15), R.randint(2, 15)
    m1, m2 = a + b, b + c
    top = m1 + m2
    if top > 100: return None
    if k % 2: rows = [[f"?{top}"], [f"?{m1}", f"?{m2}"], [str(a), str(b), str(c)]]
    else: rows = [[str(top)], [f"?{m1}", str(m2)], [str(a), f"?{b}", str(c)]]
    return {"kind": "mauer", "id": uid(f"m2-rr-mauer-{a}-{b}-{c}-{k % 2}"), "rows": rows, "prompt": f"Zahlenmauer {a} {b} {c}", "answer": f"{top} / {m1} {m2} / {a} {b} {c}", "task": "Zahlenmauer: Zwei Steine nebeneinander ergeben zusammen den Stein darüber."}
L.append(lesson("Zahlenmauern", "🧱", gen(16, f), 8))
def f(k):
    a, b, c = R.randint(1, 20), R.randint(1, 20), R.randint(1, 20)
    return {"kind": "dreieck", "id": uid(f"m2-rr-dr-{a}-{b}-{c}"), "op": "+", "inner": [str(a), str(b), str(c)], "outer": [f"?{a + b}", f"?{b + c}", f"?{a + c}"], "prompt": f"Rechendreieck + ({a}, {b}, {c})", "answer": f"{a}, {b}, {c}, {a + b}, {b + c}, {a + c}"}
L.append(lesson("Rechendreiecke", "🔺", gen(16, f), 8))
def f(k):
    n = R.choice(range(10, 21)) if k % 2 else R.choice(range(20, 101, 10))
    rows = []
    for a in sorted(R.sample(range(1, n), 4)):
        rows.append([str(a), f"?{n - a}"] if R.random() < .5 else [f"?{a}", str(n - a)])
    return {"kind": "felder", "id": uid(f"m2-rr-haus-{n}-{k}"), "task": f"Zahlenhaus: In jedem Stockwerk sind es zusammen {n}.", "haus": str(n), "table": rows, "prompt": f"Zahlenhaus {n}", "answer": ", ".join(f"{r[0].strip('?')} + {r[1].strip('?')}" for r in rows)}
L.append(lesson("Zahlenhäuser", "🏠", gen(16, f), 8))
L.append(test(8))
units.append(("k2-raetsel.json", unit("m2-raetsel", "Rechenrätsel", "🧩", "#5b3fa6", L)))

allids = [t["id"] for _, u in units for l in u["lessons"] for t in l.get("tasks", [])]
dup = {i for i in allids if allids.count(i) > 1}
assert not dup, dup
os.makedirs(OUT, exist_ok=True)
for fn, u in units:
    json.dump(u, open(os.path.join(OUT, fn), "w"), ensure_ascii=False, indent=1)
    n = sum(len(l.get("tasks", [])) for l in u["lessons"])
    print(fn, len(u["lessons"]), "Lektionen", n, "Aufgaben")
