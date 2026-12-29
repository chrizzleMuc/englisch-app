# Erzeugt Deutsch 3. Klasse für Nathans Probe „Wir wiederholen fleißig!“ (Dezember 2026, Version 48):
#   k3-lernwoerter2.json   Lernwörter 2 (zählen, fühlen, fahren, der Stuhl, führen, sehr, der Zahn, nehmen, kehren, rühren,
#                          mehr, die Zahl, der Lehrer, die Lehrerin, wohnen, wählen), Verben beugen (du nimmst!),
#                          Fehlersuche zum Diktat „Ein besonderes Schulprojekt“
#   k3-probe-wiederholen.json  Probe-Training wie das Übersichtsblatt der Lehrerin: stummes h, Auslautverhärtung,
#                          Adjektive steigern (Tabelle + Lückentext), Wortstamm und Wortfamilie, Krönchenaufgabe
# Nur Wörter aus Nathans Unterricht (Lernwörter 1+2, Hefteinträge, Arbeitsblätter, Rechtschreibheft S. 49–51).
# Alle Sätze selbst geschrieben. Nichts auf Zeit.
# JSON nicht von Hand ändern, sondern hier und neu erzeugen: python3 werkzeug/gen_deutsch_probe.py
# JSON nicht von Hand ändern, sondern hier und neu erzeugen: python3 werkzeug/gen_deutsch_texte2.py
import json, re, sys, unicodedata

OUT = sys.argv[1] if len(sys.argv) > 1 else "inhalte/deutsch"
ids = set()


def slug(s):
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:28]


def uid(i):
    i = i.rstrip("-")
    n, k = i, 2
    while n in ids:
        n = f"{i}-{k}"; k += 1
    ids.add(n)
    return n


def ch(p, task, prompt, options, answer, explain=None, keep=True, **kw):
    assert answer in options, (prompt, answer, options)
    t = {"kind": "choice", "id": uid(f"{p}-{slug(prompt)}"), "task": task, "prompt": prompt, "options": options, "answer": answer, "bigOptions": True}
    if keep: t["keepOrder"] = True
    if explain: t["explain"] = explain
    t.update(kw)
    return t


def ty(p, task, prompt, answer, also=None, **kw):
    t = {"kind": "type", "id": uid(f"{p}-{slug(prompt + ' ' + answer)}"), "task": task, "prompt": prompt, "answer": answer}
    if also: t["also"] = list(also)
    t.update(kw)
    return t


def sort(p, task, review, groups, items, **kw):
    assert all(g in groups for _, g in items)
    t = {"kind": "sort", "task": task, "review": review, "groups": groups,
         "items": [{"id": uid(f"{p}-{slug(x)}"), "text": x, "group": g} for x, g in items]}
    t.update(kw)
    return t


def pairs(p, task, review, prs):
    assert len({b for _, b in prs}) == len(prs)
    return {"kind": "pairs", "task": task, "review": review, "pairs": [{"id": uid(f"{p}-{slug(a)}"), "a": a, "b": b} for a, b in prs]}


def order(p, task, tiles, explain=None, **kw):
    t = {"kind": "order", "id": uid(f"{p}-{slug(task + ' ' + tiles[0])}"), "task": task, "tiles": tiles}
    if explain: t["explain"] = explain
    t.update(kw)
    return t


def bildwahl(p, task, options, answer, explain=None):
    assert answer in options
    t = {"kind": "choice", "id": uid(f"{p}-{slug(task + ' ' + answer)}"), "task": task, "prompt": task,
         "options": [f"[[{o}]]" for o in options], "answer": f"[[{answer}]]", "picOptions": True}
    if explain: t["explain"] = explain
    return t


def label(p, task, image, spots, w=400, h=260, extra=()):
    t = {"kind": "label", "id": uid(f"{p}-{slug(task + ' ' + spots[0][2])}"), "task": task, "image": image, "w": w, "h": h,
         "spots": [{"x": x, "y": y, "answer": a, "tx": tx, "ty": ty_} for x, y, a, tx, ty_ in spots]}
    if extra: t["extra"] = list(extra)
    return t


