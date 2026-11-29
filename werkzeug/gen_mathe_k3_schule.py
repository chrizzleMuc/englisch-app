# Mathe 3. Klasse: Aufgabenarten wie auf Nathans Arbeitsblättern (Analyse der 39 Blätter, 2026-11-29).
# Nur die Formate sind übernommen, alle Zahlen und Texte sind selbst geschrieben.
# WICHTIG (Christin): nichts auf Zeit, kein Timer, kein Blitzrechnen.
# Aufruf: python3 werkzeug/gen_mathe_k3_schule.py
import json, random, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "inhalte/mathe"
R = random.Random(2911)
M = "−"
ids = set()


def uid(i):
    assert i not in ids, i
    ids.add(i)
    return i


def lesson(title, icon, tasks=None, **kw):
    l = {"title": title, "icon": icon}
    if tasks is not None:
        l["tasks"] = tasks
    l.update(kw)
    return l


def test(n=12):
    return lesson("Test", "⭐", test=True, count=n)


def unit(u, title, image, color, lessons):
    return {"id": u, "type": "schule", "title_de": title, "image": image, "color": color, "lessons": lessons}


def plain(s):
    return s.replace("[", "").replace("]", "")


def felder(i, task, lines=None, prompt=None, **kw):
    t = {"kind": "felder", "id": uid(i), "task": task}
    if lines:
        t["lines"] = lines
    t.update(kw)
    # Text für Elternbereich und Auswertung
    t["prompt"] = prompt or (plain(lines[0]).split("=")[0].strip() if lines else t.get("text", ""))
    t["answer"] = " | ".join(plain(l) for l in lines) if lines else ""
    return t


def ch(i, task, ans, options, **kw):
    options = [str(o) for o in options]
    assert str(ans) in options, (i, ans, options)
    t = {"kind": "choice", "id": uid(i), "task": task, "options": options, "answer": str(ans)}
    t.update(kw)
    return t


def ty(i, task, prompt, ans, **kw):
    t = {"kind": "type", "id": uid(i), "task": task, "prompt": prompt, "answer": str(ans), "num": True}
    t.update(kw)
    return t


def chain(i, task, prompt, lines):
    return {"kind": "chain", "id": uid(i), "task": task, "prompt": prompt, "lines": [[a, str(b)] for a, b in lines], "answer": str(lines[-1][1])}


EIN = ["", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf",
       "dreizehn", "vierzehn", "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"]
ZEHN = ["", "", "zwanzig", "dreißig", "vierzig", "fünfzig", "sechzig", "siebzig", "achtzig", "neunzig"]


def wort(n):
    h, r = divmod(n, 100)
    out = ("ein" if h == 1 else EIN[h]) + "hundert" if h else ""
    if r:
        if r < 20:
            out += "eins" if r == 1 else EIN[r]
        else:
            z, e = divmod(r, 10)
            out += (("ein" if e == 1 else EIN[e]) + "und" if e else "") + ZEHN[z]
    return out


units = {}

# ================= 1. Teilen mit Rest =================
L = []
t = []
for n, k, ding in [(38, 7, "Kekse"), (23, 5, "Kekse"), (17, 3, "Kekse"), (29, 4, "Kekse"), (44, 6, "Kekse"), (31, 8, "Kekse"), (26, 9, "Kekse"), (35, 6, "Kekse")]:
    q, r = divmod(n, k)
    t.append(felder(f"m3s-tr-bild-{n}-{k}", "Teilen mit Bild: Zähle die Päckchen und was übrig bleibt.",
                    [f"Volle Päckchen: [{q}]", f"Übrig: [{r}]", f"{n} : {k} = [{q}] R [{r}]"],
                    vis=f"pack:{n}:{k}", text=f"{n} {ding} werden in Päckchen zu je {k} gepackt.", teiler=k, prompt=f"{n} : {k} (mit Bild)"))
L.append(lesson("Teilen mit Bild", "🍪", t))

t = []
for n, k in [(38, 7), (25, 4), (47, 5), (19, 3), (53, 6), (60, 8), (44, 9), (33, 7), (29, 6), (71, 8)]:
    q, r = divmod(n, k)
    t.append(felder(f"m3s-tr-rest-{n}-{k}", "Teile mit Rest. Denk dran: Der Rest ist immer kleiner als die Zahl, durch die du teilst.",
                    [f"{n} : {k} = [{q}] R [{r}]"], teiler=k))
L.append(lesson("Rest finden", "🧮", t, mix=True))

t = []
for n, k in [(38, 7), (27, 5), (43, 6), (58, 9), (35, 4), (62, 8), (22, 3), (50, 7)]:
    q, r = divmod(n, k)
    t.append(felder(f"m3s-tr-probe-{n}-{k}", "Teile mit Rest und mach die Probe: Ergebnis mal Teiler, plus Rest.",
                    [f"{n} : {k} = [{q}] R [{r}]", f"Probe: [{q}] · {k} + [{r}] = [{n}]"], teiler=k))
