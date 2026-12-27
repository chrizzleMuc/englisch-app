# Mehr Übungen für Deutsch 1. Klasse (2026-12-27).
# Hängt an die vorhandenen Lektionen in inhalte/deutsch/k1-*.json noch einmal so viele neue
# Beispiele an (IDs beginnen mit "k1x-"), als eigene Extra-Lektionen hinten in der Einheit
# (siehe werkzeug/k1_extra.py). Mehrfach ausführbar (alte k1x-Aufgaben werden ersetzt).
# Eigene Wörter und Sätze, nichts aus Büchern kopiert.
import json, random, re, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k1_extra import make_extra_lessons

BASE = sys.argv[1] if len(sys.argv) > 1 else "inhalte/deutsch"
R = random.Random(2712)

def slug(s):
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

# Wort, Bild, Silben (mit ·), Artikel
W = {}
for line in """
Mund 👄 Mund der
Maske 🎭 Mas·ke die
Mantel 🧥 Man·tel der
Mädchen 👧 Mäd·chen das
Magnet 🧲 Ma·gnet der
Mama 👩 Ma·ma die
Arm 💪 Arm der
Esel 🫏 E·sel der
Erdbeere 🍓 Erd·bee·re die
Erde 🌍 Er·de die
Laterne 🏮 La·ter·ne die
Lolli 🍭 Lol·li der
Laub 🍂 Laub das
Tasse ☕ Tas·se die
Teddy 🧸 Ted·dy der
Trommel 🥁 Trom·mel die
Trompete 🎺 Trom·pe·te die
Traktor 🚜 Trak·tor der
Tanne 🌲 Tan·ne die
Torte 🎂 Tor·te die
Rad 🚲 Rad das
Raupe 🐛 Rau·pe die
Regenbogen 🌈 Re·gen·bo·gen der
Reh 🦌 Reh das
Rucksack 🎒 Ruck·sack der
Salz 🧂 Salz das
Saft 🥤 Saft der
Suppe 🥣 Sup·pe die
Sonnenblume 🌻 Son·nen·blu·me die
Waage ⚖️ Waa·ge die
Weintrauben 🍇 Wein·trau·ben die
Wasser 💧 Was·ser das
Nuss 🥜 Nuss die
Nadel 🪡 Na·del die
Schwein 🐷 Schwein das
Schokolade 🍫 Scho·ko·la·de die
Schneemann ⛄ Schnee·mann der
Schlitten 🛷 Schlit·ten der
Schule 🏫 Schu·le die
Schmetterling 🦋 Schmet·ter·ling der
Eichhörnchen 🐿️ Eich·hörn·chen das
Kuh 🐮 Kuh die
Katze 🐱 Kat·ze die
Käse 🧀 Kä·se der
Kerze 🕯️ Ker·ze die
Kürbis 🎃 Kür·bis der
Keks 🍪 Keks der
Kirsche 🍒 Kir·sche die
Kamera 📷 Ka·me·ra die
Baum 🌳 Baum der
Biene 🐝 Bie·ne die
Birne 🍐 Bir·ne die
Brot 🍞 Brot das
Besen 🧹 Be·sen der
Bett 🛏️ Bett das
Boot ⛵ Boot das
Bein 🦵 Bein das
Brokkoli 🥦 Brok·ko·li der
Drachen 🪁 Dra·chen der
Igel 🦔 I·gel der
Fisch 🐟 Fisch der
Sonne 🌞 Son·ne die
Hund 🐶 Hund der
Socke 🧦 So·cke die
Pilz 🍄 Pilz der
Hase 🐰 Ha·se der
Ohr 👂 Ohr das
Roboter 🤖 Ro·bo·ter der
Telefon ☎️ Te·le·fon das
Tulpe 🌷 Tul·pe die
Radio 📻 Ra·di·o das
Brezel 🥨 Bre·zel die
Melone 🍉 Me·lo·ne die
Banane 🍌 Ba·na·ne die
Rakete 🚀 Ra·ke·te die
Tiger 🐯 Ti·ger der
Lupe 🔍 Lu·pe die
Tomate 🍅 To·ma·te die
Uhu 🦉 U·hu der
""".strip().splitlines():
    w, e, s, a = line.split()
    W[w] = {"pic": e, "syl": s.split("·"), "art": a}