def photo(i, task, show=None):
    t = {"kind": "photo", "id": uid(i), "task": task}
    if show: t["show"] = show
    return t


def lesson(title, icon, tasks=None, mix=False, **kw):
    l = {"title": title, "icon": icon}
    if mix: l["mix"] = True
    if tasks is not None: l["tasks"] = tasks
    l.update(kw)
    return l


def test(n=12):
    return lesson("Test (ohne Zeit)", "🏆", test=True, count=n)


def unit(id_, title, image, color, lessons, **kw):
    u = {"id": id_, "type": "schule", "title_de": title, "image": image, "color": color}
    u.update(kw)
    u["lessons"] = lessons
    return u


def save(name, u):
    json.dump(u, open(f"{OUT}/{name}", "w"), ensure_ascii=False, indent=1)
    n = sum(len(l.get("tasks", [])) for l in u["lessons"])
    print(f"{name}: {len(u['lessons'])} Lektionen, {n} Aufgaben")



def syl(p, word, answer):
    return {"kind": "syllables", "id": uid(f"{p}-sy-{slug(word)}"), "word": word, "answer": answer}


import random
rnd = random.Random(48)


def mix3(right, wrongs):
    o = [right] + list(wrongs)
    rnd.shuffle(o)
    return o


# =====================================================================================
# A) Lernwörter 2
# =====================================================================================
p = "d3-lw2"
LW2 = ["zählen", "fühlen", "fahren", "der Stuhl", "führen", "sehr", "der Zahn", "nehmen",
       "kehren", "rühren", "mehr", "die Zahl", "der Lehrer", "die Lehrerin", "wohnen", "wählen"]
# richtig, falsch 1 (ohne h), falsch 2
RS = [("zählen", "zälen", "zählenn"), ("fühlen", "fülen", "fühllen"), ("fahren", "faren", "fahrn"),
      ("der Stuhl", "der Stul", "der Stuhll"), ("führen", "füren", "führn"), ("sehr", "ser", "seer"),
      ("der Zahn", "der Zan", "der Zaan"), ("nehmen", "nemen", "nehmmen"), ("kehren", "keren", "keeren"),
      ("rühren", "rüren", "rührren"), ("mehr", "mer", "meer"), ("die Zahl", "die Zal", "die Zaal"),
      ("der Lehrer", "der Lerer", "der Leerer"), ("die Lehrerin", "die Lererin", "die Lehrerinn"),
      ("wohnen", "wonen", "woonen"), ("wählen", "wälen", "wählenn")]
# Achtung: „Meer“ und „leer“ sind echte Wörter, deshalb nicht als falsche Schreibung für mehr/Lehrer.
RS = [(r, a, b) for r, a, b in RS]
RS[10] = ("mehr", "mer", "mehrr")
RS[12] = ("der Lehrer", "der Lerer", "der Lehrerr")
SY = [("zählen", "zäh-len"), ("fühlen", "füh-len"), ("fahren", "fah-ren"), ("führen", "füh-ren"), ("nehmen", "neh-men"),
      ("kehren", "keh-ren"), ("rühren", "rüh-ren"), ("Lehrer", "Leh-rer"), ("Lehrerin", "Leh-re-rin"), ("wohnen", "woh-nen"), ("wählen", "wäh-len")]
