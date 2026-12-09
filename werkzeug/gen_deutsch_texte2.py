# Erzeugt Deutsch 3. Klasse nach Nathans Heft (Einträge vom 26.11. und 2.12.2026, Version 46):
#   k3-briefumschlag.json (Briefumschlag beschriften), k3-ueberarbeiten.json (Korrekturzeichen, Überarbeitungstipps),
#   k3-dehnungs-h.json (Das stumme Dehnungs-h: vor l, m, n, r; kein h nach qu, sch, sp, t; nicht jedes lange Wort)
# Alle Texte und Aufgaben sind selbst geschrieben. Nichts auf Zeit.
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


# =====================================================================================
# 1) Briefumschlag beschriften (Zeichnung "umschlag" aus gen_zeichnungen.py)
# =====================================================================================
p = "d3-brief"
# Nummer (x, y), Begriff, Strich zum Teil (tx, ty) – Bild 400 x 260
TEILE = [(14, 46, "Absender", 52, 44), (386, 120, "Briefmarke", 330, 70), (190, 110, "Poststempel", 272, 72), (386, 200, "Empfänger", 330, 190)]
ADRESSE = [(150, 152, "Vorname", 215, 153), (386, 140, "Nachname", 280, 153), (150, 182, "Straße", 230, 173),
           (386, 172, "Hausnummer", 322, 173), (150, 214, "Postleitzahl", 215, 193), (386, 206, "Ort", 310, 193), (150, 244, "Land", 230, 214)]
