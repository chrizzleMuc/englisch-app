# Erzeugt inhalte/deutsch/k2-*.json (Deutsch 2. Klasse). Eigene Wörter, Sätze und Texte,
# Gliederung nach LehrplanPLUS Bayern Jgst. 1/2 (Inhaltsverzeichnis vom 2026-12-27).
# Wortarten-Farben wie in der Schule: Nomen blau, Verben rot, Adjektive grün, Artikel gelb.
# Vorgelesen wird nur die Arbeitsanweisung (task bzw. say), nie das Wort, das gelesen werden soll.
import json, random, re, sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else "inhalte/deutsch"
R = random.Random(2722)
ids = set()

def slug(s):
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40]

def uid(i):
    assert i not in ids, i
    ids.add(i); return i

def ch(i, task, prompt, options, answer, keep=False, big=True, **kw):
    assert answer in options, (i, answer, options)
    assert len(set(options)) == len(options), (i, options)
    o = list(options)
    if not keep: R.shuffle(o)
    t = {"kind": "choice", "id": uid(i), "task": task, "prompt": prompt, "options": o, "answer": answer}
    if keep: t["keepOrder"] = True
    if big: t["bigOptions"] = True
    t.update(kw); return t

def sort(i, task, review, groups, items):
    return {"kind": "sort", "id": uid(i), "task": task, "review": review, "groups": groups,
            "items": [{"id": uid(f"{i}-{slug(x)}"), "text": x, "group": g} for x, g in items]}

def pairs(i, task, review, prs):
    return {"kind": "pairs", "id": uid(i), "task": task, "review": review, "pairs": [{"id": uid(f"{i}-{slug(a)}"), "a": a, "b": b} for a, b in prs]}

COL = {"Nomen": "#3b6fd8", "Verb": "#e5484d", "Adjektiv": "#1f9d5c", "Artikel": "#f2b705"}
def mark(i, task, text, keys, explain):
    return {"kind": "mark", "id": uid(i), "task": task, "text": text, "colors": [{"key": k, "label": k, "color": COL[k]} for k in keys], "explain": explain}

def build(i, task, tiles, answers, end="."):
    return {"kind": "build", "id": uid(i), "task": task, "tiles": tiles, "answers": answers, "end": end, "hint": "Lies den Satz noch einmal. Klingt er richtig?"}

def syl(i, word, answer):
    assert answer.replace("-", "") == word, (word, answer)
    return {"kind": "syllables", "id": uid(i), "word": word, "answer": answer}

def photo(i, task, show):
    return {"kind": "photo", "id": uid(i), "task": task, "say": task, "show": show}

def lesson(title, icon, tasks=None, draw=None, **kw):
    l = {"title": title, "icon": icon}
    if tasks is not None:
        l["tasks"] = tasks
        if draw and len(tasks) > draw: l["draw"] = draw
    l.update(kw); return l

def test(n=12): return lesson("Test", "⭐", test=True, count=n)
def unit(id_, title, image, color, lessons): return {"id": id_, "type": "schule", "title_de": title, "image": image, "color": color, "lessons": lessons}
units = []

# ---------------- 1. Alle Buchstaben sicher ----------------
L = []
def laut(p, word, pic, gap, ans, opts, task="Welcher Laut fehlt?"):
    return ch(f"{p}{slug(word)}", task, gap, opts, ans, keep=True, pic=pic, showText=True, explain=word)
t = [laut("d2-bu-au-", w, p, g, a, ["au", "eu", "ei"]) for w, p, g, a in [
    ("Haus", "🏠", "H _ s", "au"), ("Maus", "🐭", "M _ s", "au"), ("Baum", "🌳", "B _ m", "au"), ("Auto", "🚗", "_ to", "au"), ("Auge", "👁️", "_ ge", "au"), ("Raupe", "🐛", "R _ pe", "au"),
    ("Eule", "🦉", "_ le", "eu"), ("Feuer", "🔥", "F _ er", "eu"), ("Euro", "💶", "_ ro", "eu"), ("Eis", "🍦", "_ s", "ei"), ("Bein", "🦵", "B _ n", "ei"), ("Eimer", "🪣", "_ mer", "ei"),
    ("Leiter", "🪜", "L _ ter", "ei"), ("Seife", "🧼", "S _ fe", "ei"), ("Eichhörnchen", "🐿️", "_ chhörnchen", "ei"), ("Zaun", "🧱", "Z _ n", "au")] if w != "Zaun"]
L.append(lesson("au, eu oder ei?", "🦉", t, 10))
t = [laut("d2-bu-uml-", w, p, g, a, o) for w, p, g, a, o in [
    ("Käse", "🧀", "K _ se", "ä", ["a", "ä"]), ("Bär", "🐻", "B _ r", "ä", ["a", "ä"]), ("Löwe", "🦁", "L _ we", "ö", ["o", "ö"]), ("Möhre", "🥕", "M _ hre", "ö", ["o", "ö"]),
    ("Tür", "🚪", "T _ r", "ü", ["u", "ü"]), ("Würfel", "🎲", "W _ rfel", "ü", ["u", "ü"]), ("Schlüssel", "🔑", "Schl _ ssel", "ü", ["u", "ü"]), ("Kürbis", "🎃", "K _ rbis", "ü", ["u", "ü"]),
    ("Hase", "🐰", "H _ se", "a", ["a", "ä"]), ("Rose", "🌹", "R _ se", "o", ["o", "ö"]), ("Mütze", "🧢", "M _ tze", "ü", ["u", "ü"]), ("Löffel", "🥄", "L _ ffel", "ö", ["o", "ö"]),
    ("Kuh", "🐮", "K _ h", "u", ["u", "ü"]), ("Käfer", "🪲", "K _ fer", "ä", ["a", "ä"])]]
L.append(lesson("a oder ä, o oder ö, u oder ü?", "🐻", t, 10))
t = [laut("d2-bu-mit-", w, p, g, a, o) for w, p, g, a, o in [
    ("Stern", "⭐", "_ ern", "St", ["St", "Sp", "Sch"]), ("Stuhl", "🪑", "_ uhl", "St", ["St", "Sp", "Sch"]), ("Spaghetti", "🍝", "_ aghetti", "Sp", ["St", "Sp", "Sch"]),
    ("Schaf", "🐑", "_ af", "Sch", ["St", "Sp", "Sch"]), ("Schuh", "👟", "_ uh", "Sch", ["St", "Sp", "Sch"]), ("Pferd", "🐴", "_ erd", "Pf", ["Pf", "F", "P"]),
    ("Apfel", "🍎", "A _ el", "pf", ["pf", "f", "p"]), ("Buch", "📖", "Bu _", "ch", ["ch", "sch", "k"]), ("Kuchen", "🍰", "Ku _ en", "ch", ["ch", "sch", "k"]),
    ("Milch", "🥛", "Mil _", "ch", ["ch", "sch", "k"]), ("Fisch", "🐟", "Fi _", "sch", ["ch", "sch", "s"]), ("Tasche", "🎒", "Ruck _ ack", "s", ["s", "sch", "z"]) ] if w != "Tasche"]