MZ = [("der Stuhl", "Stühle"), ("der Zahn", "Zähne"), ("die Zahl", "Zahlen"), ("der Lehrer", "Lehrer"), ("die Lehrerin", "Lehrerinnen")]
PERS = ["ich", "du", "er/sie/es", "wir", "ihr", "sie"]
BEUGE = {
    "nehmen": ["nehme", "nimmst", "nimmt", "nehmen", "nehmt", "nehmen"],
    "fahren": ["fahre", "fährst", "fährt", "fahren", "fahrt", "fahren"],
    "zählen": ["zähle", "zählst", "zählt", "zählen", "zählt", "zählen"],
    "fühlen": ["fühle", "fühlst", "fühlt", "fühlen", "fühlt", "fühlen"],
    "führen": ["führe", "führst", "führt", "führen", "führt", "führen"],
    "kehren": ["kehre", "kehrst", "kehrt", "kehren", "kehrt", "kehren"],
    "rühren": ["rühre", "rührst", "rührt", "rühren", "rührt", "rühren"],
    "wohnen": ["wohne", "wohnst", "wohnt", "wohnen", "wohnt", "wohnen"],
    "wählen": ["wähle", "wählst", "wählt", "wählen", "wählt", "wählen"],
}
BEUGE_FRAGEN = [("nehmen", 0), ("nehmen", 1), ("nehmen", 2), ("nehmen", 4), ("fahren", 1), ("fahren", 2), ("fahren", 4),
                ("zählen", 1), ("fühlen", 2), ("führen", 1), ("kehren", 2), ("rühren", 4), ("wohnen", 1), ("wählen", 2), ("wählen", 4)]

# Fehlersuche zum Diktat „Ein besonderes Schulprojekt“ (statt Lückentext: Christin 2026-12-29, Nathan kennt den
# Text nicht auswendig, Lücken waren nicht eindeutig). Je Satz genau ein falsch geschriebenes Wort {falsch|richtig}.
FEHLERSATZ = [
    "Der {Lerer|Lehrer} spricht mit der Klasse über den Frieden.",
    "Er erzählt auch kurz vom {Kriek|Krieg}.",
    "Dann {fürt|führt} er die Kinder in den Kunstraum.",
    "Die Kinder {wälen|wählen} bunte Farben aus.",
    "Sie {rüren|rühren} die Farben in kleinen Bechern zusammen.",
    "{Jemant|Jemand} schreibt die schönsten Gedanken auf ein großes Blatt.",
    "Ein Junge versucht, {blint|blind} ein Bild zu malen.",
    "Danach {zält|zählt} die Klasse alle Bilder.",
    "Jeder stellt sein Kunstwerk auf einen {Stul|Stuhl}.",
    "Alle möchten noch {mer|mehr} über den Frieden lernen.",
    "Die {Lererin|Lehrerin} hilft beim Malen.",
    "Wir {nemen|nehmen} einen dicken Pinsel.",
    "Die Bilder sind {ser|sehr} schön geworden.",
    "Die Kinder {fülen|fühlen} sich froh und stolz.",
    "Zum Schluss {keren|kehren} alle den Boden.",
    "Ein Bild zeigt, wie Menschen friedlich zusammen {wonen|wohnen}.",
    "Auf jedes Bild schreiben wir eine {Zal|Zahl}.",
    "Morgen {faren|fahren} wir mit den Bildern ins Rathaus.",
    "Ein Junge malt einen Hund mit einem großen {Zan|Zahn}.",
]
FCOL = [{"key": "Fehler", "label": "Fehler", "color": "#e07a2e"}]
VERL = {"Krieg": "die Kriege", "Jemand": "jemanden", "blind": "blinde"}


def fehler_mark(s):
    falsch, richtig = re.search(r"\{(\w+)\|(\w+)\}", s).groups()
    text = re.sub(r"\{(\w+)\|\w+\}", r"[\1|Fehler]", s)
    tipp = (f"Verlängern hilft: {VERL[richtig]} → also {richtig}." if richtig in VERL
            else f"Richtig ist: {richtig}. Das ist ein Lernwort mit Dehnungs-h.")
    return {"kind": "mark", "id": uid(f"{p}-fs-{slug(richtig)}"), "task": "Ein besonderes Schulprojekt: Ein Wort ist falsch geschrieben. Tippe es an!",
            "text": text, "colors": FCOL, "explain": tipp}


def fehler_ty(s):
    falsch, richtig = re.search(r"\{(\w+)\|(\w+)\}", s).groups()
    satz = re.sub(r"\{(\w+)\|\w+\}", r"\1", s)
    return ty(p, f"Das Wort „{falsch}“ ist falsch geschrieben. Schreib es richtig.", satz, richtig)