L.append(lesson("Rest und Probe", "🔍", t))

t = []
for n, k, q, r in [(38, 7, 4, 10), (38, 7, 5, 3), (29, 4, 6, 5), (29, 4, 7, 1), (45, 6, 7, 3), (45, 6, 6, 9), (33, 5, 6, 3), (52, 8, 5, 12)]:
    ok = q * k + r == n and r < k
    if ok:
        ans, ex = "Stimmt", f"Richtig: {q} · {k} = {q * k}, plus Rest {r} sind {n}. Und {r} ist kleiner als {k}."
    elif r >= k:
        ans, ex = "Der Rest ist zu groß", f"Der Rest {r} ist größer als {k}. Da passt noch eine {k} hinein! Richtig: {n} : {k} = {n // k} R {n % k}."
    else:
        ans, ex = "Falsch gerechnet", f"Probe: {q} · {k} + {r} = {q * k + r}, nicht {n}. Richtig: {n} : {k} = {n // k} R {n % k}."
    t.append(ch(f"m3s-tr-check-{n}-{k}-{q}", "Lena hat gerechnet. Stimmt das? Mach die Probe!", ans, ["Stimmt", "Der Rest ist zu groß", "Falsch gerechnet"],
                prompt=f"{n} : {k} = {q} R {r}", keepOrder=True, explain=ex))
L.append(lesson("Stimmt der Rest?", "🕵️", t, mix=True))

t = []
for k, rows in [(5, [(35, None), (None, 8), (45, None), (20, None), (None, 6)]),
                (4, [(28, None), (None, 9), (16, None), (36, None), (None, 7)]),
                (7, [(49, None), (21, None), (None, 8), (63, None), (None, 5)]),
                (8, [(56, None), (None, 4), (72, None), (32, None), (None, 9)]),
                (6, [(42, None), (None, 6), (54, None), (18, None), (None, 10)])]:
    table = []
    for a, b in rows:
        if a is None:
            table.append([f"?{b * k}", str(b)])
        else:
            table.append([str(a), f"?{a // k}"])
    t.append({"kind": "felder", "id": uid(f"m3s-tr-haus-{k}"), "task": f"Teilen-Haus: Teile jede Zahl durch {k}. Fehlt links etwas, rechne mal {k}.",
              "haus": f": {k}", "table": table, "prompt": f"Teilen-Haus : {k}", "answer": ", ".join(f"{int(r[0].strip('?'))} : {k} = {int(r[1].strip('?'))}" for r in table)})
L.append(lesson("Teilen-Häuser", "🏠", t))

t = []
for i, (text, n, k, unit_word, up) in enumerate([
    ("29 Kinder fahren Boot. In jedes Boot passen 4 Kinder. Wie viele Boote brauchen sie?", 29, 4, "Boote", True),
    ("Oma hat 34 Eier. Sie legt immer 6 in einen Karton. Wie viele volle Kartons gibt es?", 34, 6, "volle Kartons", False),
    ("50 Muffins kommen auf Teller. Auf einen Teller passen 8. Wie viele Teller braucht man für alle Muffins?", 50, 8, "Teller", True),
    ("Tom hat 23 Sticker. Er verteilt sie gerecht an 5 Freunde. Wie viele bekommt jeder?", 23, 5, "Sticker", False),
    ("41 Fußballer sollen in Mannschaften zu je 7 spielen. Wie viele volle Mannschaften gibt es?", 41, 7, "volle Mannschaften", False),
    ("Für den Ausflug sind 26 Kinder da. In ein Auto passen 3 Kinder. Wie viele Autos brauchen sie?", 26, 3, "Autos", True),
]):
    q, r = divmod(n, k)
    ans = q + 1 if up and r else q
    tip = " Achtung: Die übrigen brauchen auch noch einen Platz!" if up else " Was übrig bleibt, zählt nicht mit."
    t.append(felder(f"m3s-tr-sach-{i}", "Rechne mit Rest. Dann überlege: Was heißt der Rest für die Antwort?" + tip,
                    [f"{n} : {k} = [{q}] R [{r}]", f"Antwort: [{ans}] {unit_word}"], text=text, teiler=k, prompt=text))
L.append(lesson("Sachaufgaben mit Rest", "🚣", t))
L.append(test(12))
units["k3-teilen-rest"] = unit("m3-teilen-rest", "Teilen mit Rest", "🍪", "#e8590c", L)

# ================= 2. Zahlen bis 1000 mit Bildern =================
L = []
t = []
for n in [234, 152, 307, 421, 260, 513, 145, 333]:
    h, z, e = n // 100, n // 10 % 10, n % 10
    t.append(felder(f"m3s-zb-hze-{n}", "Wie viele Hunderter, Zehner und Einer siehst du? Trag sie in die Stellentafel ein.",
                    [f"Die Zahl heißt [{n}]."], vis=f"hze:{n}", table=[["H", "Z", "E"], [f"?{h}", f"?{z}", f"?{e}"]], headRow=True, prompt=f"Bild {n}"))