brief = [
    lesson("Was steht wo?", "✉️", [
        label(p, "Beschrifte den Briefumschlag! Tipp eine Nummer an und dann das passende Wort.", "umschlag", TEILE),
        ch(p, "Was stimmt?", "Wo klebt die Briefmarke?", ["oben rechts", "oben links", "unten rechts"], "oben rechts"),
        ch(p, "Was stimmt?", "Wo steht der Absender?", ["oben links, klein", "unten rechts, groß", "auf der Briefmarke"], "oben links, klein",
           "Der Absender ist die Person, die den Brief schickt."),
        ch(p, "Was stimmt?", "Wo steht der Empfänger?", ["unten rechts, groß", "oben links, klein", "ganz oben in der Mitte"], "unten rechts, groß",
           "Der Empfänger bekommt den Brief. Seine Adresse steht groß, damit die Post sie gut lesen kann."),
        ch(p, "Was stimmt?", "Wer ist der Absender?", ["wer den Brief schickt", "wer den Brief bekommt", "wer den Brief austrägt"], "wer den Brief schickt"),
        ch(p, "Was stimmt?", "Wer ist der Empfänger?", ["wer den Brief bekommt", "wer den Brief schickt", "der Briefkasten"], "wer den Brief bekommt"),
        ch(p, "Was stimmt?", "Wer macht den Poststempel auf die Briefmarke?", ["die Post", "der Absender", "der Empfänger"], "die Post",
           "Mit dem Stempel zeigt die Post: Diese Briefmarke ist benutzt."),
        bildwahl(p, "Welcher Briefumschlag ist richtig beschriftet?", ["umschlag-marke-falsch", "umschlag-richtig", "umschlag-vertauscht", "umschlag-marke-links"], "umschlag-richtig",
                 "Absender klein oben links, Briefmarke oben rechts, Empfänger groß unten rechts."),
    ], regel="briefumschlag"),
    lesson("Die Adresse", "🏠", [
        label(p, "Beschrifte die Adresse vom Empfänger!", "umschlag", ADRESSE),
        order(p, "Bring die Adresse in die richtige Reihenfolge!", ["Jonas Wagner", "Rosenstraße 18", "93047 Regensburg", "Deutschland"],
              "Zuerst der Name, dann Straße und Hausnummer, dann Postleitzahl und Ort, zuletzt das Land."),
        order(p, "Bring die Adresse in die richtige Reihenfolge!", ["Frau Emma Roth", "Bergstraße 5", "80331 München", "Deutschland"]),
        order(p, "Bring die Adresse in die richtige Reihenfolge!", ["Herr Ali Demir", "Gartenweg 21", "1120 Wien", "Österreich"]),
        ch(p, "Was stimmt?", "Was steht in der Adresse direkt hinter dem Straßennamen?", ["die Hausnummer", "die Postleitzahl", "das Land"], "die Hausnummer"),
        ch(p, "Was stimmt?", "Was steht vor dem Ort?", ["die Postleitzahl", "die Hausnummer", "der Vorname"], "die Postleitzahl"),
        ch(p, "Was stimmt?", "Wie viele Ziffern hat eine Postleitzahl in Deutschland?", ["5", "4", "3"], "5",
           "In Österreich hat die Postleitzahl nur 4 Ziffern, zum Beispiel 1120 Wien."),
        ch(p, "Was stimmt?", "Welche Zeile ist richtig?", ["80331 München", "München 80331", "80331, München"], "80331 München"),
        ch(p, "Was stimmt?", "Welche Zeile ist richtig?", ["Rosenstraße 18", "18 Rosenstraße", "Rosenstraße, 18"], "Rosenstraße 18"),
        ty(p, "Lies die Adresse.", "Lena Huber, Ahornweg 4, 85540 Haar. Wie heißt die Postleitzahl?", "85540"),
        ty(p, "Lies die Adresse.", "Lena Huber, Ahornweg 4, 85540 Haar. Wie heißt der Ort?", "Haar"),
        ty(p, "Lies die Adresse.", "Lena Huber, Ahornweg 4, 85540 Haar. Wie heißt die Hausnummer?", "4"),
    ], regel="briefumschlag"),
    lesson("Briefumschlag zur Einladung", "💌", [
        ch(p, "Ben lädt Susi zur Halloweenparty ein.", "Wer ist der Absender?", ["Ben", "Susi"], "Ben"),
        ch(p, "Ben lädt Susi zur Halloweenparty ein.", "Wessen Adresse steht groß unten rechts?", ["die von Susi", "die von Ben"], "die von Susi"),
        sort(p, "Was gehört zum Absender, was zum Empfänger?", "Ben schickt Susi eine Einladung. Wohin gehört das?", ["Absender (Ben)", "Empfänger (Susi)"], [
            ("Ben Brodar", "Absender (Ben)"), ("Plätterstraße 9", "Absender (Ben)"), ("10115 Berlin", "Absender (Ben)"),
            ("Susi Seifert", "Empfänger (Susi)"), ("Schubertstraße 306", "Empfänger (Susi)"), ("49074 Osnabrück", "Empfänger (Susi)"),
        ]),
        ch(p, "Was stimmt?", "Was fehlt auf diesem Umschlag? Absender: ja. Empfänger: ja. Briefmarke: nein.", ["die Briefmarke", "der Absender", "der Empfänger"], "die Briefmarke"),
        ch(p, "Was stimmt?", "Warum schreibt man den Absender auf den Umschlag?", ["Damit der Brief zurückkommt, wenn er nicht ankommt.", "Damit der Brief schwerer wird.", "Weil es schön aussieht."],
           "Damit der Brief zurückkommt, wenn er nicht ankommt."),
        photo("d3-brief-heft", "Zeichne einen Briefumschlag ins Heft (oder nimm einen echten). Schreib deinen Absender und die Adresse von einem Freund richtig darauf. Mach ein Foto!",
              show=["Absender: oben links, klein", "Briefmarke: oben rechts", "Empfänger: unten rechts, groß", "Name – Straße Hausnummer – Postleitzahl Ort – Land"]),
    ]),
    test(12),
]
save("k3-briefumschlag.json", unit("d3-brief", "Briefumschlag beschriften", "✉️", "#d6453d", brief))