lw2 = [
    lesson("Richtig geschrieben?", "🔍", [
        ch(p, "Welches Wort ist richtig geschrieben?", "Lernwort", mix3(r, (a, b)), r,
           "Lernwörter 2 haben alle ein Dehnungs-h vor l, m, n oder r.", keep=False) for r, a, b in RS[:8]
    ]),
    lesson("Richtig geschrieben? 2", "🔍", [
        ch(p, "Welches Wort ist richtig geschrieben?", "Lernwort ", mix3(r, (a, b)), r,
           "Lernwörter 2 haben alle ein Dehnungs-h vor l, m, n oder r.", keep=False) for r, a, b in RS[8:]
    ]),
    lesson("Silben trennen", "✂️", [syl(p, w, a) for w, a in SY]),
    lesson("Mehrzahl", "✍️", [
        ty(p, "Schreib die Mehrzahl.", w, a, before="die") for w, a in MZ
    ]),
    lesson("Verben beugen", "🧩", [
        ty(p, f"Beuge das Verb „{v}“. Achte auf das h!", f"{PERS[i]} ___ ({v})", BEUGE[v][i], before=PERS[i].split("/")[0])
        for v, i in BEUGE_FRAGEN
    ] + [
        ch(p, "Was ist richtig?", "du ___ (nehmen)", ["nimmst", "nehmst", "nihmst"], "nimmst",
           "Bei nehmen ist es besonders: du nimmst, er nimmt. Da fällt das h weg und es kommt mm."),
        ch(p, "Was ist richtig?", "er ___ (nehmen)", ["nimmt", "nehmt", "nimt"], "nimmt",
           "er nimmt mit mm und ohne h."),
        ch(p, "Was ist richtig?", "ihr ___ (nehmen)", ["nehmt", "nimmt", "nemt"], "nehmt",
           "ihr nehmt: hier bleibt das h."),
        ch(p, "Was ist richtig?", "du ___ (fahren)", ["fährst", "fahrst", "färst"], "fährst",
           "fahren → du fährst, er fährt: aus a wird ä, das h bleibt."),
    ], regel="verben-personalformen"),
    lesson("Wortarten", "🗂️", [
        sort(p, "Ordne die Lernwörter nach Wortarten.", "Welche Wortart ist das?", ["Nomen", "Verben", "andere Wörter"], [
            ("Stuhl", "Nomen"), ("zählen", "Verben"), ("sehr", "andere Wörter"), ("Zahn", "Nomen"), ("führen", "Verben"), ("mehr", "andere Wörter")]),
        sort(p, "Ordne die Lernwörter nach Wortarten.", "Welche Wortart ist das?", ["Nomen", "Verben"], [
            ("Lehrerin", "Nomen"), ("kehren", "Verben"), ("Zahl", "Nomen"), ("wählen", "Verben"), ("Lehrer", "Nomen"), ("rühren", "Verben")]),
    ]),
    lesson("ABC", "🔤", [
        ch(p, "Welches Wort kommt im ABC zuerst?", " · ".join(t), list(t), sorted(t, key=lambda w: w.lower().replace("ä", "a").replace("ü", "u"))[0])
        for t in [("wohnen", "fahren", "rühren"), ("Zahn", "sehr", "kehren"), ("mehr", "Lehrer", "nehmen"),
                  ("fühlen", "führen", "fahren"), ("Zahl", "Zahn", "zählen"), ("wählen", "wohnen", "Stuhl")]
    ]),
    lesson("Fehler finden: Ein besonderes Schulprojekt", "🔍", [fehler_mark(s) for s in FEHLERSATZ[:10]]),
    lesson("Fehler finden: Ein besonderes Schulprojekt 2", "🔍", [fehler_mark(s) for s in FEHLERSATZ[10:]]),
    lesson("Fehler verbessern", "✏️", [fehler_ty(s) for s in FEHLERSATZ[::2]]),
    lesson("Ins Heft", "✏️", [
        photo("d3-lw2-foto1", "Schreib jedes Lernwort in deiner schönsten Schrift und markiere die schwierigen Stellen mit Buntstift. Mach ein Foto!", show=LW2),
        photo("d3-lw2-foto2", "Beuge drei Verben aus den Lernwörtern mit ich, du, er/sie/es, wir, ihr, sie. Nimm auch nehmen! Mach ein Foto!",
              show=["ich nehme, du nimmst, er nimmt …", "ich zähle, du zählst …", "ich fahre, du fährst …"]),
    ]),
    lesson("Test", "⭐", test=True, count=14),
]
save("k3-lernwoerter2.json", unit("d3-lernwoerter2", "Lernwörter 2", "📗", "#2e8b57", lw2))