t += [laut("d2-bu-mit-", w, p, g, a, o) for w, p, g, a, o in [
    ("Ring", "💍", "Ri _", "ng", ["ng", "nk", "n"]), ("Zunge", "👅", "Zu _ e", "ng", ["ng", "nk", "n"]), ("Junge", "👦", "Ju _ e", "ng", ["ng", "nk", "n"]),
    ("Fuß", "🦶", "Fu _", "ß", ["ß", "s", "z"]), ("Strauß", "💐", "Strau _", "ß", ["ß", "s", "z"]), ("Taxi", "🚕", "Ta _ i", "x", ["x", "k", "ks"]), ("Hexe", "🧙‍♀️", "He _ e", "x", ["x", "k", "s"])]]
L.append(lesson("St, Sp, Sch, Pf, ch, ng, ß, x", "🔤", t, 12))
L.append(lesson("Ins Heft", "✏️", [photo("d2-bu-heft", "Schreib je eine Reihe in dein Heft: Au au, Eu eu, Ei ei, Ä ä, Ö ö, Ü ü, St st, Sp sp, Pf pf, ß.", ["Au au", "Eu eu", "Ei ei", "Ä ä", "Ö ö", "Ü ü", "St st", "Sp sp", "Pf pf", "ß"])]))
L.append(test(12))
units.append(("k2-buchstaben.json", unit("d2-buchstaben", "Alle Buchstaben sicher", "🔤", "#c2417a", L)))

# ---------------- 2. Das ABC ----------------
L = []
ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
t = []
for k, c in enumerate("BEHKMPSVCGNT"):
    i = ABC.index(c)
    if k % 2: t.append(ch(f"d2-abc-nach-{c}", "Welcher Buchstabe kommt danach?", f"{c} → ?", list(dict.fromkeys([ABC[i + 1], ABC[i - 1], ABC[(i + 2) % 26]])), ABC[i + 1], keep=False))
    else: t.append(ch(f"d2-abc-vor-{c}", "Welcher Buchstabe kommt davor?", f"? ← {c}", list(dict.fromkeys([ABC[i - 1], ABC[i + 1], ABC[i - 2]])), ABC[i - 1]))
for k, s in enumerate(["ABC_E", "FG_IJ", "KL_NO", "PQ_ST", "UV_XY", "D_FGH", "M_OPQ", "R_TUV"]):
    i = s.index("_"); prev = s[i - 1]; ans = ABC[ABC.index(prev) + 1]
    t.append(ch(f"d2-abc-luecke-{k}", "Welcher Buchstabe fehlt im ABC?", " ".join(s).replace("_", "?"), list(dict.fromkeys([ans, ABC[ABC.index(ans) + 2], ABC[ABC.index(ans) - 2]])), ans))
L.append(lesson("ABC-Reihe", "🔤", t, 10))
t = []
for k, ws in enumerate([["Affe", "Bär", "Esel"], ["Hund", "Katze", "Maus"], ["Ball", "Puppe", "Teddy"], ["Apfel", "Birne", "Kirsche"], ["Dose", "Hose", "Rose"], ["Igel", "Löwe", "Zebra"],
                        ["Mond", "Sonne", "Stern"], ["Buch", "Heft", "Stift"], ["Oma", "Opa", "Tante"], ["Fisch", "Gans", "Wal"]]):
    t.append({"kind": "order", "id": uid(f"d2-abc-ord-{k}"), "task": "Ordne die Wörter nach dem ABC. Schau auf den ersten Buchstaben!", "tiles": ws, "explain": " – ".join(ws)})
L.append(lesson("Nach dem ABC ordnen", "📚", t, 6))
L.append(lesson("Ins Heft", "✏️", [photo("d2-abc-heft", "Schreib das ABC in dein Heft, große und kleine Buchstaben: Aa Bb Cc … Zz.", ["Aa Bb Cc Dd", "…", "Ww Xx Yy Zz"])]))
L.append(test(10))
units.append(("k2-abc.json", unit("d2-abc", "Das ABC", "📚", "#7a4fd1", L)))

# ---------------- 3. Lesen üben und verstehen ----------------
L = []
FL = [("Hund", ["Hund", "Mund", "Hand"]), ("Haus", ["Haus", "Maus", "Hase"]), ("Ball", ["Ball", "Bild", "Bell"]), ("Tisch", ["Tisch", "Fisch", "Tasche"]), ("Rose", ["Rose", "Hose", "Rasen"]),
      ("Wolke", ["Wolke", "Wolle", "Welle"]), ("Kerze", ["Kerze", "Kasse", "Katze"]), ("Lampe", ["Lampe", "Lappen", "Puppe"]), ("Blume", ["Blume", "Blatt", "Biene"]), ("Schule", ["Schule", "Schuhe", "Schale"]),
      ("Nase", ["Nase", "Vase", "Nadel"]), ("Sonne", ["Sonne", "Tonne", "Sahne"]), ("Brot", ["Brot", "Boot", "Brett"]), ("Regen", ["Regen", "Rasen", "Rücken"]), ("Fenster", ["Fenster", "Feder", "Finger"]),
      ("Garten", ["Garten", "Gabel", "Karten"]), ("Mantel", ["Mantel", "Mandel", "Nadel"]), ("Winter", ["Winter", "Wunder", "Wiese"])]
L.append(lesson("Blitzlesen", "⚡", [{"kind": "flash", "id": uid(f"d2-le-bl-{slug(w)}"), "task": "Lies das Wort genau. Tipp auf „Gelesen“. Was stand da? Lass dir Zeit!", "word": w, "stay": True, "options": R.sample(o, 3), "answer": w} for w, o in FL], 10))
SB = [("Der Hund spielt mit dem Ball.", "🐶", ["Die Katze schläft im Korb.", "Der Hund frisst einen Knochen."]),
      ("Die Katze schläft im Korb.", "🐱", ["Der Hund spielt mit dem Ball.", "Die Maus läuft weg."]),
      ("Im Winter baut Lea einen Schneemann.", "⛄", ["Im Sommer geht Lea baden.", "Lea malt eine Sonne."]),
      ("Opa liest die Zeitung.", "👴", ["Oma backt einen Kuchen.", "Opa schläft auf dem Sofa."]),
      ("Die Biene fliegt zur Blume.", "🐝", ["Der Schmetterling sitzt auf dem Blatt.", "Die Ameise trägt ein Blatt."]),
      ("Tim fährt mit dem Fahrrad.", "🚲", ["Tim fährt mit dem Bus.", "Tim läuft zur Schule."]),
      ("Es regnet. Mia nimmt den Schirm.", "☂️", ["Die Sonne scheint. Mia hat eine Brille.", "Es schneit. Mia hat eine Mütze."]),
      ("Der Frosch sitzt am Teich.", "🐸", ["Die Ente schwimmt im Teich.", "Der Fisch springt aus dem Wasser."]),
      ("Mama schneidet eine Melone.", "🍉", ["Mama schält einen Apfel.", "Mama kauft Bananen."]),
      ("Der Igel sucht Futter im Laub.", "🦔", ["Das Eichhörnchen klettert auf den Baum.", "Der Hase hoppelt über die Wiese."]),
      ("Die Rakete fliegt zum Mond.", "🚀", ["Das Flugzeug landet.", "Der Ballon fliegt weg."]),
      ("Nathan spielt Trompete.", "🎺", ["Nathan spielt Trommel.", "Nathan singt ein Lied."]),
      ("Die Kuh steht auf der Weide.", "🐮", ["Das Pferd steht im Stall.", "Das Schaf frisst Gras."]),
      ("Eleanor isst ein Eis.", "🍦", ["Eleanor trinkt Saft.", "Eleanor isst eine Brezel."])]