L.append(lesson("Bild ablesen", "🧱", t))

t = []
for n in [345, 213, 502, 160, 431, 207, 614, 38]:
    h, z, e = n // 100, n // 10 % 10, n % 10
    t.append(ty(f"m3s-zb-gl-{n}", "Geheimschrift: Quadrat = Hunderter, Strich = Zehner, Punkt = Einer. Welche Zahl ist das?", "", n, vis=f"geheim:{h}:{z}:{e}"))
L.append(lesson("Geheimschrift lesen", "🕵️", t, mix=True))

t = []
for n in [234, 142, 305, 520, 413, 61]:
    t.append({"kind": "geheim", "id": uid(f"m3s-zb-gs-{n}"), "task": "Schreib die Zahl in Geheimschrift: Quadrat = Hunderter, Strich = Zehner, Punkt = Einer.", "prompt": str(n), "answer": str(n)})
L.append(lesson("Geheimschrift schreiben", "✍️", t))

t = []
for h, z, e in [(8, 0, 11), (2, 13, 4), (3, 4, 15), (1, 10, 6), (4, 12, 10), (6, 0, 23)]:
    n = 100 * h + 10 * z + e
    lines = [f"{h} H {z} Z {e} E = [{n}]"] if z else [f"{h} H {e} E = [{n}]"]
    t.append(felder(f"m3s-zb-ent-{h}-{z}-{e}", "Entbündeln: 10 Einer sind 1 Zehner, 10 Zehner sind 1 Hunderter. Welche Zahl ist das?", lines, vis=f"hze:{h},{z},{e}"))
for z, e, n in [(2, 10, 30), (5, 12, 62), (0, 25, 25), (7, 14, 84)]:
    t.append(felder(f"m3s-zb-ent-z{z}-{e}", "Entbündeln: 10 Einer sind 1 Zehner. Welche Zahl ist das?", [f"{z} Z {e} E = [{n}]"]))
for h, z, e in [(2, 13, 4), (1, 4, 12)]:
    n = 100 * h + 10 * z + e
    t.append(ty(f"m3s-zb-entg-{h}-{z}-{e}", "Geheimschrift mit zu vielen Zeichen: Bündle zuerst! Welche Zahl ist das?", "", n, vis=f"geheim:{h}:{z}:{e}"))
L.append(lesson("Entbündeln", "📦", t))

t = []
for k, ns in enumerate([[345, 354, 435, 543], [208, 280, 820, 802], [117, 171, 711, 107]]):
    t.append({"kind": "pairs", "task": "Was gehört zusammen? Zahl und Zahlwort.", "pairs": [{"id": uid(f"m3s-zb-wort-{n}"), "a": str(n), "b": wort(n)} for n in ns]})
for k, ns in enumerate([[345, 305, 450, 504], [612, 621, 162, 216]]):
    def zer(n):
        return " + ".join(str(int(d) * 10 ** (2 - i)) for i, d in enumerate(f"{n:03d}") if d != "0")
    t.append({"kind": "pairs", "task": "Was gehört zusammen? Zahl und Zerlegung.", "pairs": [{"id": uid(f"m3s-zb-zer-{n}"), "a": str(n), "b": zer(n)} for n in ns]})
L.append(lesson("Zahl, Wort, Zerlegung", "🔗", t))
L.append(test(12))
units["k3-zahlenbilder"] = unit("m3-zahlenbilder", "Zahlen bis 1000 mit Bildern", "🧱", "#1c7ed6", L)

# ================= 3. Sachaufgaben: Frage, Rechnung, Antwort =================


def sach(i, text, rechnung, antwort, frage=None, fragen=None):
    for a, o, b, c in rechnung:
        assert {"+": a + b, M: a - b, "·": a * b, ":": a / b if b else -1}[o] == c, (i, a, o, b, c)
    t = {"kind": "sach", "id": uid(i), "text": text, "rechnung": rechnung, "antwort": antwort, "prompt": text,
         "answer": "; ".join(f"{a} {o} {b} = {c}" for a, o, b, c in rechnung) + " – " + plain(antwort)}
    if fragen:
        t["fragen"] = fragen
    else:
        t["frage"] = frage
    return t