# =====================================================================================
# B) Probe-Training „Wir wiederholen fleißig!“
# =====================================================================================
p = "d3-pw"
# stummes h: (Wort mit Lücke, richtiges Wort, h?)
H = [("Za_n", "Zahn", 1), ("Fa_ne", "Fahne", 1), ("Stu_l", "Stuhl", 1), ("Wo_nung", "Wohnung", 1), ("Za_l", "Zahl", 1), ("So_n", "Sohn", 1),
     ("fa_ren", "fahren", 1), ("fü_len", "fühlen", 1), ("ne_men", "nehmen", 1), ("wo_nen", "wohnen", 1), ("zä_len", "zählen", 1),
     ("fü_ren", "führen", 1), ("se_r", "sehr", 1), ("ke_ren", "kehren", 1), ("rü_ren", "rühren", 1), ("me_r", "mehr", 1),
     ("Le_rer", "Lehrer", 1), ("wä_len", "wählen", 1),
     ("Schu_le", "Schule", 0), ("Spa_ß", "Spaß", 0), ("To_r", "Tor", 0), ("Qua_l", "Qual", 0), ("quä_len", "quälen", 0),
     ("spa_ren", "sparen", 0), ("Ta_l", "Tal", 0), ("Blu_me", "Blume", 0)]
H_SAETZE = [("Ich fü_le mich heute richtig gut.", "fü_le", "fühle"), ("Papa fä_rt uns zur Schu_le.", "Schu_le", "Schule"),
            ("Wir ne_men heute den Bus.", "ne_men", "nehmen"), ("Der Ball fliegt genau ins To_r.", "To_r", "Tor"),
            ("Ich spa_re für ein neues Fahrrad.", "spa_re", "spare"), ("Mein Za_n wackelt.", "Za_n", "Zahn"),
            ("Lena quä_lt sich mit der Aufgabe.", "quä_lt", "quält"), ("Die Le_rerin lobt die Klasse.", "Le_rerin", "Lehrerin")]

# Auslautverhärtung: (Wort mit Lücke, Auswahl, richtig, Verlängerung)
AUS = [("der Hun_", "d/t", "d", "die Hunde"), ("der Freun_", "d/t", "d", "die Freunde"), ("der Wal_", "d/t", "d", "die Wälder"),
       ("das Fel_", "d/t", "d", "die Felder"), ("das Zel_", "d/t", "t", "die Zelte"), ("der Mon_", "d/t", "d", "die Monde"),
       ("das Hef_", "d/t", "t", "die Hefte"), ("das Kle_d", None, None, None),
       ("der Ber_", "g/k", "g", "die Berge"), ("der Zwer_", "g/k", "g", "die Zwerge"), ("der Köni_", "g/k", "g", "die Könige"),
       ("das Wer_", "g/k", "k", "die Werke"), ("der Krie_", "g/k", "g", "die Kriege"), ("der Ta_", "g/k", "g", "die Tage"),
       ("der Kor_", "b/p", "b", "die Körbe"), ("das Sie_", "b/p", "b", "die Siebe"), ("der Urlau_", "b/p", "b", "die Urlaube"),
       ("er glau_t", "b/p", "b", "glauben"), ("er hu_t", "b/p", "p", "hupen"), ("er schrei_t", "b/p", "b", "schreiben"),
       ("er pie_t", "b/p", "p", "piepen"), ("er schwei_t", "g/k", "g", "schweigen"), ("er trin_t", "g/k", "k", "trinken"),
       ("er fe_t", "g/k", "g", "fegen"), ("lie_", "b/p", "b", "lieber"), ("gel_", "b/p", "b", "gelber"),
       ("hal_", "b/p", "b", "halbe"), ("blin_", "d/t", "d", "blinder"), ("gesun_", "d/t", "d", "gesunder"),
       ("kran_", "g/k", "k", "kranker"), ("klu_", "g/k", "g", "kluger"), ("richti_", "g/k", "g", "richtiger")]