L.append(lesson("Welcher Satz passt zum Bild?", "🖼️", [ch(f"d2-le-sb-{k}", "Lies genau. Welcher Satz passt zum Bild?", s, [s] + f, s, big=False, pic=p) for k, (s, p, f) in enumerate(SB)], 10))
TEXTE = [
    ("Lea hat einen Hund. Er heißt Bello. Bello ist braun und hat lange Ohren. Jeden Morgen geht Lea mit Bello in den Park.",
     [("Wie heißt der Hund?", "Bello", ["Bello", "Lea", "Bruno"]), ("Welche Farbe hat Bello?", "braun", ["braun", "schwarz", "weiß"]), ("Wohin geht Lea mit Bello?", "in den Park", ["in den Park", "in die Schule", "zum See"])]),
    ("Heute ist Tims Geburtstag. Er wird acht Jahre alt. Mama hat einen Schokoladenkuchen gebacken. Am Nachmittag kommen fünf Freunde.",
     [("Wie alt wird Tim?", "acht", ["sieben", "acht", "neun"]), ("Was hat Mama gebacken?", "einen Schokoladenkuchen", ["einen Schokoladenkuchen", "Plätzchen", "einen Apfelkuchen"]), ("Wie viele Freunde kommen?", "fünf", ["drei", "fünf", "acht"])]),
    ("Im Herbst fallen die Blätter von den Bäumen. Der Igel sammelt Laub für sein Nest. Dort schläft er den ganzen Winter.",
     [("Wann fallen die Blätter?", "im Herbst", ["im Frühling", "im Sommer", "im Herbst"]), ("Was sammelt der Igel?", "Laub", ["Laub", "Nüsse", "Steine"]), ("Was macht der Igel im Winter?", "Er schläft.", ["Er schläft.", "Er spielt.", "Er schwimmt."])]),
    ("Mia und Ben gehen in den Zoo. Zuerst sehen sie die Affen. Dann füttern sie die Ziegen. Am Ende essen sie ein Eis.",
     [("Wohin gehen Mia und Ben?", "in den Zoo", ["in den Zoo", "ins Kino", "in den Wald"]), ("Was sehen sie zuerst?", "die Affen", ["die Löwen", "die Affen", "die Ziegen"]), ("Was machen sie am Ende?", "Sie essen ein Eis.", ["Sie essen ein Eis.", "Sie fahren Bus.", "Sie füttern Enten."])]),
    ("Es schneit. Paul zieht seine dicke Jacke an. Er holt den Schlitten aus dem Keller und fährt mit seiner Schwester den Berg hinunter.",
     [("Wie ist das Wetter?", "Es schneit.", ["Es regnet.", "Es schneit.", "Die Sonne scheint."]), ("Was holt Paul aus dem Keller?", "den Schlitten", ["den Ball", "den Schlitten", "das Fahrrad"]), ("Mit wem fährt Paul?", "mit seiner Schwester", ["mit seiner Schwester", "mit Opa", "allein"])]),
    ("Die kleine Raupe frisst und frisst. Sie wird immer dicker. Dann baut sie einen Kokon. Nach ein paar Wochen kommt ein bunter Schmetterling heraus.",
     [("Was macht die Raupe zuerst?", "Sie frisst.", ["Sie fliegt.", "Sie frisst.", "Sie schläft."]), ("Was baut die Raupe?", "einen Kokon", ["ein Nest", "einen Kokon", "eine Höhle"]), ("Was kommt heraus?", "ein Schmetterling", ["ein Käfer", "eine Biene", "ein Schmetterling"])]),
]
t = []
for k, (txt, qs) in enumerate(TEXTE):
    for j, (q, a, o) in enumerate(qs):
        t.append(ch(f"d2-le-text-{k}-{j}", f"Lies den Text. {q}", txt, o, a, keep=True, big=False, say=f"Lies den Text. Dann beantworte die Frage: {q}"))
L.append(lesson("Texte lesen und verstehen", "📖", t, 9))
ST = [("Ein Fisch kann schwimmen.", True), ("Eine Kuh kann fliegen.", False), ("Im Winter ist es kalt.", True), ("Die Sonne scheint in der Nacht.", False), ("Ein Hund hat vier Beine.", True),
      ("Bananen sind blau.", False), ("Mit dem Schirm bleibt man trocken.", True), ("Ein Baum hat Blätter.", True), ("Eis ist heiß.", False), ("Eine Woche hat sieben Tage.", True),
      ("Ein Auto hat Flügel.", False), ("Schnee ist weiß.", True), ("Ein Huhn legt Eier.", True), ("Ein Stein kann sprechen.", False)]
L.append(lesson("Stimmt das?", "🤔", [ch(f"d2-le-st-{k}", "Lies den Satz. Stimmt das?", s, ["✅", "❌"], "✅" if y else "❌", keep=True, big=False, picOptions=True) for k, (s, y) in enumerate(ST)], 10))
L.append(lesson("Ins Heft", "✏️", [photo("d2-le-heft", "Lies einen kurzen Text aus deinem Lesebuch. Schreib einen Satz in dein Heft: Was ist passiert? Male ein Bild dazu.", ["Das ist passiert: …"])]))
L.append(test(12))
units.append(("k2-lesen.json", unit("d2-lesen", "Lesen üben und verstehen", "📖", "#2f8fb0", L)))

# ---------------- 4. Silben ----------------
L = []
SY = ["Ta-fel", "Na-se", "Kat-ze", "Son-ne", "Blu-me", "Bä-cker", "Ham-mer", "Lö-we", "Ba-na-ne", "Scho-ko-la-de", "Fens-ter", "Gar-ten", "Mon-tag", "Ze-bra", "Kro-ko-dil", "Pin-sel",
      "Ap-fel", "Bir-ne", "Schu-le", "Tel-ler", "Kin-der", "Lam-pe", "Ra-sen", "Pup-pe", "Wol-ke", "Fe-der", "Ha-se", "Ka-rot-te", "To-ma-te", "E-le-fant"]
L.append(lesson("Silben trennen", "✂️", [syl(f"d2-sy-{slug(w)}", w.replace("-", ""), w) for w in SY], 10))
t = []
for w in ["Hund", "Ma-ma", "Ba-na-ne", "Tisch", "Scho-ko-la-de", "Fens-ter", "Kro-ko-dil", "Baum", "Pa-pa-gei", "Ha-se", "Re-gen-bo-gen", "Brot", "Lo-ko-mo-ti-ve", "Kin-der-gar-ten", "Ka-rot-te", "Schaf"]:
    n = w.count("-") + 1
    t.append(ch(f"d2-sy-anz-{slug(w)}", "Wie viele Silben hat das Wort? Sprich und schwing mit!", w.replace("-", ""), ["1", "2", "3", "4", "5"], str(n), keep=True))
L.append(lesson("Wie viele Silben?", "👏", t, 10))
t = []
for s, v in [("Ma", "a"), ("Bo", "o"), ("Ti", "i"), ("Ke", "e"), ("Su", "u"), ("Ro", "o"), ("Le", "e"), ("Wa", "a"), ("Fi", "i"), ("Hu", "u"), ("mel", "e"), ("ter", "e"), ("ling", "i"), ("sen", "e")]:
    o = [x for x in "aeiou" if x != v]; R.shuffle(o)
    t.append(ch(f"d2-sy-kern-{slug(s)}", "In jeder Silbe steckt ein Selbstlaut (a, e, i, o, u). Welcher ist es?", s, [v] + o[:2], v))