L = []
L.append(lesson("Welche Frage passt?", "❓", [
    sach("m3s-sa-f1", "Mia hat 45 Euro gespart. Sie kauft ein Buch für 12 Euro.", [[45, M, 12, 33]], "Mia hat noch [33] Euro.",
         fragen=["Wie viel Geld hat Mia noch?", "Wie heißt das Buch?", "Wie alt ist Mia?"]),
    sach("m3s-sa-f2", "In der Klasse 3a sind 14 Mädchen und 13 Jungen.", [[14, "+", 13, 27]], "In der Klasse sind [27] Kinder.",
         fragen=["Wie viele Kinder sind in der Klasse?", "Wie heißt die Lehrerin?", "Wie viele Tische gibt es?"]),
    sach("m3s-sa-f3", "Ein Bus hat 6 Reihen. In jeder Reihe sind 4 Sitze.", [[6, "·", 4, 24]], "Im Bus sind [24] Sitze.",
         fragen=["Wie viele Sitze hat der Bus?", "Wohin fährt der Bus?", "Wie schnell fährt der Bus?"]),
    sach("m3s-sa-f4", "Papa kauft 3 Packungen Saft. In jeder Packung sind 6 Flaschen.", [[3, "·", 6, 18]], "Papa kauft [18] Flaschen.",
         fragen=["Wie viele Flaschen kauft Papa?", "Was kostet der Saft?", "Welcher Saft schmeckt am besten?"]),
    sach("m3s-sa-f5", "Auf dem Parkplatz stehen 63 Autos. 28 Autos fahren weg.", [[63, M, 28, 35]], "Es stehen noch [35] Autos da.",
         fragen=["Wie viele Autos stehen noch da?", "Welche Farbe haben die Autos?", "Wie lange parken die Autos?"]),
    sach("m3s-sa-f6", "Ben liest am Montag 24 Seiten und am Dienstag 35 Seiten.", [[24, "+", 35, 59]], "Ben liest [59] Seiten.",
         fragen=["Wie viele Seiten liest Ben zusammen?", "Wie heißt Bens Buch?", "Wie viele Seiten hat das Buch?"]),
]))
L.append(lesson("Rechnen und antworten", "📝", [
    sach("m3s-sa-r1", "Lea hat 36 Murmeln. Sie schenkt ihrer Freundin 15.", [[36, M, 15, 21]], "Lea hat noch [21] Murmeln.", frage="Wie viele Murmeln hat Lea noch?"),
    sach("m3s-sa-r2", "Im Zoo sind 48 Erwachsene und 37 Kinder.", [[48, "+", 37, 85]], "Im Zoo sind [85] Menschen.", frage="Wie viele Menschen sind im Zoo?"),
    sach("m3s-sa-r3", "Ein Heft kostet 3 Euro. Nathan kauft 7 Hefte.", [[7, "·", 3, 21]], "Nathan bezahlt [21] Euro.", frage="Wie viel bezahlt Nathan?"),
    sach("m3s-sa-r4", "Der Bäcker backt 92 Brezen. Bis Mittag verkauft er 57.", [[92, M, 57, 35]], "Es sind noch [35] Brezen übrig.", frage="Wie viele Brezen sind noch übrig?"),
    sach("m3s-sa-r5", "Eine Woche hat 7 Tage. Wie viele Tage sind 5 Wochen?", [[5, "·", 7, 35]], "5 Wochen haben [35] Tage.", frage="Wie viele Tage haben 5 Wochen?"),
    sach("m3s-sa-r6", "Opa ist 68 Jahre alt. Oma ist 5 Jahre jünger.", [[68, M, 5, 63]], "Oma ist [63] Jahre alt.", frage="Wie alt ist Oma?"),
]))
L.append(lesson("Geteilt-Geschichten", "➗", [
    sach("m3s-sa-g1", "24 Kinder machen 4 gleich große Gruppen.", [[24, ":", 4, 6]], "In jeder Gruppe sind [6] Kinder.", frage="Wie viele Kinder sind in einer Gruppe?"),
    sach("m3s-sa-g2", "Mama verteilt 30 Erdbeeren gerecht an 5 Kinder.", [[30, ":", 5, 6]], "Jedes Kind bekommt [6] Erdbeeren.", frage="Wie viele Erdbeeren bekommt jedes Kind?"),
    sach("m3s-sa-g3", "42 Stühle werden in Reihen zu je 7 Stühlen aufgestellt.", [[42, ":", 7, 6]], "Es gibt [6] Reihen.", frage="Wie viele Reihen gibt es?"),
    sach("m3s-sa-g4", "Ein Seil ist 56 Meter lang. Es wird in 8 gleich lange Stücke geschnitten.", [[56, ":", 8, 7]], "Jedes Stück ist [7] Meter lang.", frage="Wie lang ist jedes Stück?"),
    sach("m3s-sa-g5", "Für 9 Kinder gibt es 81 Bonbons, gerecht verteilt.", [[81, ":", 9, 9]], "Jedes Kind bekommt [9] Bonbons.", frage="Wie viele Bonbons bekommt jedes Kind?"),
    sach("m3s-sa-g6", "In einen Eierkarton passen 6 Eier. Der Bauer hat 48 Eier.", [[48, ":", 6, 8]], "Der Bauer braucht [8] Kartons.", frage="Wie viele Kartons braucht der Bauer?"),
]))
L.append(lesson("Zwei Schritte", "🪜", [
    sach("m3s-sa-z1", "Im Bus sitzen 88 Leute. An der Haltestelle steigen 44 aus und 45 ein.", [[88, M, 44, 44], [44, "+", 45, 89]], "Jetzt sitzen [89] Leute im Bus.", frage="Wie viele Leute sitzen jetzt im Bus?"),
    sach("m3s-sa-z2", "Nathan hat 50 Euro. Er kauft ein Spiel für 23 Euro und ein Buch für 9 Euro.", [[50, M, 23, 27], [27, M, 9, 18]], "Nathan hat noch [18] Euro.", frage="Wie viel Geld hat Nathan noch?"),
    sach("m3s-sa-z3", "Eine Kiste Äpfel hat 4 Reihen mit je 8 Äpfeln. 5 Äpfel sind schon gegessen.", [[4, "·", 8, 32], [32, M, 5, 27]], "In der Kiste sind noch [27] Äpfel.", frage="Wie viele Äpfel sind noch in der Kiste?"),
    sach("m3s-sa-z4", "Lisa hat 3 Tüten mit je 6 Murmeln. Dann bekommt sie noch 7 dazu.", [[3, "·", 6, 18], [18, "+", 7, 25]], "Lisa hat jetzt [25] Murmeln.", frage="Wie viele Murmeln hat Lisa jetzt?"),
    sach("m3s-sa-z5", "Am Kiosk sind 60 Eis. Am Vormittag werden 24 verkauft, am Nachmittag 19.", [[60, M, 24, 36], [36, M, 19, 17]], "Es sind noch [17] Eis übrig.", frage="Wie viele Eis sind noch übrig?"),
]))
L.append(test(10))
units["k3-sach-fra"] = unit("m3-sach-fra", "Sachaufgaben: Frage, Rechnung, Antwort", "📝", "#2b8a3e", L)