# =====================================================================================
# 2) Texte überarbeiten: Korrekturzeichen und Überarbeitungstipps
# =====================================================================================
p = "d3-ueber"
ZEICHEN = [("R", "Rechtschreibung"), ("Gr", "Grammatik"), ("W", "Wiederholung"), ("A", "Ausdruck"), ("Z", "Zeichensetzung"), ("Sb", "Satzbau")]
ZO = [z for z, _ in ZEICHEN]
BEISPIEL = [  # (Satz mit Fehler, Zeichen, Erklärung)
    ("Wir spielen im Garten Fusball.", "R", "„Fußball“ ist falsch geschrieben."),
    ("Ich freue mich auf dein Besuch.", "Gr", "Richtig: „auf deinen Besuch“."),
    ("Dann essen wir. Dann spielen wir. Dann tanzen wir.", "W", "Dreimal „Dann“ hintereinander."),
    ("Die Party wird voll krass und so.", "A", "Die Wörter passen nicht gut in eine Einladung. Besser: „Die Party wird sehr lustig.“"),
    ("Kommst du zu meiner Feier", "Z", "Am Ende fehlt das Fragezeichen."),
    ("Mitbringen du musst eine Laterne.", "Sb", "Richtig: „Du musst eine Laterne mitbringen.“"),
    ("Liebe Mia ich lade dich ein.", "Z", "Nach der Anrede fehlt das Komma: „Liebe Mia,“"),
    ("Mein Bruder kommen auch.", "Gr", "Richtig: „Mein Bruder kommt auch.“"),
    ("Bitte bring eine Taschenlampe mid.", "R", "Richtig: „mit“ mit t."),
    ("Wir machen dann Sachen mit Laternen.", "A", "„Sachen machen“ ist ungenau. Besser: „Wir basteln Laternen.“"),
    ("Ich habe ein Hund. Mein Hund heißt Bello. Mein Hund ist frech.", "W", "Dreimal „Mein Hund“. Besser: „Er ist frech.“"),
    ("Um 15 Uhr wir treffen uns.", "Sb", "Richtig: „Um 15 Uhr treffen wir uns.“"),
]
TEXTE = {
    "laterne": {"title": "Einladung zum Laternenfest (mit Fehlern)", "lines": [
        "Liebe Mia                                     Z",
        "ich lade dich zu meinem Laternenfest ein.",
        "Es ist am Freitag, den 13. November.",
        "Wir treffen uns um 17 Uhr bei mir im Garten.",
        "Dann basteln wir Laternen. Dann essen   W",
        "wir Würstchen. Dann gehen wir durch die",
        "Straßen. Meine Mama machen Punsch.       Gr",
        "Bitte bring eine Taschenlampe mid.         R",
        "Das wird voll krass.                            A",
        "Sag mir bis Montag, ob du kommst.",
        "Ich freue mich auf dich!",
        "Deine Lena",
    ]},
    "kino": {"title": "Einladung ins Kino", "lines": [
        "Lieber Paul,",
        "ich lade dich zu meinem Geburtstag ein.",
        "Wir gehen zusammen ins Kino.",
        "Wir treffen uns am Samstag, den 5. Dezember,",
        "um 14 Uhr vor dem Kino am Marktplatz.",
        "Bring bitte ein bisschen Taschengeld",
        "für Popcorn mit.",
        "Dein Max",
    ]},
    "garten": {"title": "Einladung zum Gartenfest", "lines": [
        "Liebe Oma,",
        "ich lade dich zu unserem Gartenfest ein.",
        "Wir grillen und spielen Ball.",
        "Bitte bring deinen leckeren Kuchen mit.",
        "Sag mir bis Mittwoch Bescheid, ob du kommst.",
        "Ich freue mich auf dich!",
        "Deine Sophie",
    ]},
}
# Randzeichen der Lehrerin: am Zeilenende als „◀ Z“
TEXTE["laterne"]["lines"] = [re.sub(r"\s{2,}(\w+)$", r"   ◀ \1", l) for l in TEXTE["laterne"]["lines"]]
X = {"text": "laterne"}
ueber = [
    lesson("Die Korrekturzeichen", "🖍️", [
        pairs(p, "Was bedeutet das Korrekturzeichen?", "Was bedeutet dieses Korrekturzeichen?", ZEICHEN),
        ch(p, "Was stimmt?", "Am Rand steht R. Was sollst du tun?", ["Das falsch geschriebene Wort finden, sonst im Wörterbuch nachschauen.", "Den Satz umstellen.", "Ein Komma setzen."],
           "Das falsch geschriebene Wort finden, sonst im Wörterbuch nachschauen."),
        ch(p, "Was stimmt?", "Am Rand steht Gr. Was bedeutet das?", ["In dem Satz ist ein Grammatikfehler.", "Das Wort ist zu groß geschrieben.", "Der Text ist gut."], "In dem Satz ist ein Grammatikfehler."),
        ch(p, "Was stimmt?", "Am Rand steht W. Was sollst du tun?", ["Andere Wörter einsetzen oder den Satz umstellen.", "Das Wort im Wörterbuch suchen.", "Einen Punkt setzen."],
           "Andere Wörter einsetzen oder den Satz umstellen.", "W heißt Wiederholung: Du benutzt kurz hintereinander immer wieder dieselben Wörter."),
        ch(p, "Was stimmt?", "Am Rand steht A. Was bedeutet das?", ["Die Wörter passen hier nicht gut.", "Am Anfang fehlt ein Wort.", "Der Satz ist zu kurz."], "Die Wörter passen hier nicht gut.",
           "A heißt Ausdruck: Überlege, welche Wörter besser passen oder beschreibe die Sache genauer."),
        ch(p, "Was stimmt?", "Am Rand steht Z. Was ist falsch?", ["Ein Punkt, Komma, Frage- oder Ausrufezeichen fehlt oder stimmt nicht.", "Eine Zahl ist falsch.", "Ein Wort ist falsch geschrieben."],
           "Ein Punkt, Komma, Frage- oder Ausrufezeichen fehlt oder stimmt nicht."),
        ch(p, "Was stimmt?", "Am Rand steht Sb. Was sollst du tun?", ["Den Satz so schreiben, dass die Reihenfolge der Wörter stimmt.", "Ein Komma setzen.", "Das Wort großschreiben."],
           "Den Satz so schreiben, dass die Reihenfolge der Wörter stimmt.", "Sb heißt Satzbau."),
    ], regel="korrekturzeichen"),
    lesson("Welches Zeichen passt?", "🔎", [
        ch(p, "Welches Korrekturzeichen schreibt die Lehrerin an den Rand?", s, ZO, z, e) for s, z, e in BEISPIEL
    ], mix=True, regel="korrekturzeichen"),
    lesson("Verbessere den Satz", "✏️", [
        ch(p, "Am Rand steht R. Wie ist es richtig?", "Wir spielen im Garten Fusball.", ["Fußball", "Fusbal", "Fussbal"], "Fußball"),
        ch(p, "Am Rand steht Gr. Wie ist es richtig?", "Mein Bruder kommen auch.", ["Mein Bruder kommt auch.", "Mein Bruder kommst auch.", "Mein Bruder komme auch."], "Mein Bruder kommt auch."),
        ch(p, "Am Rand steht Z. Wie ist es richtig?", "Kommst du zu meiner Feier", ["Kommst du zu meiner Feier?", "Kommst du zu meiner Feier.", "Kommst du, zu meiner Feier"], "Kommst du zu meiner Feier?"),
        ch(p, "Am Rand steht Z. Wie ist es richtig?", "Liebe Mia ich lade dich ein.", ["Liebe Mia, ich lade dich ein.", "Liebe Mia. Ich lade dich ein.", "Liebe, Mia ich lade dich ein."], "Liebe Mia, ich lade dich ein."),
        ch(p, "Am Rand steht Sb. Wie ist es richtig?", "Um 15 Uhr wir treffen uns.", ["Um 15 Uhr treffen wir uns.", "Um 15 Uhr uns wir treffen.", "Wir um 15 Uhr treffen uns."], "Um 15 Uhr treffen wir uns."),
        ch(p, "Am Rand steht W. Was ist besser?", "Ich habe einen Hund. Mein Hund heißt Bello. Mein Hund ist frech.",
           ["Ich habe einen Hund. Er heißt Bello und ist frech.", "Ich habe einen Hund. Mein Hund heißt Bello. Mein Hund ist sehr frech.", "Hund. Bello. Frech."],
           "Ich habe einen Hund. Er heißt Bello und ist frech."),
        ch(p, "Am Rand steht W. Was ist besser?", "Dann essen wir. Dann spielen wir. Dann tanzen wir.",
           ["Zuerst essen wir. Danach spielen wir und zum Schluss tanzen wir.", "Dann essen wir. Dann spielen wir. Dann tanzen wir dann.", "Essen, spielen, tanzen."],
           "Zuerst essen wir. Danach spielen wir und zum Schluss tanzen wir."),
        ch(p, "Am Rand steht A. Was ist besser?", "Die Party wird voll krass und so.", ["Die Party wird bestimmt sehr lustig.", "Die Party wird voll krass.", "Party krass."], "Die Party wird bestimmt sehr lustig."),
    ], mix=True, regel="korrekturzeichen"),
    lesson("Lenas Einladung überarbeiten", "📝", [
        {"kind": "lesen", "text": "laterne", "task": "Lena hat ihre Einladung geschrieben. Die Lehrerin hat Korrekturzeichen an den Rand geschrieben. Lies genau!"},
        ch(p, "Zeile 1: Am Rand steht Z.", "Was fehlt?", ["ein Komma nach „Liebe Mia“", "ein Fragezeichen", "ein Punkt nach „Liebe“"], "ein Komma nach „Liebe Mia“", **X),
        ch(p, "Zeile 5 und 6: Am Rand steht W.", "Welches Wort kommt zu oft?", ["Dann", "wir", "Laternen"], "Dann", "Besser: Zuerst …, danach …, zum Schluss …", **X),
        ch(p, "Zeile 7: Am Rand steht Gr.", "Wie ist es richtig?", ["Meine Mama macht Punsch.", "Meine Mama machst Punsch.", "Meine Mama machen Punschs."], "Meine Mama macht Punsch.", **X),
        ch(p, "Zeile 8: Am Rand steht R.", "Welches Wort ist falsch geschrieben?", ["mid", "Taschenlampe", "bring"], "mid", "Richtig: mit", **X),
        ch(p, "Zeile 9: Am Rand steht A.", "Was passt besser?", ["Das wird bestimmt ein schönes Fest.", "Das wird voll krass und so.", "Krass!"], "Das wird bestimmt ein schönes Fest.", **X),
        ch(p, "Überarbeitungstipps", "Lena schreibt: „Wir treffen uns um 17 Uhr.“ In welcher Zeitform ist das?", ["Präsens (Gegenwart)", "Präteritum (Vergangenheit)", "Futur (Zukunft)"], "Präsens (Gegenwart)",
           "Eine Einladung schreibst du im Präsens und in der Ich-Form.", **X),
        ch(p, "Überarbeitungstipps", "Hat Lena an die Rückmeldung gedacht?", ["Ja: „Sag mir bis Montag, ob du kommst.“", "Nein, sie fehlt."], "Ja: „Sag mir bis Montag, ob du kommst.“", **X),
    ]),
    lesson("Checkliste: Fehlt etwas?", "✅", [
        {"kind": "lesen", "text": "kino", "task": "Lies Max’ Einladung. Prüfe mit der Checkliste: Hat er an alles gedacht?"},
        ch(p, "Prüfe mit der Checkliste.", "Was fehlt in Max’ Einladung?", ["die Rückmeldung (Bis wann soll Paul Bescheid sagen?)", "die Anrede", "die Uhrzeit"],
           "die Rückmeldung (Bis wann soll Paul Bescheid sagen?)", text="kino"),
        ch(p, "Prüfe mit der Checkliste.", "Was fehlt noch?", ["der Schlusssatz (z. B. „Ich freue mich auf dich!“)", "der Ort", "das Datum"],
           "der Schlusssatz (z. B. „Ich freue mich auf dich!“)", text="kino"),
        ch(p, "Prüfe mit der Checkliste.", "Was wird benötigt?", ["Taschengeld für Popcorn", "ein Kostüm", "eine Laterne"], "Taschengeld für Popcorn", text="kino"),
        {"kind": "lesen", "text": "garten", "task": "Lies Sophies Einladung. Prüfe mit der Checkliste!"},
        ch(p, "Prüfe mit der Checkliste.", "Was fehlt in Sophies Einladung?", ["Wann und wo das Fest ist", "die Anrede", "der Absender"], "Wann und wo das Fest ist", text="garten"),
        ch(p, "Prüfe mit der Checkliste.", "Was wird gemacht?", ["grillen und Ball spielen", "ins Kino gehen", "Laternen basteln"], "grillen und Ball spielen", text="garten"),
        order(p, "In welcher Reihenfolge stehen die Teile einer Einladung?", ["Anrede", "Wozu wird eingeladen?", "Wann? Wo?", "Was wird gemacht?", "Was wird benötigt?", "Rückmeldung", "Schlusssatz", "Absender (Gruß und Name)"]),
        photo("d3-ueber-heft", "Überarbeite deine eigene Einladung mit der Checkliste. Hak alles ab, was du schon hast, und ergänze, was fehlt. Mach ein Foto!",
              show=["Anrede mit Komma", "Wozu wird eingeladen?", "Wann? Wo?", "Was wird gemacht?", "Was wird benötigt?", "Rückmeldung", "Schlusssatz", "Absender", "Präsens und Ich-Form", "keine Wortwiederholungen"]),
    ], regel="einladung-checkliste"),
    test(12),
]
save("k3-ueberarbeiten.json", unit("d3-ueber", "Texte überarbeiten", "🖍️", "#7a4fd6", ueber, texts=TEXTE))