AUS = [a for a in AUS if a[1]]
AUS_SAETZE = [("Am Sonnta_ fahren wir mit dem Rad.", "Sonnta_", "Sonntag"), ("Wir gehen im Wal_ spazieren.", "Wal_", "Wald"),
              ("Der Hun_ liegt im Kor_.", "Kor_", "Korb"), ("Der Köni_ trinkt Tee.", "Köni_", "König"),
              ("Jeman_ sagt, der Krieg ist vorbei.", "Jeman_", "Jemand"), ("Im Urlau_ spielen wir am Strand.", "Urlau_", "Urlaub"),
              ("Die Blume ist gel_.", "gel_", "gelb"), ("Mein Freun_ heißt Maxi.", "Freun_", "Freund")]

# Steigern: Grundstufe, Höherstufe, Höchststufe, weitere richtige Formen
ST = [("dünn", "dünner", "am dünnsten"), ("klein", "kleiner", "am kleinsten"), ("dick", "dicker", "am dicksten"),
      ("traurig", "trauriger", "am traurigsten"), ("groß", "größer", "am größten"), ("weich", "weicher", "am weichsten"),
      ("schnell", "schneller", "am schnellsten"), ("hell", "heller", "am hellsten"), ("schmutzig", "schmutziger", "am schmutzigsten"),
      ("heiß", "heißer", "am heißesten"), ("lustig", "lustiger", "am lustigsten"), ("gesund", "gesünder", "am gesündesten"),
      ("süß", "süßer", "am süßesten"), ("faul", "fauler", "am faulsten"), ("kalt", "kälter", "am kältesten"),
      ("gut", "besser", "am besten"), ("stark", "stärker", "am stärksten"), ("schwer", "schwerer", "am schwersten"),
      ("hoch", "höher", "am höchsten"), ("klug", "klüger", "am klügsten"), ("krank", "kränker", "am kränksten"),
      ("viel", "mehr", "am meisten"), ("schwarz", "schwärzer", "am schwärzesten"), ("teuer", "teurer", "am teuersten"),
      ("wenig", "weniger", "am wenigsten"), ("kurz", "kürzer", "am kürzesten"), ("alt", "älter", "am ältesten"),
      ("warm", "wärmer", "am wärmsten"), ("lang", "länger", "am längsten"), ("schön", "schöner", "am schönsten"),
      ("nah", "näher", "am nächsten")]
ALSO = {"gesünder": ["gesunder"], "am gesündesten": ["am gesundesten"], "nasser": ["nässer"]}
ST_FRAGEN = [(0, 1), (1, 2), (4, 0), (5, 1), (6, 0), (9, 2), (11, 1), (12, 2), (14, 1), (15, 1), (15, 2), (16, 1), (18, 1), (18, 2),
             (19, 1), (20, 0), (21, 1), (21, 2), (22, 1), (23, 1), (25, 2), (26, 1), (27, 2), (30, 1), (30, 2)]