# ================= 4. Halbschriftlich bis 100: erst Zehner, dann Einer =================
L = []


def zf(a, b, op):
    z, e = b // 10 * 10, b % 10
    if op == "+":
        return [(f"{a} + {z} =", a + z), (f"{a + z} + {e} =", a + z + e)]
    return [(f"{a} {M} {z} =", a - z), (f"{a - z} {M} {e} =", a - z - e)]


for title, icon, op, pairs in [
    ("Plus: erst Zehner, dann Einer", "➕", "+", [(34, 25), (52, 36), (41, 47), (23, 64), (15, 72), (60, 28), (43, 33), (26, 52)]),
    ("Minus: erst Zehner, dann Einer", "➖", M, [(67, 14), (89, 35), (78, 46), (95, 42), (58, 27), (76, 53), (99, 61), (84, 23)]),
    ("Plus mit Übergang", "🚀", "+", [(38, 25), (47, 36), (29, 44), (56, 27), (18, 65), (65, 29), (37, 47), (49, 46)]),
    ("Minus mit Übergang", "🛝", M, [(62, 27), (81, 35), (73, 48), (94, 56), (55, 19), (70, 34), (86, 39), (43, 26)]),
]:
    t = [chain(f"m3s-hs-{'p' if op == '+' else 'm'}-{a}-{b}", "Rechne in Schritten: erst die Zehner, dann die Einer.", f"{a} {op} {b}", zf(a, b, op)) for a, b in pairs]
    L.append(lesson(title, icon, t))
t = []
for a, b, op in [(67, 14, M), (45, 38, "+"), (83, 27, M), (36, 47, "+"), (91, 45, M), (28, 56, "+")]:
    z, e = b // 10 * 10, b % 10
    r1 = a + z if op == "+" else a - z
    r2 = r1 + e if op == "+" else r1 - e
    t.append(felder(f"m3s-hs-selbst-{a}-{b}", "Zerlege selbst: Welche Zehner, welche Einer?", [f"{a} {op} {b}", f"{a} {op} [{z}] = [{r1}]", f"[{r1}] {op} [{e}] = [{r2}]"], prompt=f"{a} {op} {b}"))
L.append(lesson("Selbst zerlegen", "✂️", t, mix=True))
L.append(test(12))
units["k3-halbschriftlich"] = unit("m3-halbschriftlich", "Halbschriftlich bis 100", "🪜", "#5f3dc4", L)

# ================= 5. Einmaleins knobeln =================
L = []
t = []
for i, (inner, op, blanks) in enumerate([
    ((3, 4, 5), "·", {3, 4, 5}), ((2, 6, 7), "·", {3, 4, 5}), ((4, 5, 8), "·", {2, 3}), ((6, 3, 9), "·", {2, 3}),
    ((7, 2, 5), "·", {0, 1, 4}), ((8, 4, 3), "·", {0, 1, 4}), ((24, 13, 35), "+", {3, 4, 5}), ((18, 27, 32), "+", {2, 3}),
]):
    a, b, c = inner
    f = (lambda x, y: x * y) if op == "·" else (lambda x, y: x + y)
    vals = [a, b, c, f(a, b), f(b, c), f(a, c)]
    cells = [f"?{v}" if k in blanks else str(v) for k, v in enumerate(vals)]
    t.append({"kind": "dreieck", "id": uid(f"m3s-1k-dr-{i}"), "op": op, "inner": cells[:3], "outer": cells[3:],
              "prompt": f"Rechendreieck {op} ({a}, {b}, {c})", "answer": ", ".join(map(str, vals))})