# =====================================================================================
# 3) Das stumme Dehnungs-h (Heft 2.12.)
# =====================================================================================
p = "d3-dehn"
MIT_H = ["fahren", "die Zahl", "nehmen", "wohnen", "fühlen", "der Lehrer", "der Sohn", "das Huhn", "die Uhr", "das Ohr",
         "die Bohne", "die Sahne", "das Mehl", "der Zahn", "die Fahne", "ihm", "kühl", "das Jahr", "die Wahl", "der Rahmen"]
OHNE_QU = ["quälen", "die Schule", "sparen", "das Tal", "das Tor", "der Schal", "die Spur", "der Ton", "quer", "die Schere",
           "die Tür", "der Schwan", "das Spiel"]
OHNE_LANG = ["die Blume", "der Name", "die Rose", "das Brot", "der Hase", "die Tafel", "der Besen", "rufen", "der Plan", "die Hose", "die Nase", "lesen"]
# Achtung: malen/holen nicht als Auswahl, weil „mahlen“ und „hohl“ echte Wörter sind.


def h_falsch(w):
    """Falsche Schreibung mit h hinter dem langen Selbstlaut (für Wörter ohne h)."""
    art, _, wort = w.rpartition(" ")
    m = re.search(r"(ie|[aeiouäöü])(?=[^aeiouäöüh])", wort[1:] if wort[:2] in ("Qu", "qu") else wort)
    off = 1 if wort[:2] in ("Qu", "qu") else 0
    if wort.lower().startswith(("sch", "sp")):
        off2 = 3 if wort.lower().startswith("sch") else 2
        m = re.search(r"[aeiouäöü]", wort[off2:]); i = off2 + m.end()
    else:
        i = m.end() + off
    return (art + " " if art else "") + wort[:i] + "h" + wort[i:]