STUFE = ["Grundstufe", "Höherstufe", "Höchststufe"]
# Lückentext: Satz mit Lücke, Adjektiv, richtige Form
ST_SAETZE = [("Max ist ___ als Nathan.", "groß", "größer"), ("Nathan läuft ___ als Max.", "schnell", "schneller"),
             ("Beim Hochsprung springt Lea ___ von allen.", "hoch", "am höchsten"), ("Die 3b ist die ___ Klasse der Schule.", "stark", "stärkste"),
             ("Mittags ist es ___ als am Morgen.", "warm", "wärmer"), ("Der Elefant ist ___ als das Nashorn.", "schwer", "schwerer"),
             ("Die Giraffe ist das ___ Tier im Zoo.", "groß", "größte"), ("Ein Kolibri ist ___ als dein Daumen.", "klein", "kleiner"),
             ("Ben kann ___ tauchen als Lea.", "gut", "besser"), ("Ben isst ___ Pommes als Lea.", "viel", "mehr"),
             ("Das Wasser im Sportbecken ist ___ als im Babybecken.", "kalt", "kälter"), ("Das war der ___ Tag der Ferien!", "schön", "schönste"),
             ("Der Hausmeister ist der ___ Helfer beim Fest.", "alt", "älteste"), ("Im Winter sind die Tage ___ als im Sommer.", "kurz", "kürzer"),
             ("Toms Kakao ist ___ als Idas.", "heiß", "heißer"), ("Lea findet die Rutsche ___ von allen.", "lustig", "am lustigsten")]


def st_falsch(adj, richtig):
    g = next(s for s in ST if s[0] == adj)
    opts = {g[0], g[1], g[2]}
    if richtig.endswith(("ste", "sten")) and not richtig.startswith("am"):
        opts = {g[1], richtig, g[2]}
    opts.add(richtig)
    return sorted(opts, key=lambda x: (len(x), x))


FAM = [(["Spielplatz", "spielen", "Spiegel", "Mitspieler"], "Spiegel", "spiel"),
       (["Maler", "malen", "Malbuch", "Mauer"], "Mauer", "mal"),
       (["Wohnung", "wohnen", "Woche", "Bewohner"], "Woche", "wohn"),
       (["Fahrer", "fahren", "Farbe", "Abfahrt"], "Farbe", "fahr"),
       (["rufen", "Anruf", "Rücken", "Zuruf"], "Rücken", "ruf"),
       (["steigen", "Bergsteiger", "Steine", "einsteigen"], "Steine", "steig"),
       (["schieben", "Schiebetür", "Schiene", "verschieben"], "Schiene", "schieb"),
       (["Freundin", "freundlich", "Freude", "Freundschaft"], "Freude", "freund"),
       (["Lehrer", "Lehrerin", "lehren", "leer"], "leer", "lehr"),
       (["fühlen", "Gefühl", "gefühlvoll", "Füller"], "Füller", "fühl"),
       (["schreiben", "Schreibtisch", "Schrei", "Schreibheft"], "Schrei", "schreib")]

KRONE = [("Der Hund fühlt sich im Wald wohl.", "Der Hunt felt sich im Walt wohl.", "Der Hund fült sich im Walt wol."),
         ("Das Kind fährt mit dem Bus an den Strand.", "Das Kint färt mit dem Bus an den Strant.", "Das Kind fährt mit dem Bus an den Strant."),
         ("Mein Freund wohnt am Rand der Stadt.", "Mein Freunt wont am Rant der Stadt.", "Mein Freund wont am Rand der Stadt."),
         ("Der Zug kommt um zehn Uhr an.", "Der Zuk kommt um zen Ur an.", "Der Zug kommt um zen Uhr an."),
         ("Der König hebt das Geld vom Boden auf.", "Der Könik hept das Gelt vom Boden auf.", "Der König hept das Geld vom Boden auf."),
         ("Im Urlaub fahren wir mit dem Zug ans Meer.", "Im Urlaup faren wir mit dem Zuk ans Meer.", "Im Urlaub faren wir mit dem Zug ans Meer."),
         ("Jemand zählt die Bilder auf dem Stuhl.", "Jemant zält die Bilder auf dem Stul.", "Jemand zählt die Bilder auf dem Stul."),
         ("Der Lehrer führt die Klasse in den Kunstraum.", "Der Lerer fürt die Klasse in den Kunstraum.", "Der Lehrer fürt die Klasse in den Kunstraum.")]