L.append(lesson("Der Selbstlaut in der Silbe", "🔴", t, 10))
L.append(test(10))
units.append(("k2-silben.json", unit("d2-silben", "Silben", "👏", "#7a4fd1", L)))

# ---------------- 5. Nomen ----------------
L = []
NOM = ["Hund", "Tisch", "Mama", "Blume", "Auto", "Schule", "Baum", "Apfel", "Lehrerin", "Haus", "Ball", "Sonne", "Katze", "Buch"]
NICHT = ["laufen", "schön", "spielen", "groß", "lachen", "klein", "essen", "rot", "schnell", "malen"]
L.append(lesson("Nomen erkennen", "🔵", [sort("d2-no-sort1", "Ist das ein Nomen? Nomen sind Namen für Menschen, Tiere, Pflanzen und Dinge.", "Nomen oder nicht?", ["Nomen", "kein Nomen"], [(w, "Nomen") for w in NOM[:7]] + [(w, "kein Nomen") for w in NICHT[:5]]),
                                             sort("d2-no-sort2", "Ist das ein Nomen? Nomen sind Namen für Menschen, Tiere, Pflanzen und Dinge.", "Nomen oder nicht?", ["Nomen", "kein Nomen"], [(w, "Nomen") for w in NOM[7:]] + [(w, "kein Nomen") for w in NICHT[5:]])]))
ART = [("Hund", "der"), ("Katze", "die"), ("Haus", "das"), ("Baum", "der"), ("Blume", "die"), ("Auto", "das"), ("Tisch", "der"), ("Schule", "die"), ("Buch", "das"), ("Apfel", "der"), ("Sonne", "die"),
       ("Bett", "das"), ("Ball", "der"), ("Tasse", "die"), ("Fenster", "das"), ("Stuhl", "der"), ("Lampe", "die"), ("Schaf", "das"), ("Mond", "der"), ("Nase", "die"), ("Ei", "das"), ("Fisch", "der"), ("Maus", "die"), ("Heft", "das")]
PIC = {"Hund": "🐶", "Katze": "🐱", "Haus": "🏠", "Baum": "🌳", "Blume": "🌷", "Auto": "🚗", "Schule": "🏫", "Buch": "📖", "Apfel": "🍎", "Sonne": "🌞", "Bett": "🛏️", "Ball": "⚽", "Tasse": "☕",
       "Stuhl": "🪑", "Schaf": "🐑", "Mond": "🌙", "Nase": "👃", "Ei": "🥚", "Fisch": "🐟", "Maus": "🐭", "Heft": "📒"}
L.append(lesson("der, die oder das?", "🟡", [ch(f"d2-no-art-{slug(w)}", "Welcher Artikel passt?", f"_ {w}", ["der", "die", "das"], a, keep=True, **({"pic": PIC[w]} if w in PIC else {})) for w, a in ART], 12))
MZ = [("der Hund", "die Hunde"), ("die Katze", "die Katzen"), ("das Haus", "die Häuser"), ("der Baum", "die Bäume"), ("die Blume", "die Blumen"), ("das Auto", "die Autos"), ("der Tisch", "die Tische"),
      ("das Buch", "die Bücher"), ("der Apfel", "die Äpfel"), ("die Maus", "die Mäuse"), ("das Kind", "die Kinder"), ("der Ball", "die Bälle"), ("die Tasse", "die Tassen"), ("das Ei", "die Eier"),
      ("der Stuhl", "die Stühle"), ("die Hand", "die Hände"), ("das Bett", "die Betten"), ("der Vogel", "die Vögel")]
def mz_wrong(e, m):
    w = e.split()[1]
    return list(dict.fromkeys([m, f"die {w}s" if not w.endswith("s") else f"die {w}e", f"die {w}en" if not w.endswith("e") else f"die {w}n" + "e"]))[:3]
t = [ch(f"d2-no-mz-{slug(e)}", "Einzahl und Mehrzahl: Wie heißt die Mehrzahl?", e, list(dict.fromkeys([m] + [x for x in mz_wrong(e, m) if x != m]))[:3], m, big=False) for e, m in MZ]
L.append(lesson("Einzahl und Mehrzahl", "👥", t, 10))
L.append(lesson("Nomen blau anmalen", "🖍️", [
    mark("d2-no-mk-0", "Male alle Nomen blau an!", "Der [Hund|Nomen] spielt mit dem [Ball|Nomen].", ["Nomen"], "Nomen: Hund, Ball"),
    mark("d2-no-mk-1", "Male alle Nomen blau an!", "Die [Katze|Nomen] trinkt [Milch|Nomen].", ["Nomen"], "Nomen: Katze, Milch"),
    mark("d2-no-mk-2", "Male alle Nomen blau an!", "[Mama|Nomen] kauft [Äpfel|Nomen] und [Brot|Nomen].", ["Nomen"], "Nomen: Mama, Äpfel, Brot"),
    mark("d2-no-mk-3", "Male alle Nomen blau an!", "Im [Garten|Nomen] blühen bunte [Blumen|Nomen].", ["Nomen"], "Nomen: Garten, Blumen"),
    mark("d2-no-mk-4", "Male alle Nomen blau an!", "Der [Vogel|Nomen] sitzt auf dem [Dach|Nomen].", ["Nomen"], "Nomen: Vogel, Dach"),
    mark("d2-no-mk-5", "Male alle Nomen blau an!", "[Lea|Nomen] packt ihr [Heft|Nomen] in die [Tasche|Nomen].", ["Nomen"], "Nomen: Lea, Heft, Tasche"),
    mark("d2-no-mk-6", "Male alle Nomen blau an!", "Am [Himmel|Nomen] sind viele [Wolken|Nomen].", ["Nomen"], "Nomen: Himmel, Wolken"),
    mark("d2-no-mk-7", "Male alle Nomen blau an!", "[Opa|Nomen] liest ein [Buch|Nomen] auf dem [Sofa|Nomen].", ["Nomen"], "Nomen: Opa, Buch, Sofa")], 4))
L.append(lesson("Ins Heft", "✏️", [photo("d2-no-heft", "Schreib fünf Nomen mit Artikel in dein Heft und male die Nomen blau an. Zum Beispiel: der Hund.", ["der Hund", "die Katze", "das Haus", "…"])]))
L.append(test(12))
units.append(("k2-nomen.json", unit("d2-nomen", "Nomen", "🔵", "#3b6fd8", L)))

# ---------------- 6. Verben ----------------
L = []
VB = ["laufen", "malen", "singen", "lesen", "spielen", "schlafen", "essen", "trinken", "springen", "lachen", "schreiben", "tanzen"]
NV = ["Hund", "Tisch", "groß", "Blume", "rot", "Ball", "klein", "Schule", "leise", "Apfel"]
L.append(lesson("Verben erkennen", "🔴", [sort("d2-vb-sort1", "Ist das ein Verb? Verben sagen, was jemand tut.", "Verb oder nicht?", ["Verb", "kein Verb"], [(w, "Verb") for w in VB[:6]] + [(w, "kein Verb") for w in NV[:5]]),
                                           sort("d2-vb-sort2", "Ist das ein Verb? Verben sagen, was jemand tut.", "Verb oder nicht?", ["Verb", "kein Verb"], [(w, "Verb") for w in VB[6:]] + [(w, "kein Verb") for w in NV[5:]])]))