PICS = [v["pic"] for v in W.values()]
def other_pics(ans, k=2):
    o = [p for p in PICS if p != ans]; R.shuffle(o); return o[:k]

def anlaut(prefix, word, letters):
    first = "Sch sch" if word.startswith("Sch") else "Ei ei" if word.startswith("Ei") else f"{word[0]} {word[0].lower()}"
    o = [x for x in letters if x != first]; R.shuffle(o)
    opts = [first] + o[:2]; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Womit fängt das Wort an?", "prompt": word, "pic": W[word]["pic"], "say": f"{word}. Womit fängt {word} an?", "options": opts, "answer": first, "bigOptions": True}

def lies(prefix, word, silben=False):
    p = " · ".join(W[word]["syl"]) if silben else word
    opts = [W[word]["pic"]] + other_pics(W[word]["pic"]); R.shuffle(opts)
    t = "Lies Silbe für Silbe. Welches Bild passt?" if silben else "Lies das Wort. Welches Bild passt?"
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": t, "prompt": p, "say": t, "options": opts, "answer": W[word]["pic"], "picOptions": True}

def klatsch(prefix, word):
    n = len(W[word]["syl"])
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Wie viele Silben? Klatsch mit!", "prompt": word, "pic": W[word]["pic"], "say": f"{word}. Wie viele Silben hat {word}? Klatsch mit!", "options": ["👏", "👏👏", "👏👏👏", "👏👏👏👏"] if n > 3 else ["👏", "👏👏", "👏👏👏"], "keepOrder": True, "answer": "👏" * n, "picOptions": True}

VOK = "aeiou"
def erste(prefix, word):
    s = W[word]["syl"][0]
    m = re.match(r"([^aeiouäöü]*)([aeiouäöü])(.*)", s, re.I)
    wrong = []
    for v in VOK:
        if v != m.group(2).lower():
            x = m.group(1) + v + m.group(3)
            wrong.append(x)
    R.shuffle(wrong); opts = [s] + wrong[:2]; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Mit welcher Silbe fängt das Wort an?", "prompt": word, "pic": W[word]["pic"], "say": f"{word}. Mit welcher Silbe fängt {word} an?", "options": opts, "answer": s, "bigOptions": True}

SYLS = ["se", "te", "ne", "le", "de", "ma", "re", "ze", "pe", "ra", "be", "fe"]
def endsilbe(prefix, word):
    sy = W[word]["syl"]; ans = sy[-1].lower()
    o = [x for x in SYLS if x != ans]; R.shuffle(o); opts = [ans] + o[:2]; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Welche Silbe fehlt?", "prompt": "".join(sy[:-1]) + " _", "pic": W[word]["pic"], "showText": True, "say": f"{word}. Welche Silbe fehlt?", "options": opts, "answer": ans, "bigOptions": True}

def luecke_lr(prefix, word, i):
    sy = W[word]["syl"]; ans = sy[i]
    rev = ans[::-1]
    if i == 0: rev = rev[0].upper() + rev[1:].lower()
    if rev == ans: return None
    show = " ".join("__" if j == i else x for j, x in enumerate(sy))
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Welche Silbe fehlt?", "prompt": show, "say": f"{word}. Welche Silbe fehlt? Lies von links nach rechts.", "options": [ans, rev], "answer": ans, "pic": W[word]["pic"], "showText": True, "bigOptions": True, "explain": f"{word}: {word}. Lies immer von links nach rechts."}

def herum(prefix, word):
    low = word.lower()
    cands = {low[::-1], low[1:] + low[0], low[-1] + low[:-1]}
    if len(low) > 3: cands.add(low[0] + low[2] + low[1] + low[3:])
    cands = sorted(c[0].upper() + c[1:] for c in cands if c != low)
    R.shuffle(cands); opts = [word] + cands[:2]; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Welches Wort passt zum Bild?", "prompt": word, "say": "Welches Wort passt zum Bild? Lies genau von links nach rechts.", "options": opts, "answer": word, "pic": W[word]["pic"], "bigOptions": True}