KRONE_TIPP = [("Der Hunt liegt im Korb.", "Hunt", "Hund"), ("Wir faren mit dem Bus.", "faren", "fahren"),
              ("Mein Freunt hat einen Hund.", "Freunt", "Freund"), ("Wir zälen die Stühle.", "zälen", "zählen"),
              ("Der Zwerk wohnt im Wald.", "Zwerk", "Zwerg"), ("Die Lererin lobt uns.", "Lererin", "Lehrerin")]

pw = [
    lesson("Das stumme h", "🤫", [
        ch(p, "Setze ein h ein, wenn es nötig ist.", w, ["h", "kein h"], "h" if h else "kein h",
           f"Richtig: {r}." + ("" if h else " Nach qu, sch, sp, t steht kein h, und nicht jedes lange Wort hat ein h."))
        for w, r, h in H
    ], mix=True, regel="dehnungs-h"),
    lesson("Das stumme h in Sätzen", "✍️", [
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", f"{s} → {w}", a) for s, w, a in H_SAETZE
    ], regel="dehnungs-h"),
    lesson("Auslautverhärtung", "📏", [
        ch(p, "Welcher Buchstabe fehlt? Verlängere das Wort!", w, c.split("/"), r, f"{v} → {w.replace('_', r)}")
        for w, c, r, v in AUS
    ], mix=True, regel="verlaengern"),
    lesson("Auslautverhärtung in Sätzen", "✍️", [
        ty(p, "Verlängere und schreib das Wort richtig.", f"{s} → {w}", a) for s, w, a in AUS_SAETZE
    ], regel="verlaengern"),
    lesson("Adjektive steigern: Tabelle", "📊", [
        ty(p, f"Ergänze die {STUFE[k]}.", f"{ST[i][1] if k == 0 else ST[i][0]} → {STUFE[k]}", ST[i][k],
           **({"also": ALSO[ST[i][k]]} if ST[i][k] in ALSO else {}))
        for i, k in ST_FRAGEN
    ] + [
        ty(p, "Wie heißt die Grundstufe?", "am besten → Grundstufe", "gut"),
        ty(p, "Wie heißt die Grundstufe?", "mehr → Grundstufe", "viel"),
        ty(p, "Wie heißt die Grundstufe?", "am größten → Grundstufe", "groß"),
    ], mix=True, regel="steigern"),
    lesson("Adjektive steigern: Lückentext", "📖", [
        ch(p, f"Setze „{adj}“ in der richtigen Form ein.", s, st_falsch(adj, r), r, keep=False) for s, adj, r in ST_SAETZE
    ], mix=True, regel="steigern"),
    lesson("Wortstamm und Wortfamilie", "🌳", [
        x for ws, odd, stamm in FAM for x in (
            ch(p, "Welches Wort gehört NICHT zur Wortfamilie?", " – ".join(ws), ws, odd,
               f"{odd} sieht nur ähnlich aus. Die anderen haben den Wortstamm {stamm}."),
            ty(p, "Schreib den gemeinsamen Wortstamm.", " – ".join(w for w in ws if w != odd), stamm,
               also=[stamm.capitalize()]),
        )
    ], regel="wortfamilie"),
    lesson("Krönchenaufgabe 👑", "👑", [
        ch(p, "Welcher Satz ist richtig geschrieben?", "Krönchenaufgabe", mix3(r, (a, b)), r, keep=False) for r, a, b in KRONE
    ] + [
        ty(p, "Ein Wort ist falsch. Schreib es richtig.", s, a) for s, w, a in KRONE_TIPP
    ]),
    lesson("Ins Heft", "📒", [
        photo("d3-pw-foto1", "Schreib die richtigen Sätze aus der Krönchenaufgabe schön ins Heft. Mach ein Foto!",
              show=[k[0] for k in KRONE[:4]]),
    ]),
    lesson("Test (ohne Zeit)", "🏆", test=True, count=20),
]
save("k3-probe-wiederholen.json", unit("d3-probe-wdh", "Probe-Training: Wir wiederholen fleißig", "📝", "#c0392b", pw))