GF = [("er spielt", "spielen"), ("sie malt", "malen"), ("du singst", "singen"), ("ich lache", "lachen"), ("er hüpft", "hüpfen"), ("sie tanzt", "tanzen"), ("du baust", "bauen"), ("ich male", "malen"),
      ("er kocht", "kochen"), ("sie lernt", "lernen"), ("du rufst", "rufen"), ("er schwimmt", "schwimmen"), ("sie kauft", "kaufen"), ("ich trinke", "trinken")]
t = []
for f_, g in GF:
    st = g[:-2]
    t.append(ch(f"d2-vb-gf-{slug(f_)}", "Wie heißt die Grundform? Die Grundform endet auf -en.", f_, [g, st + "t", st + "e"] if f_.split()[1] != st + "t" else [g, st + "st", st + "e"], g))
L.append(lesson("Die Grundform", "📗", t, 10))
PF = [("spielen", [("ich", "spiele"), ("du", "spielst"), ("er", "spielt")]), ("malen", [("ich", "male"), ("du", "malst"), ("sie", "malt")]), ("singen", [("ich", "singe"), ("du", "singst"), ("er", "singt")]),
      ("lachen", [("ich", "lache"), ("du", "lachst"), ("sie", "lacht")]), ("kochen", [("ich", "koche"), ("du", "kochst"), ("er", "kocht")]), ("bauen", [("ich", "baue"), ("du", "baust"), ("es", "baut")])]
t = []
for v, fs in PF:
    for p_, f_ in fs:
        t.append(ch(f"d2-vb-pf-{v}-{p_}", f"Welche Form von „{v}“ passt?", f"{p_} ___", [x for _, x in fs], f_, keep=True))
L.append(lesson("ich, du, er", "👤", t, 12))
L.append(lesson("Verben rot anmalen", "🖍️", [
    mark("d2-vb-mk-0", "Male alle Verben rot an!", "Der Hund [bellt|Verb] laut.", ["Verb"], "Verb: bellt"),
    mark("d2-vb-mk-1", "Male alle Verben rot an!", "Lea [malt|Verb] ein Bild.", ["Verb"], "Verb: malt"),
    mark("d2-vb-mk-2", "Male alle Verben rot an!", "Die Kinder [spielen|Verb] und [lachen|Verb].", ["Verb"], "Verben: spielen, lachen"),
    mark("d2-vb-mk-3", "Male alle Verben rot an!", "Opa [liest|Verb] die Zeitung.", ["Verb"], "Verb: liest"),
    mark("d2-vb-mk-4", "Male alle Verben rot an!", "Die Ente [schwimmt|Verb] im Teich.", ["Verb"], "Verb: schwimmt"),
    mark("d2-vb-mk-5", "Male alle Verben rot an!", "Wir [singen|Verb] ein Lied und [tanzen|Verb].", ["Verb"], "Verben: singen, tanzen"),
    mark("d2-vb-mk-6", "Male alle Verben rot an!", "Mama [kocht|Verb] Suppe.", ["Verb"], "Verb: kocht"),
    mark("d2-vb-mk-7", "Male alle Verben rot an!", "Der Vogel [fliegt|Verb] zum Nest.", ["Verb"], "Verb: fliegt")], 4))
L.append(test(12))
units.append(("k2-verben.json", unit("d2-verben", "Verben", "🔴", "#e5484d", L)))

# ---------------- 7. Adjektive ----------------
L = []
ADJ = ["groß", "klein", "rot", "schnell", "laut", "weich", "kalt", "lustig", "süß", "nass", "dick", "hell"]
NA = ["Hund", "laufen", "Tisch", "malen", "Sonne", "lesen", "Ball", "singen", "Haus", "springen"]
L.append(lesson("Adjektive erkennen", "🟢", [sort("d2-ad-sort1", "Ist das ein Adjektiv? Adjektive sagen, wie etwas ist.", "Adjektiv oder nicht?", ["Adjektiv", "kein Adjektiv"], [(w, "Adjektiv") for w in ADJ[:6]] + [(w, "kein Adjektiv") for w in NA[:5]]),
                                              sort("d2-ad-sort2", "Ist das ein Adjektiv? Adjektive sagen, wie etwas ist.", "Adjektiv oder nicht?", ["Adjektiv", "kein Adjektiv"], [(w, "Adjektiv") for w in ADJ[6:]] + [(w, "kein Adjektiv") for w in NA[5:]])]))
L.append(lesson("Gegenteile", "↔️", [pairs("d2-ad-geg1", "Finde das Gegenteil.", "Gegenteile", [("groß", "klein"), ("heiß", "kalt"), ("laut", "leise"), ("schnell", "langsam"), ("hell", "dunkel")]),
                                     pairs("d2-ad-geg2", "Finde das Gegenteil.", "Gegenteile", [("alt", "neu"), ("dick", "dünn"), ("nass", "trocken"), ("hart", "weich"), ("lang", "kurz")]),
                                     pairs("d2-ad-geg3", "Finde das Gegenteil.", "Gegenteile", [("voll", "leer"), ("fröhlich", "traurig"), ("schwer", "leicht"), ("sauber", "schmutzig"), ("süß", "sauer")])]))
WIE = [("Die Zitrone ist ___.", "sauer", ["sauer", "süß", "laut"]), ("Der Schnee ist ___.", "kalt", ["kalt", "heiß", "rot"]), ("Das Feuer ist ___.", "heiß", ["heiß", "nass", "weich"]),
       ("Die Maus ist ___.", "klein", ["klein", "riesig", "laut"]), ("Der Elefant ist ___.", "groß", ["groß", "winzig", "leicht"]), ("Die Schnecke ist ___.", "langsam", ["langsam", "schnell", "laut"]),
       ("Das Kissen ist ___.", "weich", ["weich", "hart", "spitz"]), ("Der Clown ist ___.", "lustig", ["lustig", "traurig", "leise"]), ("Die Erdbeere ist ___.", "rot", ["rot", "blau", "schwarz"]),
       ("Die Nacht ist ___.", "dunkel", ["dunkel", "hell", "bunt"])]
L.append(lesson("Wie ist es?", "🤔", [ch(f"d2-ad-wie-{k}", "Welches Adjektiv passt?", s, o, a) for k, (s, a, o) in enumerate(WIE)], None))
L.append(lesson("Adjektive grün anmalen", "🖍️", [
    mark("d2-ad-mk-0", "Male alle Adjektive grün an!", "Der [kleine|Adjektiv] Hund ist [frech|Adjektiv].", ["Adjektiv"], "Adjektive: kleine, frech"),
    mark("d2-ad-mk-1", "Male alle Adjektive grün an!", "Die Sonne ist [warm|Adjektiv] und [hell|Adjektiv].", ["Adjektiv"], "Adjektive: warm, hell"),
    mark("d2-ad-mk-2", "Male alle Adjektive grün an!", "Lea hat ein [rotes|Adjektiv] Kleid.", ["Adjektiv"], "Adjektiv: rotes"),
    mark("d2-ad-mk-3", "Male alle Adjektive grün an!", "Der Tee ist [heiß|Adjektiv].", ["Adjektiv"], "Adjektiv: heiß"),
    mark("d2-ad-mk-4", "Male alle Adjektive grün an!", "Die [dicke|Adjektiv] Katze schläft.", ["Adjektiv"], "Adjektiv: dicke"),
    mark("d2-ad-mk-5", "Male alle Adjektive grün an!", "Der Zug ist [lang|Adjektiv] und [schnell|Adjektiv].", ["Adjektiv"], "Adjektive: lang, schnell")], 4))