def ein(prefix, word):
    a = "eine" if W[word]["art"] == "die" else "ein"
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "ein oder eine?", "prompt": f"_ {word}", "pic": W[word]["pic"], "showText": True, "say": f"{word}. Heißt es ein oder eine?", "options": ["ein", "eine"], "answer": a, "keepOrder": True, "bigOptions": True}

def lk(prefix, word, lang):
    v = re.search(r"[aeiouäöü]", word, re.I).group(0).lower()
    syl = "-".join(W[word]["syl"])
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Sprich das Wort langsam. Klingt der erste Selbstlaut lang oder kurz?", "prompt": word, "pic": W[word]["pic"], "showText": True, "say": f"{word}. Klingt der erste Selbstlaut lang oder kurz?", "options": ["lang", "kurz"], "answer": "lang" if lang else "kurz", "keepOrder": True, "bigOptions": True, "explain": f"{syl}: Das {v} klingt {'lang' if lang else 'kurz'}."}

def reim(prefix, word, pic, ans, wrong):
    opts = [ans] + wrong; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{slug(word)}", "task": "Was reimt sich?", "prompt": word, "pic": pic, "showText": True, "say": f"Was reimt sich auf {word}?", "options": opts, "answer": ans, "bigOptions": True}

def satz_bild(prefix, satz, pic):
    opts = [pic] + other_pics(pic); R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{slug(satz)[:30]}", "task": "Lies den Satz. Welches Bild passt?", "prompt": satz, "say": "Lies den Satz. Welches Bild passt?", "options": opts, "answer": pic, "picOptions": True}

def bild_satz(prefix, k, satz, pic, falsch):
    opts = [satz] + falsch; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{k}", "task": "Welcher Satz passt zum Bild?", "prompt": satz, "pic": pic, "say": "Welcher Satz passt zum Bild?", "options": opts, "answer": satz}

def wahl(prefix, k, satz, a, b, ans, say, explain):
    return {"kind": "choice", "id": f"{prefix}{k}", "task": f"{a} oder {b}?" if "___" in satz and a in ("ist",) else "Was passt in die Lücke?", "prompt": satz, "say": say, "options": [a, b], "keepOrder": True, "answer": ans, "bigOptions": True, "explain": explain}

def nicht(prefix, k, letter, good, bad):
    L = letter.split()[0]
    opts = [W[g]["pic"] for g in good] + [W[bad]["pic"]]; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{k}", "task": f"Welches Bild fängt NICHT mit {L} an?", "prompt": letter, "say": f"Welches Bild fängt nicht mit {L} an?", "options": opts, "answer": W[bad]["pic"], "picOptions": True, "explain": f"{bad} fängt mit {bad[0]} an. {good[0]} und {good[1]} fangen mit {L} an."}

def gleich(prefix, syl, other):
    rev = syl[::-1]; opts = [syl, rev, other]; R.shuffle(opts)
    return {"kind": "choice", "id": f"{prefix}{syl}", "task": "Finde die gleiche Silbe!", "prompt": syl, "say": "Schau genau. Wo steht die gleiche Silbe? Achte auf den ersten Buchstaben.", "options": opts, "answer": syl, "bigOptions": True}

L1 = ["M m", "I i", "U u", "O o", "A a", "E e", "L l", "T t", "R r", "S s"]
L2 = L1 + ["W w", "D d", "N n", "Sch sch", "Ei ei", "K k", "B b"]