L.append(lesson("Rechendreiecke", "🔺", t))

t = []
for i, (rs, cs, hide) in enumerate([((3, 4), (2, 5, 10), "all"), ((6, 7), (3, 4, 6), "all"), ((8, 9), (2, 5, 7), "some"), ((4, 6, 7), (3, 8), "all"), ((5, 9), (4, 6, 9), "some")]):
    table = [["·"] + [str(c) for c in cs]]
    for r in rs:
        row = [str(r)]
        for j, c in enumerate(cs):
            row.append(f"?{r * c}" if hide == "all" or (j + r) % 2 == 0 else str(r * c))
        table.append(row)
    t.append({"kind": "felder", "id": uid(f"m3s-1k-tab-{i}"), "task": "Mal-Tabelle: Rechne Zeile mal Spalte.", "table": table, "headRow": True, "headCol": True,
              "prompt": "Mal-Tabelle " + " ".join(table[0][1:]), "answer": ""})
L.append(lesson("Mal-Tabellen", "▦", t))

t = []
for a, o, b in [(6, "·", 7), (42, ":", 6), (8, "+", 9), (35, ":", 5), (9, "·", 4), (15, M, 7), (7, "·", 7), (48, ":", 8), (24, M, 18), (5, "·", 9)]:
    c = {"+": a + b, M: a - b, "·": a * b, ":": a // b}[o]
    others = [x for x in ["+", M, "·", ":"] if x != o and ({"+": a + b, M: a - b, "·": a * b, ":": a / b if b else None}[x] == c)]
    assert not others, (a, o, b)
    t.append(felder(f"m3s-1k-zeichen-{a}-{b}", "Welches Rechenzeichen fehlt? Tipp das Kästchen an und wähl + − · oder :", [f"{a} [{o}] {b} = {c}"], prompt=f"{a} _ {b} = {c}"))
L.append(lesson("Rechenzeichen einsetzen", "➕", t, mix=True))

t = []
for a, b, n in [(7, 6, 36), (8, 4, 32), (9, 3, 28), (6, 6, 37), (5, 8, 45), (4, 9, 36), (7, 8, 54), (3, 9, 30)]:
    p = a * b
    s = "<" if p < n else ">" if p > n else "="
    t.append(ch(f"m3s-1k-vgl-{a}-{b}-{n}", "Vergleiche: Ist die Malaufgabe kleiner, größer oder gleich?", s, ["<", "=", ">"], prompt=f"{a} · {b}  ○  {n}", keepOrder=True, bigOptions=True,
                explain=f"{a} · {b} = {p}, also {a} · {b} {s} {n}."))
L.append(lesson("Vergleichen", "⚖️", t, mix=True))

t = []
for k, rel, n in [(7, "<", 30), (6, "<", 40), (8, ">", 50), (9, "<", 50), (5, ">", 32), (4, "<", 21)]:
    ans = [x for x in range(1, 11) if (k * x < n if rel == "<" else k * x > n)]
    t.append({"kind": "mehrfach", "id": uid(f"m3s-1k-passt-{k}-{n}"), "task": "Welche Zahlen passen in die Lücke? Tipp alle an, die passen.",
              "prompt": f"{k} · __ {rel} {n}", "options": [str(x) for x in range(1, 11)], "answers": [str(x) for x in ans], "answer": ", ".join(map(str, ans))})
L.append(lesson("Welche Zahlen passen?", "🎯", t))

t = []
for a, b in [(7, 6), (6, 8), (9, 7), (4, 8), (8, 9), (3, 7)]:
    if a == 9:
        lines = [f"10 · {b} = [{10 * b}]", f"1 · {b} = [{b}]", f"9 · {b} = [{10 * b}] {M} [{b}] = [{9 * b}]"]
    elif a in (6, 7):
        lines = [f"5 · {b} = [{5 * b}]", f"{a - 5} · {b} = [{(a - 5) * b}]", f"{a} · {b} = [{5 * b}] + [{(a - 5) * b}] = [{a * b}]"]
    elif a in (3, 4):
        lines = [f"2 · {b} = [{2 * b}]", f"{a - 2} · {b} = [{(a - 2) * b}]", f"{a} · {b} = [{2 * b}] + [{(a - 2) * b}] = [{a * b}]"]
    else:
        lines = [f"10 · {b} = [{10 * b}]", f"2 · {b} = [{2 * b}]", f"8 · {b} = [{10 * b}] {M} [{2 * b}] = [{8 * b}]"]
    t.append(felder(f"m3s-1k-kern-{a}-{b}", "Kernaufgaben helfen: Rechne zuerst die leichten Aufgaben, dann die schwere.", lines, prompt=f"{a} · {b}"))
L.append(lesson("Kernaufgaben", "🔑", t))

t = []
t.append(felder("m3s-1k-mp-1", "Magisches Päckchen: Was fällt dir auf? Setze fort.", ["1 · 9 = 9", "2 · 9 = 18", "3 · 9 = 27", "[4] · 9 = [36]", "[5] · [9] = [45]"], prompt="1·9, 2·9, 3·9 …"))
t.append(felder("m3s-1k-mp-2", "Magisches Päckchen: Was fällt dir auf? Setze fort.", ["2 · 4 = 8", "4 · 4 = 16", "6 · 4 = 24", "[8] · 4 = [32]", "[10] · [4] = [40]"], prompt="2·4, 4·4, 6·4 …"))
t.append(felder("m3s-1k-mp-3", "Magisches Päckchen: Was fällt dir auf? Setze fort.", ["10 · 6 = 60", "9 · 6 = 54", "8 · 6 = 48", "[7] · 6 = [42]", "[6] · [6] = [36]"], prompt="10·6, 9·6, 8·6 …"))
t.append(felder("m3s-1k-mp-4", "Magisches Päckchen: Was fällt dir auf? Setze fort.", ["5 · 5 = 25", "5 · 6 = 30", "5 · 7 = 35", "5 · [8] = [40]", "[5] · [9] = [45]"], prompt="5·5, 5·6, 5·7 …"))
t.append(felder("m3s-1k-mp-5", "Magisches Päckchen: Was fällt dir auf? Setze fort.", ["80 : 8 = 10", "72 : 8 = 9", "64 : 8 = 8", "[56] : 8 = [7]", "[48] : [8] = [6]"], prompt="80:8, 72:8, 64:8 …"))
L.append(lesson("Magische Päckchen", "✨", t))

t = []
for i, (expr, steps) in enumerate([
    ("3 · 4 + 5 · 2", ["= [12] + [10]", "= [22]"]),
    ("20 − 3 · 4", ["= 20 − [12]", "= [8]"]),
    ("6 · 5 + 18 : 3", ["= [30] + [6]", "= [36]"]),
    ("40 : 8 + 7 · 3", ["= [5] + [21]", "= [26]"]),
    ("50 − 6 · 7 + 4", ["= 50 − [42] + 4", "= [12]"]),
    ("9 · 9 − 36 : 4", ["= [81] − [9]", "= [72]"]),
    ("8 + 2 · 8 − 10", ["= 8 + [16] − 10", "= [14]"]),
    ("7 · 4 − 2 · 9", ["= [28] − [18]", "= [10]"]),
]):
    t.append(felder(f"m3s-1k-kette-{i}", "Punkt vor Strich: Rechne zuerst mal und geteilt, dann plus und minus.", [expr] + steps, prompt=expr))
L.append(lesson("Punkt vor Strich", "⚫", t))

t = []
for i, (word, items) in enumerate([
    ("PIRAT", [("6 · 7", 42), ("9 · 4", 36), ("8 · 8", 64), ("7 · 5", 35), ("6 · 9", 54)]),
    ("SONNE", [("4 · 8", 32), ("7 · 7", 49), ("6 · 8", 48), ("8 · 6", 48), ("9 · 3", 27)]),
    ("MATHE", [("56 : 7", 8), ("45 : 9", 5), ("36 : 6", 6), ("63 : 9", 7), ("72 : 8", 9)]),
]):
    key = {}
    for (_, r), l in zip(items, word):
        assert key.get(str(r), l) == l
        key[str(r)] = l
    # falsche Ergebnisse, die oft vorkommen, bekommen andere Buchstaben
    for (_, r), l in zip(items, "KUXLB"):
        for d in (-1, 1):
            if str(r + d) not in key:
                key[str(r + d)] = l
                break
    t.append({"kind": "kontrolle", "id": uid(f"m3s-1k-wort-{i}"), "items": [list(x) for x in items], "key": key,
              "prompt": "Lösungswort: " + ", ".join(a for a, _ in items), "answer": word})
L.append(lesson("Lösungswort", "🔤", t))

t = []
for i, (items, extra) in enumerate([
    ([("7 · 8", 56), ("6 · 6", 36), ("9 · 5", 45), ("4 · 7", 28), ("3 · 8", 24)], 63),
    ([("42 : 7", 6), ("81 : 9", 9), ("32 : 4", 8), ("35 : 5", 7), ("18 : 6", 3)], 4),
    ([("8 · 9", 72), ("6 · 7", 42), ("5 · 8", 40), ("9 · 6", 54), ("7 · 7", 49)], 48),
]):
    pool = sorted([r for _, r in items] + [extra])
    t.append({"kind": "kontrolle", "id": uid(f"m3s-1k-rest-{i}"), "items": [list(x) for x in items], "pool": pool, "extra": extra,
              "prompt": "Eine Zahl bleibt übrig: " + ", ".join(a for a, _ in items), "answer": str(extra)})
L.append(lesson("Eine Zahl bleibt übrig", "🧩", t))
L.append(test(14))
units["k3-1x1-knobeln"] = unit("m3-1x1-knobeln", "Einmaleins knobeln", "🔺", "#c2255c", L)

# ================= 6. Zahlenmauern =================
L = []


def mauer_rows(base):
    rows = [list(base)]
    while len(rows[0]) > 1:
        r = rows[0]
        rows.insert(0, [r[j] + r[j + 1] for j in range(len(r) - 1)])
    return rows


def mauer(i, base, hide, task=None, lines=None, prompt=None):
    rows = mauer_rows(base)
    out = [[f"?{v}" if (r, j) in hide else str(v) for j, v in enumerate(row)] for r, row in enumerate(rows)]
    t = {"kind": "mauer", "id": uid(i), "rows": out, "prompt": prompt or ("Zahlenmauer " + " ".join(map(str, base))), "answer": " / ".join(" ".join(map(str, r)) for r in rows)}
    if task:
        t["task"] = task
    if lines:
        t["lines"] = lines
    return t


# 3 Reihen: Zeile 0 = oben, 2 = unten
t = [mauer(f"m3s-zm-oben-{'-'.join(map(str, b))}", b, {(0, 0), (1, 0), (1, 1)}) for b in [(12, 15, 9), (23, 18, 14), (31, 9, 26), (17, 24, 8)]]
t += [mauer(f"m3s-zm-unten-{'-'.join(map(str, b))}", b, h) for b, h in [((14, 16, 21), {(2, 0), (1, 1), (0, 0)}), ((25, 13, 19), {(2, 2), (1, 0), (0, 0)}), ((8, 27, 15), {(2, 1), (1, 1), (0, 0)}), ((32, 11, 24), {(2, 0), (2, 2), (0, 0)})]]
for x in t[4:]:
    x["task"] = "Hier fehlen auch Steine unten. Rechne rückwärts mit Minus."
L.append(lesson("Zahlenmauern rechnen", "🧱", t))

t = [mauer(f"m3s-zm-mitte-{'-'.join(map(str, b))}", b, h, task="Nur oben und unten stehen Zahlen. Finde die Steine in der Mitte.")
     for b, h in [((15, 20, 12), {(1, 0), (1, 1), (2, 1)}), ((24, 13, 30), {(1, 0), (1, 1), (2, 1)}), ((18, 26, 11), {(1, 0), (1, 1), (2, 1)})]]
t += [mauer(f"m3s-zm-vier-{'-'.join(map(str, b))}", b, h, task="Eine große Mauer mit vier Reihen.") for b, h in [((5, 8, 6, 9), {(0, 0), (1, 0), (1, 1), (2, 0), (2, 1), (2, 2)}), ((12, 7, 10, 4), {(0, 0), (1, 0), (1, 1), (2, 0), (2, 2), (3, 1)}), ((3, 11, 9, 14), {(0, 0), (1, 1), (2, 0), (2, 2), (3, 1)})]]
L.append(lesson("Steine in der Mitte", "🏗️", t))

t = []
for k, (b1, b2, d, what) in enumerate([
    ((2, 3, 4), (3, 4, 5), 4, "Alle drei Basiszahlen werden um 1 größer."),
    ((10, 20, 30), (10, 21, 30), 2, "Nur die mittlere Basiszahl wird um 1 größer."),
    ((5, 6, 7), (6, 6, 7), 1, "Nur die linke Basiszahl wird um 1 größer."),
]):
    t.append(mauer(f"m3s-zm-muster-{k}a", b1, {(0, 0), (1, 0), (1, 1)}, task="Rechne die Mauer aus. Gleich kommt eine zweite!"))
    t.append(mauer(f"m3s-zm-muster-{k}b", b2, {(0, 0), (1, 0), (1, 1)}, task="Jetzt die zweite Mauer. Vergleiche mit der ersten!"))
    z1, z2 = mauer_rows(b1)[0][0], mauer_rows(b2)[0][0]
    assert z2 - z1 == d
    t.append(ch(f"m3s-zm-muster-{k}q", what + " Was passiert mit der Zielzahl oben?", f"Sie wird um {d} größer", [f"Sie wird um {x} größer" for x in (1, 2, 4)] + ["Sie bleibt gleich"],
                prompt=f"{' '.join(map(str, b1))} → {' '.join(map(str, b2))}", keepOrder=True,
                explain=f"Zielzahl vorher {z1}, jetzt {z2}: {d} mehr. " + ("Die mittlere Zahl zählt doppelt, die äußeren einfach: 1 + 2 + 1 = 4." if d == 4 else "Die mittlere Zahl steckt in beiden Steinen darüber, deshalb zählt sie doppelt." if d == 2 else "Eine äußere Zahl steckt nur in einem Stein darüber, sie zählt einfach.")))
L.append(lesson("Muster entdecken", "🔎", t))
L.append(test(10))
units["k3-zahlenmauern"] = unit("m3-zahlenmauern", "Zahlenmauern und Muster", "🧱", "#d9480f", L)

for name, u in units.items():
    with open(f"{OUT}/{name}.json", "w", encoding="utf-8") as f:
        json.dump(u, f, ensure_ascii=False, indent=1)
    print(name, sum(len(l.get("tasks", [])) for l in u["lessons"]), "Aufgaben")