L.append(test(12))
units.append(("k2-adjektive.json", unit("d2-adjektive", "Adjektive", "🟢", "#1f9d5c", L)))

# ---------------- 8. Großschreibung ----------------
L = []
GR = [("der hund bellt.", "hund", ["der", "hund", "bellt"]), ("die katze schläft.", "katze", ["die", "katze", "schläft"]), ("ich esse einen apfel.", "apfel", ["esse", "einen", "apfel"]),
      ("wir gehen in die schule.", "schule", ["gehen", "in", "schule"]), ("mama liest.", "mama", ["mama", "liest"]), ("das auto ist rot.", "auto", ["das", "auto", "rot"]),
      ("lea spielt mit dem ball.", "ball", ["spielt", "mit", "ball"]), ("der vogel singt laut.", "vogel", ["vogel", "singt", "laut"]), ("im garten wächst eine blume.", "blume", ["wächst", "eine", "blume"]),
      ("opa trinkt kaffee.", "kaffee", ["trinkt", "kaffee"])]
L.append(lesson("Nomen schreibt man groß", "🔠", [ch(f"d2-gr-nom-{k}", "Welches Wort ist ein Nomen und wird großgeschrieben?", s, o, a) for k, (s, a, o) in enumerate(GR)], 8))
RS = [("Der Hund spielt im Garten.", ["der Hund spielt im Garten.", "Der hund spielt im garten."]), ("Mia malt eine Sonne.", ["mia malt eine Sonne.", "Mia malt eine sonne."]),
      ("Die Kinder lachen.", ["die Kinder lachen.", "Die kinder lachen."]), ("Wir essen Pizza.", ["wir essen Pizza.", "Wir Essen pizza."]), ("Opa hat einen Hut.", ["opa hat einen Hut.", "Opa hat einen hut."]),
      ("Am Morgen scheint die Sonne.", ["am Morgen scheint die Sonne.", "Am morgen scheint die sonne."]), ("Tim und Ben fahren Rad.", ["tim und Ben fahren Rad.", "Tim und ben fahren rad."]),
      ("Die Katze fängt eine Maus.", ["die Katze fängt eine Maus.", "Die Katze fängt eine maus."])]
L.append(lesson("Richtig geschrieben?", "✅", [ch(f"d2-gr-rs-{k}", "Welcher Satz ist richtig geschrieben? Achte auf den Satzanfang, Namen und Nomen.", "", [a] + w, a, big=False) for k, (a, w) in enumerate(RS)], None))
L.append(lesson("Ins Heft", "✏️", [photo("d2-gr-heft", "Schreib die Sätze richtig in dein Heft: der hund bellt. mia hat eine katze. wir spielen im garten.", ["Der Hund bellt.", "Mia hat eine Katze.", "Wir spielen im Garten."])]))
L.append(test(10))
units.append(("k2-gross.json", unit("d2-gross", "Großschreibung", "🔠", "#d9822b", L)))

# ---------------- 9. Sätze ----------------
L = []
SZ = [("Wie heißt du", "?"), ("Ich heiße Lea", "."), ("Pass auf", "!"), ("Wo wohnst du", "?"), ("Der Hund bellt", "."), ("Hilfe", "!"), ("Kommst du mit", "?"), ("Heute ist Montag", "."),
      ("Wann beginnt die Schule", "?"), ("Das ist toll", "!"), ("Mama kocht Suppe", "."), ("Hast du Hunger", "?"), ("Lauf schnell", "!"), ("Der Ball ist rund", ".")]
L.append(lesson("Punkt, Fragezeichen, Ausrufezeichen", "❗", [ch(f"d2-sz-{slug(s)}", "Welches Zeichen gehört ans Ende?", s + " _", [".", "?", "!"], z, keep=True, explain={".": "Punkt: Der Satz erzählt etwas.", "?": "Fragezeichen: Der Satz fragt etwas.", "!": "Ausrufezeichen: Jemand ruft oder will etwas."}[z]) for s, z in SZ], 10))
SG = [("Der Hund bellt die Katze faucht", "bellt"), ("Lea malt Tim liest", "malt"), ("Es regnet wir bleiben drinnen", "regnet"), ("Opa kocht Oma deckt den Tisch", "kocht"),
      ("Die Sonne scheint der Himmel ist blau", "scheint"), ("Ich habe Hunger ich esse einen Apfel", "Hunger"), ("Wir gehen raus wir spielen Ball", "raus"), ("Der Vogel singt er sitzt im Baum", "singt")]
t = []
for k, (s, a) in enumerate(SG):
    w = s.split(); i = w.index(a)
    t.append(ch(f"d2-sg-{k}", "Hier fehlt ein Punkt. Nach welchem Wort endet der erste Satz?", s, [w[i - 1], a, w[i + 1]], a, keep=True))
L.append(lesson("Wo endet der Satz?", "🔚", t, None))
BS = [(["der Hund", "bellt", "laut"], [["der Hund", "bellt", "laut"]]), (["Lea", "malt", "ein Bild"], [["Lea", "malt", "ein Bild"]]), (["die Katze", "schläft", "im Korb"], [["die Katze", "schläft", "im Korb"], ["im Korb", "schläft", "die Katze"]]),
      (["wir", "spielen", "Fußball"], [["wir", "spielen", "Fußball"], ["Fußball", "spielen", "wir"]]), (["Opa", "liest", "die Zeitung"], [["Opa", "liest", "die Zeitung"], ["die Zeitung", "liest", "Opa"]]),
      (["im Winter", "schneit", "es"], [["im Winter", "schneit", "es"], ["es", "schneit", "im Winter"]]), (["Mama", "kocht", "heute", "Suppe"], [["Mama", "kocht", "heute", "Suppe"], ["heute", "kocht", "Mama", "Suppe"]]),
      (["der Vogel", "fliegt", "zum Nest"], [["der Vogel", "fliegt", "zum Nest"], ["zum Nest", "fliegt", "der Vogel"]])]
L.append(lesson("Sätze bauen", "🧱", [build(f"d2-bs-{k}", "Bau einen Satz aus den Bausteinen!", ti, an) for k, (ti, an) in enumerate(BS)], 5))
L.append(test(10))
units.append(("k2-saetze.json", unit("d2-saetze", "Sätze und Satzzeichen", "❗", "#c2549b", L)))

# ---------------- 10. Rechtschreibung 1: Mitsprechwörter und Endungen ----------------
L = []
EN = [("Messer", "🔪", "er"), ("Leiter", "🪜", "er"), ("Tiger", "🐯", "er"), ("Eimer", "🪣", "er"), ("Feuer", "🔥", "er"), ("Teller", "🍽️", "er"), ("Esel", "🫏", "el"), ("Nadel", "🪡", "el"),
      ("Igel", "🦔", "el"), ("Apfel", "🍎", "el"), ("Würfel", "🎲", "el"), ("Löffel", "🥄", "el"), ("Besen", "🧹", "en"), ("Kuchen", "🍰", "en"), ("Regen", "🌧️", "en"), ("Schlitten", "🛷", "en"),
      ("Mantel", "🧥", "el"), ("Vogel", "🐦", "el"), ("Wasser", "💧", "er"), ("Garten", "🌻", "en")]