P = "k1x-"
EXTRA = {
    ("k1-anlaute.json", "M, I und U"): [anlaut(P + "an-", w, ["M m", "I i", "U u", "A a", "O o"]) for w in ["Mund", "Maske", "Mantel", "Mädchen", "Magnet", "Mama", "Igel", "Uhu"] if True][:8],
    ("k1-anlaute.json", "O, A und E"): [anlaut(P + "an-", w, ["O o", "A a", "E e", "U u", "I i"]) for w in ["Arm", "Esel", "Erdbeere", "Erde", "Ohr"]],
    ("k1-anlaute.json", "L und T"): [anlaut(P + "an-", w, ["L l", "T t", "M m", "A a", "O o"]) for w in ["Laterne", "Lolli", "Laub", "Tasse", "Teddy", "Trommel", "Trompete", "Traktor", "Tanne", "Torte", "Lupe"]],
    ("k1-anlaute.json", "R und S"): [anlaut(P + "an-", w, ["R r", "S s", "T t", "L l", "M m"]) for w in ["Rad", "Raupe", "Regenbogen", "Reh", "Rucksack", "Salz", "Saft", "Suppe", "Sonnenblume", "Roboter"]],
    ("k1-anlaute.json", "Was passt nicht?"): [
        nicht(P + "an-nicht-", 0, "M m", ["Mund", "Maske"], "Tasse"), nicht(P + "an-nicht-", 1, "T t", ["Teddy", "Tanne"], "Salz"),
        nicht(P + "an-nicht-", 2, "R r", ["Rad", "Reh"], "Mantel"), nicht(P + "an-nicht-", 3, "S s", ["Saft", "Suppe"], "Laterne"),
        nicht(P + "an-nicht-", 4, "E e", ["Esel", "Erde"], "Arm"), nicht(P + "an-nicht-", 5, "L l", ["Lolli", "Laub"], "Raupe"),
        nicht(P + "an-nicht-", 6, "T t", ["Trommel", "Torte"], "Magnet"),
        nicht(P + "an-nicht-", 7, "M m", ["Mantel", "Mädchen"], "Rucksack")],
    ("k1-anlaute.json", "Was passt nicht? 2"): [
        nicht(P + "an-nicht2-", 0, "R r", ["Regenbogen", "Rucksack"], "Tanne"), nicht(P + "an-nicht2-", 1, "S s", ["Salz", "Sonnenblume"], "Esel"),
        nicht(P + "an-nicht2-", 2, "L l", ["Laterne", "Lupe"], "Trompete"), nicht(P + "an-nicht2-", 3, "T t", ["Tasse", "Traktor"], "Lolli"),
        nicht(P + "an-nicht2-", 4, "M m", ["Magnet", "Mama"], "Saft"), nicht(P + "an-nicht2-", 5, "E e", ["Erdbeere", "Esel"], "Mund"),
        nicht(P + "an-nicht2-", 6, "R r", ["Raupe", "Rad"], "Suppe")],
    ("k1-buchstaben2.json", "W und D"): [anlaut(P + "b2-", w, ["W w", "D d", "M m", "N n", "B b"]) for w in ["Waage", "Weintrauben", "Wasser", "Drachen", "Wasser"][:4]],
    ("k1-buchstaben2.json", "N und Sch"): [anlaut(P + "b2-", w, ["N n", "Sch sch", "S s", "M m", "W w"]) for w in ["Nuss", "Nadel", "Schwein", "Schokolade", "Schneemann", "Schlitten", "Schule", "Schmetterling"]],
    ("k1-buchstaben2.json", "Ei, K und B"): [anlaut(P + "b2-", w, ["Ei ei", "K k", "B b", "D d", "E e"]) for w in ["Eichhörnchen", "Kuh", "Katze", "Käse", "Kerze", "Kürbis", "Keks", "Kirsche", "Kamera", "Baum", "Biene", "Birne", "Brot", "Besen", "Bett", "Boot"]],
    ("k1-buchstaben2.json", "D oder B?"): [
        {"kind": "choice", "id": f"{P}b2-db-{slug(w)}", "task": "D oder B? Was hörst du am Anfang?", "prompt": "_" + w[1:], "pic": W[w]["pic"], "showText": True, "say": f"{w}. Hörst du D oder B?", "options": ["D", "B"], "answer": w[0], "keepOrder": True, "bigOptions": True}
        for w in ["Baum", "Drachen", "Biene", "Brot", "Boot", "Bein"]],
    ("k1-lesen.json", "Lesen 1"): [lies(P + "le-", w) for w in ["Esel", "Mama", "Tasse", "Arm", "Melone", "Lupe", "Rakete", "Ohr", "Tiger"]],
    ("k1-lesen.json", "Lesen 2"): [lies(P + "le-", w) for w in ["Salz", "Erde", "Roboter", "Telefon", "Tulpe", "Laterne", "Mantel", "Lolli"]],
    ("k1-lesen.json", "ist oder sind"): [
        {"kind": "choice", "id": f"{P}is-{k}", "task": "ist oder sind?", "prompt": s, "say": s.replace("___", "…") + " Ist oder sind?", "options": ["ist", "sind"], "keepOrder": True, "answer": a, "bigOptions": True, "explain": "Einer: ist. Mehrere: sind."}
        for k, (s, a) in enumerate([("Der Esel ___ im Stall.", "ist"), ("Die Tomaten ___ rot.", "sind"), ("Mama ___ im Auto.", "ist"), ("Tim und Mia ___ am Meer.", "sind"), ("Der Teller ___ leer.", "ist"),
                                    ("Die Tiger ___ im Zoo.", "sind"), ("Oma ___ müde.", "ist"), ("Die Rosen ___ im Garten.", "sind"), ("Lea ___ am Tor.", "ist"), ("Die Melonen ___ reif.", "sind")])],
    ("k1-lesen.json", "Silben lesen 1"): [lies(P + "sl-", w, True) for w in ["Esel", "Mama", "Tasse", "Melone", "Tulpe", "Laterne", "Mantel", "Lolli"]],
    ("k1-lesen.json", "Silben lesen 2"): [lies(P + "sl-", w, True) for w in ["Banane", "Regenbogen", "Trompete", "Käse", "Kamera", "Kürbis", "Schokolade", "Brezel", "Radio"]],
    ("k1-lesen.json", "Welcher Satz passt?"): [bild_satz(P + "sz-", k, s, p, f) for k, (s, p, f) in enumerate([
        ("Der Esel ist müde.", "🫏", ["Die Tasse ist leer.", "Mama ist am Meer."]),
        ("Mama trinkt Tee.", "☕", ["Der Esel ist müde.", "Die Lupe ist rot."]),
        ("Die Melone ist reif.", "🍉", ["Opa ist im Auto.", "Der Mantel ist warm."]),
        ("Die Tomate ist rot.", "🍅", ["Die Melone ist reif.", "Der Tiger schläft."]),
        ("Der Tiger schläft.", "🐯", ["Die Tomate ist rot.", "Lea malt eine Rose."]),
        ("Der Mantel ist warm.", "🧥", ["Der Tiger schläft.", "Die Rakete ist laut."]),
        ("Die Rakete ist laut.", "🚀", ["Der Mantel ist warm.", "Mama trinkt Tee."]),
        ("Lea malt eine Rose.", "🌹", ["Die Rakete ist laut.", "Der Roboter tanzt."]),
        ("Der Roboter tanzt.", "🤖", ["Lea malt eine Rose.", "Das Telefon klingelt."]),
        ("Das Telefon klingelt.", "☎️", ["Der Roboter tanzt.", "Die Tulpe ist gelb."]),
        ("Die Tulpe ist gelb.", "🌷", ["Das Telefon klingelt.", "Der Esel ist müde."]),
        ("Die Laterne leuchtet.", "🏮", ["Die Tulpe ist gelb.", "Die Melone ist reif."]),
        ("Der Lolli ist süß.", "🍭", ["Die Laterne leuchtet.", "Der Tiger schläft."])])],
    ("k1-lesen2.json", "Welche Silbe fehlt?"): [endsilbe(P + "l2-end-", w) for w in ["Esel", "Tulpe", "Kerze", "Birne", "Tasse", "Käse", "Nadel", "Lolli"]],
    ("k1-lesen2.json", "Welche Silbe fehlt? 2"): [endsilbe(P + "l2-end-", w) for w in ["Besen", "Kamera", "Mantel", "Trommel", "Brezel", "Laterne", "Kürbis", "Suppe"]],
    ("k1-lesen2.json", "Wörter lesen"): [lies(P + "l2-les-", w) for w in ["Baum", "Biene", "Brot", "Boot", "Bett", "Bein", "Besen", "Kuh", "Katze", "Käse", "Kerze", "Keks"]],
    ("k1-lesen2.json", "Wörter lesen 2"): [lies(P + "l2-les-", w) for w in ["Kirsche", "Schwein", "Schule", "Schneemann", "Schlitten", "Nuss", "Nadel", "Waage", "Wasser", "Drachen", "Eichhörnchen", "Schmetterling"]],
    ("k1-lesen2.json", "Reimwörter"): [reim(P + "l2-reim-", w, p, a, f) for w, p, a, f in [
        ("Baum", "🌳", "Traum", ["Bett", "Kuh"]), ("Kuh", "🐮", "Schuh", ["Kerze", "Brot"]), ("Nuss", "🥜", "Bus", ["Nase", "Tisch"]),
        ("Tasse", "☕", "Kasse", ["Tanne", "Torte"]), ("Katze", "🐱", "Tatze", ["Kette", "Käse"]), ("Igel", "🦔", "Spiegel", ["Esel", "Insel"]),
        ("Sonne", "🌞", "Tonne", ["Sand", "Suppe"]), ("Hund", "🐶", "Mund", ["Hand", "Hut"]), ("Fisch", "🐟", "Tisch", ["Fuß", "Fass"]),
        ("Socke", "🧦", "Glocke", ["Sack", "Suppe"]), ("Brot", "🍞", "rot", ["Bett", "braun"])]],
    ("k1-lesen2.json", "ein oder eine?"): [ein(P + "l2-ein-", w) for w in ["Kuh", "Brot", "Katze", "Bett", "Biene", "Boot", "Kerze", "Schwein", "Birne", "Bein", "Tomate", "Telefon", "Brezel", "Käse", "Kirsche", "Keks"]],
    ("k1-lesen2.json", "Lang oder kurz?"): [lk(P + "l2-lk-", w, l) for w, l in [
        ("Biene", True), ("Tasse", False), ("Besen", True), ("Käse", True), ("Brezel", True), ("Teddy", False), ("Igel", True),
        ("Esel", True), ("Kerze", False), ("Lolli", False), ("Kürbis", False), ("Hase", True), ("Sonne", False), ("Pilz", False)]],
    ("k1-lesen2.json", "Sätze lesen"): [satz_bild(P + "l2-satz-", s, p) for s, p in [
        ("Die Kuh frisst Gras.", "🐮"), ("Das Boot ist auf dem See.", "⛵"), ("Die Katze schläft.", "🐱"), ("Der Schneemann hat eine Nase.", "⛄"),
        ("Das Brot ist frisch.", "🍞"), ("Die Biene fliegt zur Blume.", "🐝"), ("Wir fahren Schlitten.", "🛷"), ("Der Kürbis ist dick.", "🎃"),
        ("Das Schwein ist im Stall.", "🐷"), ("Die Kerze brennt.", "🕯️"), ("Der Drachen fliegt hoch.", "🪁"), ("Das Eichhörnchen sammelt Nüsse.", "🐿️")]],
    ("k1-leserichtung.json", "Gleiche Silbe finden"): [gleich(P + "lr-gleich-", s, o) for s, o in [("mo", "mu"), ("om", "on"), ("lu", "la"), ("ul", "ol"), ("el", "et"), ("le", "li"), ("ri", "ra"), ("ir", "is"), ("ta", "te"), ("at", "an")]],
    ("k1-leserichtung.json", "Welche Silbe fehlt? 1"): [x for x in [luecke_lr(P + "lr-gap-", w, i) for w, i in [("Esel", 1), ("Tulpe", 0), ("Radio", 1), ("Roboter", 1), ("Telefon", 1), ("Banane", 1), ("Kamera", 1), ("Lolli", 1)]] if x],
    ("k1-leserichtung.json", "Welche Silbe fehlt? 2"): [x for x in [luecke_lr(P + "lr-gap-", w, i) for w, i in [("Mantel", 0), ("Melone", 2), ("Rakete", 2), ("Tomate", 2), ("Laterne", 1), ("Trompete", 1), ("Regenbogen", 1), ("Tiger", 0), ("Erde", 0)]] if x],
    ("k1-leserichtung.json", "am oder ma? im oder mi?"): [
        {"kind": "choice", "id": f"{P}lr-satz-{k}", "task": "Was passt in die Lücke?", "prompt": s, "say": f"Was passt in die Lücke? {a[0]} oder {a[1]}?", "options": list(a), "answer": a[0], "keepOrder": True, "bigOptions": True,
         "explain": f"„{a[0]}“: zuerst {a[0][0]}, dann m. Von links nach rechts lesen."}
        for k, (s, a) in enumerate([("Der Fisch ist ___ Wasser.", ("im", "mi")), ("Mama ist ___ Telefon.", ("am", "ma")), ("Der Teddy liegt ___ Bett.", ("im", "mi")),
                                    ("Wir sitzen ___ Tisch.", ("am", "ma")), ("Die Kuh ist ___ Stall.", ("im", "mi")), ("Das Boot ist ___ Ufer.", ("am", "ma")),
                                    ("Oma ist ___ Garten.", ("im", "mi")), ("Lea wartet ___ Tor.", ("am", "ma")), ("Der Esel ist ___ Stall.", ("im", "mi")),
                                    ("Tim steht ___ Fenster.", ("am", "ma")), ("Die Raupe sitzt ___ Laub.", ("im", "mi")), ("Der Rucksack hängt ___ Haken.", ("am", "ma"))])],
    ("k1-leserichtung.json", "Richtig herum lesen"): [herum(P + "lr-wort-", w) for w in ["Esel", "Arm", "Ohr", "Rad", "Salz", "Erde", "Tulpe", "Mantel", "Rakete", "Roboter", "Laterne", "Telefon", "Tasse", "Saft", "Lolli"]],
    ("k1-silben.json", "Klatschen 1"): [klatsch(P + "kl-", w) for w in ["Baum", "Kerze", "Brot", "Katze", "Schokolade", "Kuh", "Tasse", "Esel", "Laterne", "Bett", "Kamera", "Nuss", "Suppe", "Trompete"]],
    ("k1-silben.json", "Klatschen 2"): [klatsch(P + "kl-", w) for w in ["Biene", "Salz", "Regenbogen", "Kürbis", "Boot", "Erdbeere", "Teddy", "Keks", "Brokkoli", "Schwein", "Melone", "Schmetterling", "Rad", "Mantel", "Sonnenblume", "Hund"]],
    ("k1-silben.json", "Erste Silbe"): [erste(P + "as-", w) for w in ["Tasse", "Torte", "Teddy", "Tanne", "Radio", "Raupe", "Rucksack", "Suppe", "Sonne", "Socke", "Mama", "Mantel", "Maske", "Lolli", "Laterne", "Melone"]],
}

for fn in sorted({k[0] for k in EXTRA}):
    path = os.path.join(BASE, fn)
    u = json.load(open(path, encoding="utf-8"))
    u["lessons"] = [l for l in u["lessons"] if "extra" not in l]
    for l in u["lessons"]:
        ts = [t for t in l.get("tasks", []) if not t["id"].startswith(P)]
        ex = EXTRA.get((fn, l["title"]))
        if ex is None: continue
        old = {(t.get("prompt"), t.get("answer")) for t in ts}
        ids = {t["id"] for t in ts}
        add = []
        for t in ex:
            if (t.get("prompt"), t.get("answer")) in old or t["id"] in ids: continue
            assert all(o for o in t["options"]) and t["answer"] in t["options"], t
            old.add((t.get("prompt"), t.get("answer"))); ids.add(t["id"]); add.append(t)
        l["tasks"] = ts + add[:len(ts)]
        print(fn, l["title"], len(ts), "+", len(add[:len(ts)]))
    make_extra_lessons(u, lambda t: t["id"].startswith(P))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(u, f, ensure_ascii=False, indent=1)