def mit_h_falsch(w):
    art, _, wort = w.rpartition(" ")
    i = wort.index("h", 1) if "h" in wort[1:] else None
    return (art + " " if art else "") + wort[:i] + wort[i + 1:]


for w in OHNE_QU + OHNE_LANG:
    assert h_falsch(w) != w
for w in MIT_H:
    assert "h" in w.split(" ")[-1][1:], w

dehn = [
    lesson("Das stumme h vor l, m, n, r", "🤫", [
        ch(p, "Mit h oder ohne? Tipp auf das richtige Wort.", "Welches Wort ist richtig?", sorted([w, mit_h_falsch(w)]), w,
           "Das Dehnungs-h steht vor l, m, n oder r.", keep=False) for w in MIT_H[:12]
    ], mix=True, regel="dehnungs-h"),
    lesson("Kein h nach qu, sch, sp, t", "🚫", [
        ch(p, "Mit h oder ohne? Tipp auf das richtige Wort.", "Welches Wort ist richtig?", sorted([w, h_falsch(w)]), w,
           f"Wörter mit qu, sch, sp oder t am Anfang haben normalerweise kein Dehnungs-h.", keep=False) for w in OHNE_QU[:10]
    ] + [
        ch(p, "Was stimmt?", "Mit welchen Buchstaben beginnen Wörter, die normalerweise kein Dehnungs-h haben?", ["qu, sch, sp, t", "l, m, n, r", "a, e, i, o, u"], "qu, sch, sp, t"),
    ], mix=True, regel="dehnungs-h"),
    lesson("Nicht jedes lange Wort hat ein h", "📏", [
        ch(p, "Mit h oder ohne? Tipp auf das richtige Wort.", "Welches Wort ist richtig?", sorted([w, h_falsch(w)]), w,
           "Nicht jedes Wort mit einem langen Selbstlaut bekommt ein Dehnungs-h.", keep=False) for w in OHNE_LANG[:10]
    ] + [
        ch(p, "Richtig oder falsch?", "Jedes Wort mit einem langen Selbstlaut hat ein Dehnungs-h.", ["richtig", "falsch"], "falsch",
                   "Nein: Blume, malen, Schule haben kein h. Viele Wörter mit Dehnungs-h muss man sich merken."),
    ], mix=True, regel="dehnungs-h"),
    lesson("Sortieren: mit h oder ohne h", "🗂️", [
        sort(p, "Mit oder ohne Dehnungs-h? Sortiere!", "Hat das Wort ein Dehnungs-h?", ["mit h", "ohne h"], [
            ("fa_ren", "mit h"), ("die Scha_le", "ohne h"), ("wo_nen", "mit h"), ("das Ta_l", "ohne h"),
            ("die Za_l", "mit h"), ("die Blu_me", "ohne h")]),
        sort(p, "Mit oder ohne Dehnungs-h? Sortiere!", "Hat das Wort ein Dehnungs-h?", ["mit h", "ohne h"], [
            ("der So_n", "mit h"), ("spa_ren", "ohne h"), ("das O_r", "mit h"), ("quä_len", "ohne h"),
            ("ne_men", "mit h"), ("der Na_me", "ohne h")]),
        sort(p, "Warum hat das Wort kein h? Sortiere!", "Warum hat das Wort kein h?", ["beginnt mit qu, sch, sp, t", "einfach so merken"], [
            ("die Schule", "beginnt mit qu, sch, sp, t"), ("sparen", "beginnt mit qu, sch, sp, t"), ("das Tor", "beginnt mit qu, sch, sp, t"),
            ("die Blume", "einfach so merken"), ("der Name", "einfach so merken"), ("holen", "einfach so merken")]),
    ], regel="dehnungs-h"),
    lesson("Lückensätze", "✍️", [
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Wir fa_ren mit dem Rad. → fa_ren", "fahren"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Die Schu_le beginnt um acht. → Schu_le", "Schule"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Ich wo_ne in Haar. → wo_ne", "wohne"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Im Ta_l fließt ein Bach. → Ta_l", "Tal"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Mama backt mit Me_l. → Me_l", "Mehl"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Ich spa_re mein Taschengeld. → spa_re", "spare"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Die Blu_me blüht. → Blu_me", "Blume"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Der Lö_we hat eine Mä_ne. → Mä_ne", "Mähne"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Wir ma_len ein Bild. → ma_len", "malen"),
        ty(p, "Schreib das Wort richtig (mit oder ohne h).", "Das To_r ist offen. → To_r", "Tor"),
    ]),
    lesson("Ins Heft", "📒", [
        photo("d3-dehn-heft", "Schreib ins Heft: 5 Wörter mit Dehnungs-h (vor l, m, n, r) und 5 Wörter mit qu, sch, sp oder t am Anfang, die kein h haben. Mach ein Foto!",
              show=["mit h: fahren, Zahl, nehmen, wohnen, Sohn …", "ohne h: quälen, Schule, sparen, Tal, Tor …"]),
    ]),
    test(12),
]
save("k3-dehnungs-h.json", unit("d3-dehn", "Das stumme Dehnungs-h", "🤫", "#2f7fd1", dehn))