L.append(lesson("-er, -el oder -en?", "🔚", [ch(f"d2-rs1-end-{slug(w)}", "Welche Endung fehlt? Sprich das Wort deutlich.", w[:-2] + " _", ["er", "el", "en"], e, keep=True, pic=p, showText=True, explain=w) for w, p, e in EN], 10))
MS = [("Hose", ["Hose", "Hohse", "Hoose"]), ("Tomate", ["Tomate", "Tomatte", "Domate"]), ("Banane", ["Banane", "Bannane", "Panane"]), ("Sofa", ["Sofa", "Sofah", "Soffa"]), ("Lama", ["Lama", "Lahma", "Lamma"]),
      ("Rakete", ["Rakete", "Rackete", "Rakehte"]), ("Salat", ["Salat", "Sallat", "Salaat"]), ("Nase", ["Nase", "Nahse", "Nasse"]), ("Limo", ["Limo", "Liemo", "Limmo"]), ("Pirat", ["Pirat", "Pierat", "Pirrat"]),
      ("Kino", ["Kino", "Kieno", "Kinno"]), ("Hut", ["Hut", "Huht", "Hutt"])]
L.append(lesson("Mitsprechwörter", "🗣️", [ch(f"d2-rs1-mit-{slug(w)}", "Welches Wort ist richtig geschrieben? Sprich langsam mit.", "", o, w) for w, o in MS], 10))
L.append(test(10))
units.append(("k2-rs-endungen.json", unit("d2-rs-endungen", "Rechtschreibung: Endungen", "🔚", "#0f9d76", L)))

# ---------------- 11. Rechtschreibung 2: doppelte Mitlaute, ie, ck, tz ----------------
L = []
DM = [("Ball", "⚽", "ll", "l"), ("Sonne", "🌞", "nn", "n"), ("Tasse", "☕", "ss", "s"), ("Puppe", None, "pp", "p"), ("Teller", "🍽️", "ll", "l"), ("Schiff", "⛵", "ff", "f"), ("Kamm", None, "mm", "m"),
      ("Tanne", "🌲", "nn", "n"), ("Wolle", "🧶", "ll", "l"), ("Brille", "🕶️", "ll", "l"), ("Himmel", None, "mm", "m"), ("Schlüssel", "🔑", "ss", "s"), ("Hase", "🐰", "s", "ss"), ("Rose", "🌹", "s", "ss"),
      ("Nudel", "🍝", "d", "dd"), ("Igel", "🦔", "g", "gg")]
t = []
for w, p, a, b in DM:
    i = w.index(a) if a in w else w.index(b)
    gap = w[:i] + "_" + w[i + len(a):]
    t.append(ch(f"d2-rs2-dm-{slug(w)}", "Ein Mitlaut oder zwei? Kurzer Selbstlaut: oft doppelter Mitlaut.", gap, sorted([a, b], key=len), a, keep=True, **({"pic": p} if p else {}), showText=True, explain=w))
L.append(lesson("Doppelte Mitlaute", "👯", t, 10))
IE = [("Biene", "🐝", True), ("Brief", None, True), ("Spiegel", None, True), ("Tier", None, True), ("Wiese", None, True), ("Fliege", None, True), ("Ziege", None, True), ("Stiefel", None, True),
      ("Fisch", "🐟", False), ("Kind", None, False), ("Tisch", None, False), ("Milch", "🥛", False), ("Ring", "💍", False), ("Pilz", "🍄", False), ("Kiste", None, False), ("Riese", None, True)]
t = []
for w, p, ie in IE:
    gap = w.replace("ie", "_", 1) if ie else w.replace("i", "_", 1)
    t.append(ch(f"d2-rs2-ie-{slug(w)}", "i oder ie? Langes i schreibt man meistens ie.", gap, ["i", "ie"], "ie" if ie else "i", keep=True, **({"pic": p} if p else {}), showText=True, explain=w))
L.append(lesson("i oder ie?", "🐝", t, 10))
CK = [("Zucker", "ck"), ("Socke", "ck"), ("Jacke", "ck"), ("Decke", "ck"), ("Schnecke", "ck"), ("Bäcker", "ck"), ("Katze", "tz"), ("Mütze", "tz"), ("Tatze", "tz"), ("Spatz", "tz"), ("Pfütze", "tz"), ("Blitz", "tz"),
      ("Haken", "k"), ("Kerze", "z"), ("Salz", "z"), ("Pilz", "z")]
t = []
for w, a in CK:
    i = w.rfind(a)
    o = ["ck", "k"] if a in ("ck", "k") else ["tz", "z"]
    t.append(ch(f"d2-rs2-ck-{slug(w)}", "ck oder k? tz oder z? Nach kurzem Selbstlaut: ck und tz.", w[:i] + "_" + w[i + len(a):], o, a, keep=True, explain=w))
L.append(lesson("ck und tz", "🐱", t, 10))
L.append(lesson("Ins Heft", "✏️", [photo("d2-rs2-heft", "Schreib die Wörter in dein Heft und male den kurzen Selbstlaut rot an: Ball, Sonne, Tasse, Zucker, Katze. Den langen Selbstlaut grün: Biene, Tier, Wiese.", ["Ball", "Sonne", "Tasse", "Zucker", "Katze", "Biene", "Tier", "Wiese"])]))
L.append(test(12))
units.append(("k2-rs-mitlaute.json", unit("d2-rs-mitlaute", "Rechtschreibung: ll, ie, ck, tz", "👯", "#0f9d76", L)))

# ---------------- 12. Rechtschreibung 3: Verlängern und ä/äu (Einstieg) ----------------
L = []
VL = [("Hund", "Hunde", "d", "t"), ("Wald", "Wälder", "d", "t"), ("Bild", "Bilder", "d", "t"), ("Hand", "Hände", "d", "t"), ("Kind", "Kinder", "d", "t"), ("Brot", "Brote", "t", "d"), ("Zelt", "Zelte", "t", "d"),
      ("Pferd", "Pferde", "d", "t"), ("Korb", "Körbe", "b", "p"), ("Dieb", "Diebe", "b", "p"), ("Berg", "Berge", "g", "k"), ("Zug", "Züge", "g", "k"), ("Tag", "Tage", "g", "k"),
      ("Mund", "Münder", "d", "t"), ("Kleid", "Kleider", "d", "t")]
L.append(lesson("d oder t? b oder p? g oder k?", "🔍", [ch(f"d2-rs3-vl-{slug(w)}", f"Verlängere das Wort, dann hörst du es: {l}", w[:-len(a)] + "_", sorted([a, b]), a, keep=True, explain=f"{w}, weil: {l}") for w, l, a, b in VL], 10))
AE = [("Bäume", "Baum", "äu"), ("Mäuse", "Maus", "äu"), ("Häuser", "Haus", "äu"), ("Äpfel", "Apfel", "ä"), ("Hände", "Hand", "ä"), ("Bälle", "Ball", "ä"), ("Gläser", "Glas", "ä"), ("Räder", "Rad", "ä"),
      ("Bäcker", "backen", "ä"), ("Träume", "Traum", "äu"), ("Eule", None, "eu"), ("Feuer", None, "eu"), ("Bett", None, "e"), ("Zelt", None, "e")]
t = []
for w, base, a in AE:
    i = w.lower().find(a)
    o = ["äu", "eu"] if a in ("äu", "eu") else ["ä", "e"]
    if i == 0: o = [x.capitalize() for x in o]; a = a.capitalize()
    gap = w[:i] + "_" + w[i + len(a):]
    t.append(ch(f"d2-rs3-ae-{slug(w)}", "ä oder e? äu oder eu? Gibt es ein verwandtes Wort mit a oder au?", gap, o, a, keep=True, explain=f"{w}, weil: {base}" if base else f"{w}: Es gibt kein verwandtes Wort mit a oder au."))
L.append(lesson("ä und äu", "🌳", t, 10))
L.append(test(10))
units.append(("k2-rs-verlaengern.json", unit("d2-rs-verlaengern", "Rechtschreibung: Verlängern und ä/äu", "🔍", "#0f9d76", L)))

# ---------------- 13. Wörter bauen ----------------
L = []
ZW = [("Haus", "Tür", "die Haustür"), ("Schnee", "Mann", "der Schneemann"), ("Apfel", "Baum", "der Apfelbaum"), ("Fuß", "Ball", "der Fußball"), ("Hand", "Schuh", "der Handschuh"), ("Sonne", "Blume", "die Sonnenblume"),
      ("Schul", "Tasche", "die Schultasche"), ("Zahn", "Bürste", "die Zahnbürste"), ("Regen", "Schirm", "der Regenschirm"), ("Feuer", "Wehr", "die Feuerwehr"), ("Kinder", "Garten", "der Kindergarten"),
      ("Baum", "Haus", "das Baumhaus"), ("Vogel", "Nest", "das Vogelnest"), ("Blumen", "Topf", "der Blumentopf")]
t = []
for a, b, c in ZW:
    w = c.split()[1]
    o = list(dict.fromkeys([w, b + a.lower(), w.lower()]))
    t.append(ch(f"d2-wb-zus-{slug(w)}", "Bau ein neues Wort zusammen!", f"{a} + {b}", o, w))
L.append(lesson("Zusammengesetzte Nomen", "🧩", t, 10))
t = []
for a, b, c in ZW:
    art = c.split()[0]
    t.append(ch(f"d2-wb-art-{slug(c)}", "Welcher Artikel passt? Das letzte Wort bestimmt den Artikel.", f"_ {c.split()[1]}", ["der", "die", "das"], art, keep=True, explain=c))
L.append(lesson("Der Artikel", "🟡", t, 10))
WF = [("spielen", "Spielplatz", ["Spiegel", "Spinne"]), ("fahren", "Fahrrad", ["Farbe", "Feder"]), ("backen", "Bäcker", ["Bagger", "Becher"]), ("malen", "Malstift", ["Mantel", "Mehl"]),
      ("lesen", "Lesebuch", ["Lehrer", "Leiter"]), ("schwimmen", "Schwimmbad", ["Schwein", "Schwan"]), ("Schule", "Schüler", ["Schuh", "Schaukel"]), ("Hund", "Hundehütte", ["Hunger", "Hummel"]),
      ("Sonne", "sonnig", ["Sohn", "Sommer"]), ("Wasser", "wässrig", ["Wagen", "warten"])]
L.append(lesson("Wortfamilien", "👨‍👩‍👧", [ch(f"d2-wb-wf-{slug(s)}", "Welches Wort gehört zur Wortfamilie?", s, [a] + o, a, explain=f"{a} gehört zu {s}.") for s, a, o in WF], None))
RM = [("Haus", "Maus", ["Hund", "Hut"]), ("Kanne", "Tanne", ["Kamm", "Kuh"]), ("Bett", "nett", ["Bus", "Ball"]), ("Hose", "Dose", ["Hase", "Hand"]), ("Nacht", "lacht", ["Nase", "nass"]),
      ("Stein", "Bein", ["Stern", "Stuhl"]), ("Wand", "Hand", ["Wurm", "Wind"]), ("Topf", "Kopf", ["Tor", "Tisch"]), ("Rabe", "habe", ["Rad", "Rose"]), ("Kuchen", "suchen", ["Kerze", "Kinder"])]
L.append(lesson("Reimwörter", "🎵", [ch(f"d2-wb-reim-{slug(s)}", "Was reimt sich?", s, [a] + o, a) for s, a, o in RM], None))
L.append(test(10))
units.append(("k2-woerter.json", unit("d2-woerter", "Wörter bauen", "🧩", "#2a9d8f", L)))

# ---------------- 14. Lernwörter Klasse 2 ----------------
# Häufige Wörter für Klasse 1/2. Sobald Eleanor eine Lernwörterliste aus der Schule mitbringt,
# wird diese Liste durch die Schulwörter ersetzt.
L = []
LW = [("Mutter", ["Muter", "Mutta"]), ("Vater", ["Fater", "Vata"]), ("Schule", ["Schuhle", "Schulle"]), ("spielen", ["schpielen", "spilen"]), ("Freund", ["Froind", "Freunt"]),
      ("Fahrrad", ["Farrad", "Fahrad"]), ("Hund", ["Hunt", "Hundt"]), ("Kinder", ["Kinda", "Kinter"]), ("schreiben", ["schraiben", "schreipen"]), ("lesen", ["lesn", "leesen"]),
      ("Baum", ["Baumm", "Boum"]), ("Wasser", ["Waser", "Wassa"]), ("Fenster", ["Fänster", "Fenstr"]), ("Tisch", ["Tiesch", "Tich"]), ("Vogel", ["Fogel", "Vogl"]), ("Sonne", ["Sone", "Zonne"]),
      ("Straße", ["Strase", "Schtraße"]), ("gehen", ["gen", "geen"]), ("Blume", ["Bluhme", "Plume"]), ("Ball", ["Bal", "Pall"]), ("Mädchen", ["Medchen", "Mätchen"]), ("Junge", ["Junke", "Jungge"]),
      ("Winter", ["Winta", "Wintter"]), ("Sommer", ["Somer", "Sommr"]), ("rufen", ["ruffen", "rufn"]), ("Auto", ["Outo", "Autto"]), ("Mittag", ["Mitag", "Mittak"]), ("Woche", ["Wohe", "Wocke"])]
L.append(lesson("Richtig geschrieben?", "📝", [ch(f"d2-lw-{slug(w)}", "Welches Wort ist richtig geschrieben?", "", [w] + o, w) for w, o in LW], 12))
L.append(lesson("Ins Heft", "✏️", [photo("d2-lw-heft", "Schreib diese Lernwörter schön in dein Heft: Mutter, Vater, Schule, Freund, Fahrrad, Wasser, Straße, Mädchen.", ["Mutter", "Vater", "Schule", "Freund", "Fahrrad", "Wasser", "Straße", "Mädchen"])]))
L.append(test(12))
units.append(("k2-lernwoerter.json", unit("d2-lernwoerter", "Lernwörter", "📝", "#d9822b", L)))

os.makedirs(OUT, exist_ok=True)
for fn, u in units:
    with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
        json.dump(u, f, ensure_ascii=False, indent=1)
    n = sum(len(l.get("tasks", [])) for l in u["lessons"])
    print(fn, len(u["lessons"]), "Lektionen", n, "Aufgaben")
