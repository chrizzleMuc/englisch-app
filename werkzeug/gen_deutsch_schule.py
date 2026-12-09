# Erzeugt Deutsch 3. Klasse „wie auf den Schulblättern“ (nach Nathans Deutsch-Blättern, Version 45):
#   k3-lesen.json (Lesen und verstehen), k3-lese-raetsel.json (freiwillig), k3-silben-schule.json,
#   k3-verben-formen.json, k3-fachwoerter.json, k3-fehlertext.json, k3-wortarten-fallen.json,
#   k3-einladung-stichpunkte.json
# Alle Texte und Aufgaben sind selbst geschrieben, nichts aus Büchern oder Apps kopiert.
# Nichts auf Zeit (Wunsch Christin). Wortarten-Farben wie in der Schule: Nomen blau, Verb rot, Adjektiv grün, Artikel gelb.
# JSON nicht von Hand ändern, sondern hier und neu erzeugen: python3 werkzeug/gen_deutsch_schule.py
import json, re, sys, textwrap, unicodedata

OUT = sys.argv[1] if len(sys.argv) > 1 else "inhalte/deutsch"
ids = set()
FARBE = {"Nomen": "#3b6fd8", "Verb": "#e5484d", "Adjektiv": "#1f9d5c", "Artikel": "#f2b705"}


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


def ch(p, task, prompt, options, answer, explain=None, keep=True, big=True, **kw):
    assert answer in options, (prompt, answer, options)
    t = {"kind": "choice", "id": uid(f"{p}-{slug(prompt)}"), "task": task, "prompt": prompt, "options": options, "answer": answer}
    if keep: t["keepOrder"] = True
    if big: t["bigOptions"] = True
    if explain: t["explain"] = explain
    t.update(kw)
    return t


def ty(p, task, prompt, answer, before=None, also=None, **kw):
    t = {"kind": "type", "id": uid(f"{p}-{slug(prompt + ' ' + answer)}"), "task": task, "prompt": prompt, "answer": answer}
    if before: t["before"] = before
    if also: t["also"] = list(also)
    t.update(kw)
    return t


def sort(p, task, review, groups, items, **kw):
    t = {"kind": "sort", "task": task, "review": review, "groups": groups,
         "items": [{"id": uid(f"{p}-{slug(x)}"), "text": x, "group": g} for x, g in items]}
    assert all(g in groups for _, g in items)
    t.update(kw)
    return t


def pairs(p, task, review, prs, **kw):
    assert len({b for _, b in prs}) == len(prs) and len({a for a, _ in prs}) == len(prs), prs
    t = {"kind": "pairs", "task": task, "review": review, "pairs": [{"id": uid(f"{p}-{slug(a)}"), "a": a, "b": b} for a, b in prs]}
    t.update(kw)
    return t


def photo(i, task, show=None, solution=None, **kw):
    t = {"kind": "photo", "id": uid(i), "task": task}
    if show: t["show"] = show
    if solution: t["solution"] = solution
    t.update(kw)
    return t


def mark(p, task, text, colors, why=None, explain=None, **kw):
    t = {"kind": "mark", "id": uid(f"{p}-{slug(re.sub(r'[\[\]|]', ' ', text))}"), "task": task, "text": text, "colors": colors}
    if why: t["why"] = why
    if explain: t["explain"] = explain
    t.update(kw)
    return t


def wtab(p, task, head, rows, explain=None, **kw):
    t = {"kind": "wtab", "id": uid(f"{p}-{slug(' '.join(str(c).lstrip('?') for c in rows[0]))}"), "task": task, "head": head, "rows": rows}
    if explain: t["explain"] = explain
    t.update(kw)
    return t


def syl(p, word, answer=None, **kw):
    t = {"kind": "syllables", "id": uid(f"{p}-{slug(word)}"), "word": word, "answer": answer or word}
    assert t["answer"].replace("-", "") == word, word
    t.update(kw)
    return t


def lesson(title, icon, tasks=None, mix=False, **kw):
    l = {"title": title, "icon": icon}
    if mix: l["mix"] = True
    if tasks is not None: l["tasks"] = tasks
    l.update(kw)
    return l


def test(n=15):
    return lesson("Test (ohne Zeit)", "🏆", test=True, count=n)


def unit(id_, title, image, color, lessons, **kw):
    u = {"id": id_, "type": "schule", "title_de": title, "image": image, "color": color}
    u.update(kw)
    u["lessons"] = lessons
    return u


def colors(*keys):
    return [{"key": k, "label": k, "color": FARBE[k]} for k in keys]


def save(name, u):
    json.dump(u, open(f"{OUT}/{name}", "w"), ensure_ascii=False, indent=1)
    n = sum(len(l.get("tasks", [])) for l in u["lessons"])
    print(f"{name}: {len(u['lessons'])} Lektionen, {n} Aufgaben")


RF = ["richtig", "falsch"]

# =====================================================================================
# 1) Lesen und verstehen: eigene Lesetexte mit Zeilennummern
# =====================================================================================
TEXTE = [
    dict(id="martin", title="Sankt Martin", icon="🏮", paras=[
        "Martin lebte vor über 1600 Jahren. Er war ein römischer Soldat und ritt auf einem Pferd durch das Land.",
        "An einem eiskalten Winterabend kam er an das Stadttor von Amiens. Dort saß ein armer Bettler im Schnee. Er hatte nur Lumpen an und zitterte vor Kälte. Viele Menschen gingen an ihm vorbei, aber niemand half ihm.",
        "Martin hielt sein Pferd an. Er hatte kein Geld und kein Essen dabei, nur seinen warmen roten Mantel. Da nahm er sein Schwert und teilte den Mantel in zwei Hälften. Eine Hälfte schenkte er dem Bettler. Manche Leute lachten Martin aus, weil er nur noch einen halben Mantel trug.",
        "Später sollte Martin Bischof werden. Er wollte das aber nicht und versteckte sich in einem Gänsestall. Doch die Gänse schnatterten so laut, dass sie ihn verrieten. So wurde Martin Bischof in der Stadt Tours. Sein ganzes Leben lang half er armen und kranken Menschen.",
        "Heute denken wir am 11. November an Martin. Die Kinder ziehen mit ihren Laternen durch die Straßen und singen Martinslieder. Oft reitet ein Mann als Martin auf einem Pferd voraus.",
    ],
        rf=[("Martin war ein römischer Soldat.", True, None),
            ("Der Bettler saß im warmen Gras.", False, ("Der Bettler saß im ___.", "Schnee")),
            ("Martin schenkte dem Bettler Geld.", False, ("Martin schenkte dem Bettler eine Hälfte von seinem ___.", "Mantel")),
            ("Die Gänse verrieten Martin.", True, None),
            ("Wir denken am 11. Dezember an Martin.", False, ("Wir denken am 11. ___ an Martin.", "November"))],
        order=["Martin reitet durch das Land.", "Am Stadttor sitzt ein frierender Bettler.", "Martin teilt seinen Mantel mit dem Schwert.",
               "Manche Leute lachen Martin aus.", "Martin versteckt sich im Gänsestall.", "Martin wird Bischof in Tours."],
        luecke=[("Martin lebte vor über ___ Jahren.", "1600"), ("Martin kam an das Stadttor von ___.", "Amiens"),
                ("Martin wurde Bischof in der Stadt ___.", "Tours")],
        ende=("Martin teilte seinen Mantel, …", ["… weil der Bettler fror.", "… weil der Mantel zu groß war.", "… weil er ein neues Schwert ausprobieren wollte."], "… weil der Bettler fror."),
        w=[("Womit teilte Martin den Mantel?", ["mit seinem Schwert", "mit einer Schere", "mit den Händen"], "mit seinem Schwert"),
           ("Wo versteckte sich Martin?", ["in einem Gänsestall", "in einer Kirche", "im Wald"], "in einem Gänsestall"),
           ("Warum lachten manche Leute Martin aus?", ["Er trug nur noch einen halben Mantel.", "Er fiel vom Pferd.", "Er sang so laut."], "Er trug nur noch einen halben Mantel.")],
        zeile=["Bettler", "Schwert", "Gänsestall", "Laternen"],
        aehnlich=[("zitterte", "bibberte"), ("niemand", "kein Mensch"), ("Lumpen", "alte, kaputte Kleider"), ("verrieten ihn", "zeigten, wo er war")],
        person=(["Martin", "der Bettler"], [("mutig", "Martin"), ("hilfsbereit", "Martin"), ("großzügig", "Martin"), ("arm", "der Bettler"), ("frierend", "der Bettler"), ("hungrig", "der Bettler")]),
        mark=(4, ["Kinder", "Laternen", "Straßen", "Martinslieder", "Mann", "Martin", "Pferd"], "Nomen", "Unterstreiche alle Nomen im Text blau!"),
        frei=[("Warum feiern wir heute noch Sankt Martin? Antworte in einem ganzen Satz.", "Wir feiern Sankt Martin, weil er armen Menschen geholfen hat."),
              ("Was hättest du an Martins Stelle getan? Schreib einen ganzen Satz.", "Ich hätte dem Bettler auch geholfen.")]),
    dict(id="wiesn", title="Lena auf der Wiesn", icon="🎡", paras=[
        "Am Samstag fährt Lena mit ihrem Opa Sepp auf das Oktoberfest. Die Münchner sagen dazu einfach „die Wiesn“. Lena trägt ihr neues Dirndl und Opa seine Lederhose.",
        "Das Fest findet auf der Theresienwiese statt. Opa erzählt: „Das erste Fest gab es im Jahr 1810. Damals heiratete Kronprinz Ludwig seine Therese. Darum heißt die Wiese nach ihr.“",
        "Am Eingang staunt Lena. Überall leuchten bunte Lichter, und es riecht nach gebrannten Mandeln. Zuerst fahren die beiden mit dem Riesenrad. Von ganz oben sieht Lena die großen Bierzelte und die riesige Statue der Bavaria. „Die ist über 18 Meter hoch“, sagt Opa. „Man kann sogar in ihren Kopf hinaufsteigen.“",
        "Danach will Lena unbedingt Achterbahn fahren. Opa schüttelt den Kopf: „Da schaue ich lieber zu.“ Lena fährt mutig allein und winkt ihm von oben zu. Ihr Herz klopft ganz schnell.",
        "Zum Schluss kauft Opa ihr ein Lebkuchenherz. Darauf steht „Für mein Schatzerl“. Müde, aber glücklich fahren die beiden mit der U-Bahn nach Hause. Lena hängt das Herz über ihr Bett.",
    ],
        rf=[("Lena fährt mit ihrer Oma auf die Wiesn.", False, ("Lena fährt mit ihrem ___ auf die Wiesn.", "Opa")),
            ("Das erste Fest gab es im Jahr 1810.", True, None),
            ("Opa fährt mit Lena Achterbahn.", False, ("Opa schaut lieber ___.", "zu")),
            ("Die Bavaria ist über 18 Meter hoch.", True, None),
            ("Die beiden fahren mit dem Bus nach Hause.", False, ("Die beiden fahren mit der ___ nach Hause.", "U-Bahn"))],
        order=["Lena zieht ihr Dirndl an.", "Opa erzählt, woher die Theresienwiese ihren Namen hat.", "Die beiden fahren Riesenrad.",
               "Lena fährt allein Achterbahn.", "Opa kauft ein Lebkuchenherz.", "Lena hängt das Herz über ihr Bett."],
        luecke=[("Lenas Opa heißt ___.", "Sepp"), ("Der Kronprinz hieß ___.", "Ludwig"), ("Die Statue ist über ___ Meter hoch.", "18")],
        ende=("Die Theresienwiese heißt so, …", ["… weil Kronprinz Ludwig eine Therese heiratete.", "… weil dort viele Theresen wohnen.", "… weil Lenas Oma Therese heißt."], "… weil Kronprinz Ludwig eine Therese heiratete."),
        w=[("Womit fahren die beiden zuerst?", ["mit dem Riesenrad", "mit der Achterbahn", "mit dem Karussell"], "mit dem Riesenrad"),
           ("Was steht auf dem Lebkuchenherz?", ["Für mein Schatzerl", "Ich hab dich lieb", "Grüße von der Wiesn"], "Für mein Schatzerl"),
           ("Wie fühlt sich Lena in der Achterbahn?", ["Ihr Herz klopft ganz schnell.", "Ihr ist langweilig.", "Sie schläft ein."], "Ihr Herz klopft ganz schnell.")],
        zeile=["Theresienwiese", "Riesenrad", "Achterbahn", "Lebkuchenherz"],
        aehnlich=[("staunt", "wundert sich"), ("unbedingt", "auf jeden Fall"), ("riesige", "sehr große"), ("mutig", "tapfer")],
        person=(["Lena", "Opa Sepp"], [("mutig", "Lena"), ("neugierig", "Lena"), ("aufgeregt", "Lena"), ("vorsichtig", "Opa Sepp"), ("großzügig", "Opa Sepp"), ("erzählfreudig", "Opa Sepp")]),
        mark=(2, ["bunte", "gebrannten", "großen", "riesige", "hoch"], "Adjektiv", "Unterstreiche alle Adjektive im Text grün!"),
        frei=[("Was würdest du auf der Wiesn als Erstes machen? Antworte in einem ganzen Satz.", "Ich würde zuerst mit dem Riesenrad fahren."),
              ("Warum kauft Opa Lena wohl ein Lebkuchenherz? Schreib einen ganzen Satz.", "Opa kauft Lena ein Herz, weil er sie lieb hat.")]),
    dict(id="flocke", title="Flocke sorgt vor", icon="🐿️", paras=[
        "Im Herbst hat das Eichhörnchen Flocke viel zu tun. Den ganzen Tag huscht es durch den Wald und sammelt Nüsse, Eicheln und Bucheckern. Mit seinen scharfen Zähnen knackt es die Schalen.",
        "Doch die meisten Nüsse frisst Flocke nicht sofort. Es vergräbt sie in der Erde oder versteckt sie in Baumlöchern. So hat es im Winter genug Futter.",
        "Flocke hat einen buschigen Schwanz. Beim Springen von Ast zu Ast hält es damit das Gleichgewicht. Nachts wickelt sich Flocke darin ein wie in eine Decke. Das Eichhörnchen schläft in einem runden Nest aus Zweigen und Moos. Dieses Nest heißt Kobel.",
        "Auch andere Tiere bereiten sich auf den Winter vor. Der Igel frisst sich ein dickes Fettpolster an. Dann kriecht er unter einen Laubhaufen und hält Winterschlaf bis zum Frühling. Das Eichhörnchen hält keinen Winterschlaf, sondern Winterruhe. An warmen Wintertagen wacht es auf und sucht seine Vorräte.",
        "Manche Verstecke findet Flocke aber nie wieder. Aus den vergessenen Nüssen wachsen im Frühling kleine Bäume. So pflanzt das Eichhörnchen einen neuen Wald, ohne es zu wissen.",
    ],
        rf=[("Flocke sammelt Nüsse, Eicheln und Bucheckern.", True, None),
            ("Flocke frisst alle Nüsse sofort auf.", False, ("Flocke ___ die meisten Nüsse in der Erde.", "vergräbt")),
            ("Das Nest des Eichhörnchens heißt Kobel.", True, None),
            ("Das Eichhörnchen hält Winterschlaf.", False, ("Das Eichhörnchen hält ___.", "Winterruhe")),
            ("Der Igel schläft unter einem Laubhaufen.", True, None)],
        order=["Flocke sammelt Nüsse im Wald.", "Flocke knackt die Schalen.", "Flocke vergräbt Nüsse in der Erde.",
               "Es wird Winter.", "An einem warmen Tag sucht Flocke seine Vorräte.", "Im Frühling wachsen kleine Bäume."],
        luecke=[("Das Eichhörnchen heißt ___.", "Flocke"), ("Das Nest heißt ___.", "Kobel"), ("Der Igel hält Winterschlaf bis zum ___.", "Frühling")],
        ende=("Mit dem buschigen Schwanz …", ["… hält Flocke beim Springen das Gleichgewicht.", "… fegt Flocke das Nest.", "… gräbt Flocke Löcher."], "… hält Flocke beim Springen das Gleichgewicht."),
        w=[("Woraus baut das Eichhörnchen sein Nest?", ["aus Zweigen und Moos", "aus Steinen", "aus Papier"], "aus Zweigen und Moos"),
           ("Was macht der Igel vor dem Winterschlaf?", ["Er frisst sich ein Fettpolster an.", "Er sammelt Nüsse.", "Er baut einen Kobel."], "Er frisst sich ein Fettpolster an."),
           ("Warum wachsen im Frühling kleine Bäume?", ["Flocke hat manche Nüsse nicht wiedergefunden.", "Der Igel hat sie gepflanzt.", "Der Wind hat sie gebracht."], "Flocke hat manche Nüsse nicht wiedergefunden.")],
        zeile=["Bucheckern", "Kobel", "Fettpolster", "Frühling"],
        aehnlich=[("huscht", "flitzt"), ("sofort", "gleich"), ("Futter", "Essen für Tiere"), ("Vorräte", "gesammeltes Futter")],
        person=(["Eichhörnchen", "Igel"], [("hält Winterruhe", "Eichhörnchen"), ("schläft im Kobel", "Eichhörnchen"), ("knackt Nüsse", "Eichhörnchen"),
                                         ("hält Winterschlaf", "Igel"), ("frisst sich Fett an", "Igel"), ("liegt unter Laub", "Igel")]),
        mark=(0, ["Nüsse", "Eicheln", "Bucheckern"], "Nomen", "Unterstreiche blau, was Flocke sammelt!"),
        frei=[("Warum vergräbt Flocke die Nüsse? Antworte in einem ganzen Satz.", "Flocke vergräbt die Nüsse, damit es im Winter Futter hat."),
              ("Was ist der Unterschied zwischen Winterschlaf und Winterruhe? Schreib einen ganzen Satz.", "Bei der Winterruhe wacht das Tier an warmen Tagen auf, beim Winterschlaf schläft es durch.")]),
    dict(id="pilze", title="Mit Papa im Pilzwald", icon="🍄", paras=[
        "An einem nebligen Sonntagmorgen gehen Tim und seine Schwester Mia mit Papa in den Wald. Sie wollen Pilze sammeln. Jeder hat einen Korb und ein kleines Messer dabei.",
        "Papa kennt sich gut mit Pilzen aus. Er sagt: „Wir nehmen nur Pilze mit, die wir ganz sicher kennen. Manche Pilze sind giftig!“",
        "Unter einer großen Fichte entdeckt Mia drei braune Steinpilze. Vorsichtig schneidet sie die Stiele ab. Tim findet einen roten Pilz mit weißen Punkten. „Der ist aber schön!“, ruft er. „Fass ihn nicht an“, sagt Papa. „Das ist ein Fliegenpilz. Er ist giftig.“ Tim lässt ihn stehen.",
        "Nach zwei Stunden sind die Körbe halb voll. Sie haben acht Steinpilze und viele Pfifferlinge gefunden. Zu Hause zeigen sie die Pilze noch einer Nachbarin. Sie ist Pilzberaterin und sagt: „Alles essbar.“",
        "Am Abend brät Papa die Pilze mit Zwiebeln in der Pfanne. Dazu gibt es Semmelknödel. Mia isst zwei Portionen. Tim ist ganz stolz: „Nächstes Mal finde ich die meisten Pilze!“",
    ],
        rf=[("Tim und Mia gehen mit Mama in den Wald.", False, ("Tim und Mia gehen mit ___ in den Wald.", "Papa")),
            ("Jeder hat einen Korb und ein Messer dabei.", True, None),
            ("Tim findet die Steinpilze.", False, ("___ findet die Steinpilze.", "Mia")),
            ("Der Fliegenpilz ist giftig.", True, None),
            ("Zum Abendessen gibt es Kartoffeln.", False, ("Zum Abendessen gibt es ___.", "Semmelknödel"))],
        order=["Die drei gehen in den Wald.", "Papa erklärt, dass manche Pilze giftig sind.", "Mia findet Steinpilze unter einer Fichte.",
               "Tim entdeckt einen Fliegenpilz.", "Die Nachbarin schaut die Pilze an.", "Papa brät die Pilze in der Pfanne."],
        luecke=[("Mia entdeckt ___ braune Steinpilze.", "drei"), ("Nach ___ Stunden sind die Körbe halb voll.", "zwei"),
                ("Insgesamt finden sie ___ Steinpilze.", "acht", ["8"]), ("Mia isst ___ Portionen.", "zwei", ["2"])],
        ende=("Tim lässt den Fliegenpilz stehen, …", ["… weil er giftig ist.", "… weil er zu klein ist.", "… weil der Korb schon voll ist."], "… weil er giftig ist."),
        w=[("Wann gehen sie in den Wald?", ["an einem Sonntagmorgen", "an einem Montagabend", "in der Nacht"], "an einem Sonntagmorgen"),
           ("Wer schaut die Pilze zu Hause noch einmal an?", ["eine Nachbarin", "der Opa", "eine Lehrerin"], "eine Nachbarin"),
           ("Wie sieht ein Fliegenpilz aus?", ["rot mit weißen Punkten", "braun mit dickem Stiel", "gelb wie ein Trichter"], "rot mit weißen Punkten")],
        zeile=["Fichte", "Fliegenpilz", "Pfifferlinge", "Zwiebeln"],
        aehnlich=[("entdeckt", "findet"), ("vorsichtig", "ganz behutsam"), ("essbar", "man kann es essen"), ("stolz", "zufrieden mit sich")],
        person=(["Tim", "Mia", "Papa"], [("neugierig", "Tim"), ("stolz", "Tim"), ("aufmerksam", "Mia"), ("hungrig", "Mia"), ("erfahren", "Papa"), ("vorsichtig", "Papa")]),
        mark=(3, ["zwei", "acht"], None, "Unterstreiche alle Zahlwörter im Text!"),
        frei=[("Warum darf man nur Pilze sammeln, die man sicher kennt? Antworte in einem ganzen Satz.", "Man darf nur Pilze sammeln, die man kennt, weil manche Pilze giftig sind."),
              ("Was ist dein Lieblingsessen? Schreib einen ganzen Satz.", "Mein Lieblingsessen ist …")]),
    dict(id="drachen", title="Der Herbstdrachen", icon="🪁", paras=[
        "Endlich ist es windig! Jonas und seine Freundin Aylin haben in den Herbstferien einen Drachen gebastelt. Er ist gelb und rot und hat einen langen Schwanz aus Schleifen. Am Nachmittag laufen die beiden auf das Stoppelfeld hinter dem Dorf.",
        "Der Wind bläst kräftig. Aylin hält den Drachen hoch, und Jonas rennt mit der Schnur los. Doch der Drachen stürzt sofort wieder ab. „Du musst mehr Schnur geben“, ruft Aylin. Beim zweiten Mal lässt Jonas die Schnur langsam laufen. Da steigt der Drachen höher und höher. Er tanzt am Himmel wie ein bunter Vogel.",
        "Plötzlich kommt ein starker Windstoß. Die Schnur reißt Jonas fast aus der Hand. Aylin hilft ihm, und gemeinsam halten sie den Drachen fest. Nach einer Stunde sind ihre Hände kalt und ihre Nasen rot.",
        "Auf dem Heimweg sammeln die beiden bunte Blätter und glänzende Kastanien. Zu Hause gibt es heißen Kakao. Aylin malt den Drachen in ihr Tagebuch. Jonas legt die Kastanien auf die Fensterbank. „Morgen lassen wir ihn wieder steigen“, sagt er.",
    ],
        rf=[("Jonas und Aylin haben den Drachen gekauft.", False, ("Jonas und Aylin haben den Drachen ___.", "gebastelt")),
            ("Der Drachen ist gelb und rot.", True, None),
            ("Beim ersten Mal steigt der Drachen sofort hoch.", False, ("Beim ersten Mal ___ der Drachen sofort ab.", "stürzt")),
            ("Aylin hilft Jonas beim Festhalten.", True, None),
            ("Zu Hause gibt es kalte Limonade.", False, ("Zu Hause gibt es heißen ___.", "Kakao"))],
        order=["Die Kinder basteln einen Drachen.", "Sie laufen auf das Stoppelfeld.", "Der Drachen stürzt ab.",
               "Der Drachen steigt höher und höher.", "Ein Windstoß reißt fast an der Schnur.", "Die beiden sammeln Kastanien."],
        luecke=[("Jonas' Freundin heißt ___.", "Aylin"), ("Nach einer ___ sind ihre Hände kalt.", "Stunde"), ("Der Drachen hat einen Schwanz aus ___.", "Schleifen")],
        ende=("Beim zweiten Mal steigt der Drachen, …", ["… weil Jonas die Schnur langsam laufen lässt.", "… weil Aylin ihn wirft.", "… weil es aufhört zu regnen."], "… weil Jonas die Schnur langsam laufen lässt."),
        w=[("Wo lassen die Kinder den Drachen steigen?", ["auf dem Stoppelfeld", "im Schulhof", "am See"], "auf dem Stoppelfeld"),
           ("Womit wird der Drachen verglichen?", ["mit einem bunten Vogel", "mit einem Flugzeug", "mit einer Wolke"], "mit einem bunten Vogel"),
           ("Was macht Aylin zu Hause?", ["Sie malt den Drachen in ihr Tagebuch.", "Sie bastelt einen zweiten Drachen.", "Sie geht schlafen."], "Sie malt den Drachen in ihr Tagebuch.")],
        zeile=["Stoppelfeld", "Vogel", "Windstoß", "Fensterbank"],
        aehnlich=[("kräftig", "stark"), ("plötzlich", "auf einmal"), ("gemeinsam", "zusammen"), ("glänzende", "schimmernde")],
        person=(["Jonas", "Aylin"], [("rennt mit der Schnur los", "Jonas"), ("legt Kastanien ans Fenster", "Jonas"), ("will morgen wieder los", "Jonas"),
                                    ("hält den Drachen hoch", "Aylin"), ("gibt einen guten Tipp", "Aylin"), ("malt ins Tagebuch", "Aylin")]),
        mark=(1, ["bläst", "hält", "rennt", "stürzt", "ruft", "lässt", "steigt", "tanzt"], "Verb", "Unterstreiche alle Verben im Text rot!"),
        frei=[("Was macht ihr im Herbst gerne draußen? Antworte in einem ganzen Satz.", "Im Herbst sammle ich gerne Kastanien."),
              ("Wie hat Aylin Jonas geholfen? Schreib einen ganzen Satz.", "Aylin hat Jonas geholfen, den Drachen festzuhalten.")]),
    dict(id="sofia", title="Die neue Mitschülerin", icon="🏫", paras=[
        "Am Montag steht ein fremdes Mädchen neben Frau Huber an der Tafel. Es hat lange schwarze Haare und schaut schüchtern auf den Boden. „Das ist Sofia“, sagt Frau Huber. „Sie kommt aus Italien und ist neu in unserer Klasse 3b.“",
        "Sofia spricht noch nicht gut Deutsch. Sie darf sich neben Ben setzen. Ben ist sonst eher laut und frech. Aber heute ist er sehr freundlich. Er leiht Sofia seinen Radiergummi und zeigt ihr den Werkraum.",
        "In der Pause steht Sofia allein am Zaun. Da kommt Emma mit einem Springseil. „Willst du mitspielen?“, fragt sie. Sofia nickt und lächelt zum ersten Mal. Sie springt schneller als alle anderen. Die Kinder klatschen.",
        "Im Musikunterricht singt Sofia ein Lied auf Italienisch vor. Die Klasse hört ganz still zu. Danach bringt Sofia allen ein italienisches Wort bei: „Ciao“ heißt „Hallo“ und auch „Tschüss“.",
        "Nach einer Woche hat Sofia schon viele Freunde. Am Freitag sagt sie zu Ben: „Grazie!“ Das heißt „Danke“. Ben wird ein bisschen rot.",
    ],
        rf=[("Sofia kommt aus Spanien.", False, ("Sofia kommt aus ___.", "Italien")),
            ("Sofia sitzt neben Ben.", True, None),
            ("Ben ist heute frech zu Sofia.", False, ("Ben ist heute sehr ___.", "freundlich")),
            ("Emma fragt Sofia, ob sie mitspielen will.", True, None),
            ("„Ciao“ heißt „Danke“.", False, ("„Ciao“ heißt „Hallo“ und „___“.", "Tschüss"))],
        order=["Frau Huber stellt Sofia vor.", "Sofia setzt sich neben Ben.", "Ben leiht ihr seinen Radiergummi.",
               "Emma kommt mit einem Springseil.", "Sofia singt ein Lied auf Italienisch.", "Sofia sagt „Grazie“ zu Ben."],
        luecke=[("Die Lehrerin heißt Frau ___.", "Huber"), ("Sofia ist neu in der Klasse ___.", "3b", ["3 b", "3B"]), ("Mit dem Springseil kommt ___.", "Emma")],
        ende=("Sofia lächelt zum ersten Mal, …", ["… weil Emma sie zum Spielen einlädt.", "… weil die Pause vorbei ist.", "… weil Ben einen Witz erzählt."], "… weil Emma sie zum Spielen einlädt."),
        w=[("Was leiht Ben Sofia?", ["seinen Radiergummi", "sein Lineal", "seinen Füller"], "seinen Radiergummi"),
           ("Wo steht Sofia in der Pause?", ["allein am Zaun", "bei Frau Huber", "im Werkraum"], "allein am Zaun"),
           ("Was heißt „Grazie“?", ["Danke", "Hallo", "Bitte"], "Danke")],
        zeile=["Tafel", "Radiergummi", "Springseil", "Musikunterricht"],
        aehnlich=[("schüchtern", "scheu"), ("fremdes", "unbekanntes"), ("still", "leise"), ("lächelt", "schmunzelt")],
        person=(["Sofia", "Ben"], [("schüchtern", "Sofia"), ("sportlich", "Sofia"), ("musikalisch", "Sofia"), ("sonst laut", "Ben"), ("sonst frech", "Ben"), ("heute hilfsbereit", "Ben")]),
        mark=(2, ["Sofia", "Emma", "Kinder"], "Nomen", "Unterstreiche alle Namen und Personen im Text blau!"),
        frei=[("Wie kannst du einem neuen Kind in deiner Klasse helfen? Antworte in einem ganzen Satz.", "Ich kann dem neuen Kind die Schule zeigen."),
              ("Wie fühlt sich Sofia am ersten Tag? Schreib einen ganzen Satz.", "Sofia ist am ersten Tag schüchtern und ein bisschen allein.")]),
]


def wrap(paras, width=38):
    lines = []
    for p in paras:
        lines += textwrap.wrap(p, width)
    return lines


def find_line(lines, word):
    hits = [i + 1 for i, l in enumerate(lines) if re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", l)]
    assert hits, word
    return hits[0], len(hits)


def mark_para(para, targets, key):
    out, found = [], set()
    for tok in para.split(" "):
        m = re.match(r"^([„“]?)(.*?)([.,!?:;“]*)$", tok)
        pre, w, post = m.groups()
        if w in targets:
            found.add(w)
            punct = re.sub(r"[^.,!?:;]", "", post)
            out.append(f"{pre}[{w}|{key}]{punct}")
        else:
            out.append(tok)
    assert found == set(targets), (set(targets) - found)
    return " ".join(out)


lesen_lessons, texts = [], {}
for T in TEXTE:
    tid, p = T["id"], "d3-le-" + T["id"]
    lines = wrap(T["paras"])
    texts[tid] = {"title": T["title"], "lines": lines}
    words = sum(len(x.split()) for x in T["paras"])
    assert 120 <= words <= 260, (tid, words)
    X = {"text": tid}
    a = [{"kind": "lesen", "text": tid, "task": f"Lies den Text „{T['title']}“ genau. Lass dir Zeit!"}]
    for stmt, ok, fix in T["rf"]:
        a.append(ch(p + "-rf", "Richtig oder falsch? Kreuze an.", stmt, RF, "richtig" if ok else "falsch",
                    None if ok else "Schau im Text nach, was wirklich passiert.", **X))
        if fix:
            a.append(ty(p + "-fix", f"Verbessere den falschen Satz „{stmt}“. Schreib das richtige Wort.", fix[0], fix[1], **X))
    a.append({"kind": "order", "id": uid(p + "-order"), "task": "Nummeriere die Sätze von 1 bis 6: Was passiert zuerst?", "tiles": T["order"], **X})
    for l in T["luecke"]:
        a.append(ty(p + "-lu", "Lückentext: Schreib das fehlende Wort oder die Zahl.", l[0], l[1], also=l[2] if len(l) > 2 else None, **X))
    s, ends, ans = T["ende"]
    a.append(ch(p + "-ende", "Kreuze das Richtige an: Wie geht der Satz weiter?", s, ends, ans, keep=False, **X))
    for q, opts, ans in T["w"]:
        a.append(ch(p + "-w", "Beantworte die Frage zum Text.", q, opts, ans, keep=False, **X))
    lesen_lessons.append(lesson(f"{T['title']}: verstehen", T["icon"], a))

    b = []
    for w in T["zeile"]:
        n, cnt = find_line(lines, w)
        q = "Finde das Wort im Text. In welcher Zeile steht es" + (" zum ersten Mal?" if cnt > 1 else "?")
        b.append(ty(p + "-zeile", q, f"„{w}“ steht in Zeile …", str(n), num=True, **X))
    b.append(pairs(p + "-ae", "Wörter mit ähnlicher Bedeutung: Was passt zusammen?", "Was bedeutet das Wort aus dem Text ungefähr?", T["aehnlich"], **X))
    groups, items = T["person"]
    b.append(sort(p + "-pers", "Wer ist so? Ordne zu.", "Zu wem passt das?", groups, items, **X))
    pi, targets, key, task = T["mark"]
    col = colors(key) if key else [{"key": "Zahlwort", "label": "Zahlwort", "color": "#7a4fd6"}]
    b.append(mark(p + "-mk", task, mark_para(T["paras"][pi], targets, key or "Zahlwort"), col))
    for q, sol in T["frei"]:
        b.append(photo(p + "-frei-" + slug(q[:20]), q, solution=[sol], **X))
    lesen_lessons.append(lesson(f"{T['title']}: Wörter im Text", "🔎", b))

lesen_lessons.append(test(15))
save("k3-lesen.json", unit("d3-lesen", "Lesen und verstehen", "📖", "#0f9d76", lesen_lessons, texts=texts, punkte=True))

# =====================================================================================
# 10) Freiwillige Rätsel zu den Lesetexten (nicht in Tests und Proben)
# =====================================================================================
KREUZ = {
    "martin": ("MANTEL", [("Wie hieß der Soldat?", "MARTIN"), ("In welcher Stadt saß der Bettler am Tor?", "AMIENS"),
                          ("In welchem Monat feiern wir Martin?", "NOVEMBER"), ("Wo versteckte sich Martin? Im Gänse…", "STALL"),
                          ("Was tragen die Kinder beim Umzug?", "LATERNEN"), ("Was singen die Kinder? Martins…", "LIEDER")]),
    "wiesn": ("HERZ", [("Was trägt Opa Sepp?", "LEDERHOSE"), ("Wonach riecht es? Nach gebrannten …", "MANDELN"),
                       ("Womit fahren die beiden zuerst?", "RIESENRAD"), ("Was sieht Lena von oben? Die großen Bier…", "ZELTE")]),
    "flocke": ("KOBEL", [("Was macht Flocke mit den Schalen?", "KNACKT"), ("Woraus ist das Nest? Aus Zweigen und …", "MOOS"),
                         ("Was wächst aus vergessenen Nüssen?", "BÄUME"), ("Was sammelt Flocke? Nüsse, Bucheckern und …", "EICHELN"),
                         ("Worunter kriecht der Igel? Unter einen …", "LAUBHAUFEN")]),
    "pilze": ("PILZ", [("Worin brät Papa die Pilze?", "PFANNE"), ("Wer findet die Steinpilze?", "MIA"),
                       ("Welcher Pilz ist rot mit weißen Punkten?", "FLIEGENPILZ"), ("Womit brät Papa die Pilze?", "ZWIEBELN")]),
    "drachen": ("HERBST", [("Wo tanzt der Drachen? Am …", "HIMMEL"), ("Wann basteln sie? In den Herbst…", "FERIEN"),
                           ("Welche Farbe haben die Nasen am Ende?", "ROT"), ("Was sammeln sie? Bunte …", "BLÄTTER"),
                           ("Woraus ist der Drachenschwanz?", "SCHLEIFEN"), ("Worin malt Aylin den Drachen?", "TAGEBUCH")]),
    "sofia": ("GRAZIE", [("Was leiht Ben Sofia?", "RADIERGUMMI"), ("Welche Farbe haben Sofias Haare?", "SCHWARZ"),
                         ("Was zeigt Ben ihr?", "WERKRAUM"), ("Wo steht Sofia in der Pause? Am …", "ZAUN"),
                         ("Woher kommt Sofia?", "ITALIEN"), ("Womit kommt Emma?", "SPRINGSEIL")]),
}
SILBEN = [("Bett", "ler"), ("Man", "tel"), ("La", "ter-ne"), ("Bi", "schof"), ("Rie", "sen-rad"), ("Le", "der-ho-se"),
          ("Eich", "hörn-chen"), ("Gän", "se-stall"), ("Pfif", "fer-lin-ge"), ("Zwie", "beln"), ("Dra", "chen"), ("Kas", "ta-ni-en"),
          ("Ta", "fel"), ("Spring", "seil"), ("Ra", "dier-gum-mi"), ("Win", "ter-ru-he")]
ABC = " ".join(f"{c}={i + 1}" for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
GEHEIM = [("LATERNE", "martin"), ("WIESN", "wiesn"), ("KOBEL", "flocke"), ("KORB", "pilze"), ("DRACHEN", "drachen"), ("CIAO", "sofia")]


def kreuz(tid, sol, rows):
    rr = []
    for i, (clue, ans) in enumerate(rows):
        k = ans.index(sol[i])
        rr.append({"clue": clue, "answer": ans, "key": k})
    return {"kind": "kreuz", "id": uid(f"d3-rz-kz-{tid}"), "task": "Kreuzworträtsel: Die gelben Kästchen ergeben das Lösungswort.", "rows": rr, "solution": sol, "text": tid}


def geheim(word, tid):
    nums = [str(ord(c) - 64) for c in word]
    return wtab("d3-rz-gh", f"Geheimcode: Jede Zahl ist ein Buchstabe. Welches Wort aus dem Text „{texts[tid]['title']}“ ist versteckt?", nums,
                [[f"?{c}|{c.lower()}" for c in word]], prompt=ABC, showPrompt=True, text=tid)


rz = []
order_ids = [T["id"] for T in TEXTE]
for k in range(0, 6, 2):
    a, b = order_ids[k], order_ids[k + 1]
    tasks = [kreuz(a, *KREUZ[a]), kreuz(b, *KREUZ[b])]
    tasks.append(pairs("d3-rz-sil", "Silbenrätsel: Welche Silben gehören zusammen? Alle Wörter stehen in den Lesetexten.",
                       "Wie geht das Wort weiter?", [(x, y) for x, y in SILBEN[k * 8 // 3: k * 8 // 3 + 5]]))
    tasks += [geheim(*GEHEIM[k]), geheim(*GEHEIM[k + 1])]
    rz.append(lesson(f"Rätsel: {texts[a]['title']} und {texts[b]['title']}", "🧩", tasks))
save("k3-lese-raetsel.json", unit("d3-lese-raetsel", "Rätsel zu den Lesetexten (freiwillig)", "🧩", "#c99a00", rz, texts=texts, frei=True))

# =====================================================================================
# 2) Silbenhäuschen + 8) Silben trennen
# =====================================================================================
HA, HB, HC = "Häuschen A: ma-len", "Häuschen B: hal-ten", "Häuschen C: ren-nen"
SA = ["ma-len", "Ta-fel", "le-sen", "Ho-se", "Na-se", "Ro-se", "Blu-me", "sa-gen", "Ha-se", "Re-gen", "Bo-den", "tra-gen", "O-fen", "ru-fen", "Kro-ne", "Wa-gen"]
SB = ["hal-ten", "Tin-te", "Gar-ten", "Kan-te", "Wol-ke", "Lam-pe", "Hun-de", "Ker-ze", "Bir-ne", "Kin-der", "Pil-ze", "Ber-ge", "Mar-ke", "Hel-fer", "Wur-zel", "Tan-te"]
SC = ["ren-nen", "Num-mer", "Son-ne", "Pup-pe", "Tan-ne", "Mut-ter", "Kas-se", "Wel-le", "Rol-ler", "Mes-ser", "Zim-mer", "Him-mel", "Tas-se", "Löf-fel", "Bril-le", "Wip-pe"]
haus_task = "Sprich und klatsche das Wort. In welches Silbenhäuschen gehört es?"
haus_rev = "Welches Silbenhäuschen? A: langer Selbstlaut am Silbenende, B: zwei verschiedene Mitlaute, C: doppelter Mitlaut"
sil = [
    lesson("Die drei Silbenhäuschen", "🏠", [
        ch("d3-sh-was", "Silbenhäuschen A", "ma-len: Die erste Silbe endet mit einem Selbstlaut. Wie klingt das a?", ["lang", "kurz"], "lang",
           "Häuschen A: Die erste Silbe ist offen (ma-), der Selbstlaut klingt lang."),
        ch("d3-sh-was", "Silbenhäuschen B", "hal-ten: Zwischen den Selbstlauten stehen zwei Mitlaute. Sind sie gleich?", ["nein, l und t sind verschieden", "ja, zweimal der gleiche"], "nein, l und t sind verschieden",
           "Häuschen B: Zwei verschiedene Mitlaute. Einer kommt in die erste Silbe, einer in die zweite: hal-ten."),
        ch("d3-sh-was", "Silbenhäuschen C", "ren-nen: Welche Mitlaute stehen zwischen den Selbstlauten?", ["zweimal n", "n und t", "gar keiner"], "zweimal n",
           "Häuschen C: Doppelter Mitlaut. Man trennt genau dazwischen: ren-nen. Der Selbstlaut davor klingt kurz."),
        sort("d3-sh-1", haus_task, haus_rev, [HA, HB, HC], [(w, HA) for w in SA[:4]] + [(w, HB) for w in SB[:4]] + [(w, HC) for w in SC[:4]]),
    ], regel="silbenhaeuschen"),
    lesson("Silbenhäuschen üben", "🏡", [
        sort("d3-sh-2", haus_task, haus_rev, [HA, HB, HC], [(w, HA) for w in SA[4:10]] + [(w, HB) for w in SB[4:10]] + [(w, HC) for w in SC[4:10]]),
    ]),
    lesson("Silbenhäuschen: Profi", "🏘️", [
        sort("d3-sh-3", haus_task, haus_rev, [HA, HB, HC], [(w, HA) for w in SA[10:]] + [(w, HB) for w in SB[10:]] + [(w, HC) for w in SC[10:]]),
        *[ch("d3-sh-kl", "Sprich langsam und klatsche: Klingt der erste Selbstlaut lang oder kurz?", w, ["lang", "kurz"], g,
             "Offene Silbe (Häuschen A): lang. Doppelter Mitlaut (Häuschen C): kurz.") for w, g in
          [("Ro-se", "lang"), ("Rol-ler", "kurz"), ("Bo-den", "lang"), ("Bril-le", "kurz"), ("Kro-ne", "lang"), ("Wip-pe", "kurz")]],
    ], mix=True),
]
TRENN = ["Erd-bee-re", "Him-bee-re", "Brom-bee-re", "Ze-bra", "Schlan-ge", "Sand-burg", "Wein-trau-ben", "E-le-fant", "Kän-gu-ru", "Le-o-pard", "Ja-gu-ar",
         "Gi-raf-fe", "Kro-ko-dil", "Ba-na-ne", "Ap-fel", "Schmet-ter-ling", "Ei-dech-se", "Ka-nin-chen", "Er-bse", "Kir-sche"]
TRENN.remove("Er-bse")  # Erbse: Erb-se, unten richtig
TRENN.append("Erb-se")
EIN = ["Nest", "Frosch", "Hai", "Ball", "Pferd", "Schaf", "Wurm", "Fuchs"]
sil += [
    lesson("Trenne die Silben durch Striche", "✂️", [syl("d3-st", w.replace("-", ""), w) for w in TRENN[:11]], regel="trennen"),
    lesson("Klatschen: Wie viele Silben?", "👏", [
        ch("d3-st-anz", "Klatsche das Wort langsam. Wie viele Silben hat es?", w.replace("-", ""), ["1", "2", "3", "4"], str(w.count("-") + 1), keep=True,
           explain=f"Geklatscht: {w}" if "-" in w else f"{w} hat nur eine Silbe. Man kann es nicht trennen.")
        for w in ["E-le-fant", "Kän-gu-ru", "Le-o-pard", "Ja-gu-ar", "Schmet-ter-ling", "Nest", "Frosch", "Wein-trau-ben", "Hai", "Ze-bra"]], mix=True),
    lesson("Trennen oder nicht?", "🐸", [syl("d3-st", w.replace("-", ""), w) for w in TRENN[11:]] + [syl("d3-st-ein", w) for w in EIN], mix=True),
    test(15),
]
save("k3-silben-schule.json", unit("d3-silben-schule", "Silbenhäuschen und Silben trennen", "🏠", "#d9a400", sil))

# =====================================================================================
# 3) Verben: Personalformen
# =====================================================================================
KASTEN = ["holen", "wissen", "spucken", "gehen", "schmecken", "freuen"]
LS = [("Ich ___ mich auf die Ferien.", "freuen", "freue"), ("Papa ___ die Zeitung aus dem Briefkasten.", "holen", "holt"),
      ("Ich ___ die Antwort.", "wissen", "weiß"), ("Das Lama ___ ins Gras.", "spucken", "spuckt"),
      ("Wir ___ heute ins Kino.", "gehen", "gehen"), ("Die Suppe ___ lecker.", "schmecken", "schmeckt"),
      ("Du ___ immer alles!", "wissen", "weißt"), ("Ihr ___ euch über das Geschenk.", "freuen", "freut"),
      ("Ich ___ den Ball.", "holen", "hole"), ("Mia ___ zu Fuß zur Schule.", "gehen", "geht"),
      ("Die Äpfel ___ süß.", "schmecken", "schmecken"), ("Spuckst du die Kerne aus? Ja, ich ___ sie aus.", "spucken", "spucke")]
ksk = {"options": KASTEN}


def kasten(s, inf, form):
    return ty("d3-vf-ka", "Wortkasten: holen, wissen, spucken, gehen, schmecken, freuen. Wähle das Verb und schreib es in der richtigen Form.",
              f"{s} ({inf})", form, regel="verben-personalformen")


TAB = [("treten", "trete", "tritt"), ("geben", "gebe", "gibt"), ("nehmen", "nehme", "nimmt"), ("sprechen", "spreche", "spricht"),
       ("helfen", "helfe", "hilft"), ("lesen", "lese", "liest"), ("sehen", "sehe", "sieht"), ("essen", "esse", "isst"),
       ("werfen", "werfe", "wirft"), ("vergessen", "vergesse", "vergisst"), ("laufen", "laufe", "läuft"), ("schlafen", "schlafe", "schläft")]
GAPS = [(1, 2), (0, 2), (1, 2), (0, 1)]


def vtab(rows, gi):
    out = []
    for r, (g1, g2) in zip(rows, [GAPS[(gi + i) % 4] for i in range(len(rows))]):
        out.append([("?" + w) if i in (g1, g2) else w for i, w in enumerate(r)])
    return out


UML = [("graben", "er gräbt"), ("fangen", "er fängt"), ("lassen", "er lässt"), ("waschen", "er wäscht"), ("halten", "er hält"),
       ("fallen", "er fällt"), ("tragen", "er trägt"), ("fahren", "er fährt")]
UMLS = [("Der Hund ___ ein Loch im Garten.", "graben", "gräbt"), ("Die Katze ___ eine Maus.", "fangen", "fängt"),
        ("Oma ___ die Wäsche.", "waschen", "wäscht"), ("Ben ___ die Tür auf.", "halten", "hält"),
        ("Das Blatt ___ vom Baum.", "fallen", "fällt"), ("Mama ___ mich schlafen.", "lassen", "lässt"),
        ("Papa ___ die schwere Kiste.", "tragen", "trägt"), ("Der Bus ___ zur Schule.", "fahren", "fährt")]
VMARK = [
    "Am Morgen [steht|Verb] Nathan auf. Er [wäscht|Verb] sich und [zieht|Verb] sich an. Dann [isst|Verb] er ein Brot.",
    "Die Kinder [laufen|Verb] auf den Pausenhof. Lea [fängt|Verb] den Ball und [wirft|Verb] ihn zu Tim.",
    "Im Herbst [fallen|Verb] die Blätter. Der Wind [bläst|Verb] kräftig, und wir [sammeln|Verb] Kastanien.",
]
verb = [
    lesson("Wortkasten: Lückensätze 1", "🧰", [kasten(*x) for x in LS[:6]], regel="verben-personalformen"),
    lesson("Wortkasten: Lückensätze 2", "🧰", [kasten(*x) for x in LS[6:]], mix=True),
    lesson("Tabelle: Grundform, ich, er", "📋", [
        wtab("d3-vf-tab", "Fülle die Tabelle aus: Grundform – ich – er/sie/es", ["Grundform", "ich", "er/sie/es"], vtab(TAB[i:i + 4], i),
             explain="Bei manchen Verben ändert sich der Selbstlaut: ich gebe – er gibt, ich laufe – er läuft.", regel="verben-personalformen")
        for i in (0, 4, 8)]),
    lesson("Verben mit Umlaut", "🔤", [
        pairs("d3-vf-uml", "Was gehört zusammen? Bei er/sie/es kommt ein Umlaut.", "Wie heißt es mit er? (z. B. er gräbt)", UML[:4]),
        pairs("d3-vf-uml", "Was gehört zusammen? Bei er/sie/es kommt ein Umlaut.", "Wie heißt es mit er? (z. B. er gräbt)", UML[4:]),
        *[ty("d3-vf-ul", "Setze das Verb richtig ein. Denk an den Umlaut!", f"{s} ({inf})", form, regel="verben-personalformen") for s, inf, form in UMLS],
    ]),
    lesson("Verben im Text rot markieren", "🖍️", [mark("d3-vf-mk", "Male alle Verben rot an!", t, colors("Verb")) for t in VMARK]),
    test(15),
]
save("k3-verben-formen.json", unit("d3-verben-formen", "Verben: ich, du, er", "🏃", "#e5484d", verb))

# =====================================================================================
# 4) Fachwörter wie die Lehrerin: Steigerung, Einzahl/Mehrzahl, Artikel
# =====================================================================================
G0, G1, G2 = "Grundstufe", "1. Vergleichsstufe (Komparativ)", "2. Vergleichsstufe (Superlativ)"
STUFEN = [G0, G1, G2]
FW = [("groß – größer – am größten", "größer", G1), ("schnell – schneller – am schnellsten", "am schnellsten", G2),
      ("klein – kleiner – am kleinsten", "klein", G0), ("laut – lauter – am lautesten", "lauter", G1),
      ("hell – heller – am hellsten", "am hellsten", G2), ("dick – dicker – am dicksten", "dick", G0)]
HEAD = ["Grundstufe", "1. Vergleichsstufe", "2. Vergleichsstufe"]
ST1 = [("klein", "kleiner", "am kleinsten"), ("schnell", "schneller", "am schnellsten"), ("hell", "heller", "am hellsten"), ("leise", "leiser", "am leisesten"),
       ("schön", "schöner", "am schönsten"), ("dick", "dicker", "am dicksten"), ("lang", "länger", "am längsten"), ("weich", "weicher", "am weichsten")]
AUS = [("gut", "besser", "am besten"), ("viel", "mehr", "am meisten"), ("hoch", "höher", "am höchsten")]
UMLA = [("alt", "älter", "am ältesten"), ("kalt", "kälter", "am kältesten"), ("warm", "wärmer", "am wärmsten"), ("groß", "größer", "am größten"),
        ("klug", "klüger", "am klügsten"), ("krank", "kränker", "am kränksten"), ("kurz", "kürzer", "am kürzesten"),
        ("gesund", "gesünder|gesunder", "am gesündesten|am gesundesten"), ("schwarz", "schwärzer", "am schwärzesten")]
ESTEN = [("heiß", "heißer", "am heißesten"), ("süß", "süßer", "am süßesten"), ("nass", "nasser|nässer", "am nassesten|am nässesten"),
         ("frisch", "frischer", "am frischesten"), ("laut", "lauter", "am lautesten"), ("bunt", "bunter", "am buntesten")]


def stab(rows, start):
    out = []
    for i, r in enumerate(rows):
        keep = (start + i) % 3
        out.append([w if j == keep else "?" + w for j, w in enumerate(r)])
    return out


UMF = [("der kalte Schauer", "Der Schauer ist ___.", "kalt"), ("das bunte Blatt", "Das Blatt ist ___.", "bunt"),
       ("die müde Katze", "Die Katze ist ___.", "müde"), ("der hohe Turm", "Der Turm ist ___.", "hoch")]
UMR = [("Der Tee ist heiß.", "der ___ Tee", "heiße"), ("Die Suppe ist warm.", "die ___ Suppe", "warme"),
       ("Das Auto ist schnell.", "das ___ Auto", "schnelle"), ("Der Hund ist klein.", "der ___ Hund", "kleine")]
AMARK = [
    "Der [alte|Adjektiv] Baum hat [bunte|Adjektiv] Blätter. Der Wind ist [kalt|Adjektiv].",
    "Lena trinkt [heißen|Adjektiv] Kakao. Ihr [kleiner|Adjektiv] Bruder ist [müde|Adjektiv].",
    "Der Igel ist [rund|Adjektiv] und [stachelig|Adjektiv]. Er frisst [dicke|Adjektiv] Käfer.",
]
MZ = [("der Baum", "die Bäume"), ("das Kind", "die Kinder"), ("die Maus", "die Mäuse"), ("der Apfel", "die Äpfel"), ("das Buch", "die Bücher"),
      ("die Blume", "die Blumen"), ("der Vogel", "die Vögel"), ("das Haus", "die Häuser"), ("die Nuss", "die Nüsse"), ("der Fuchs", "die Füchse")]
ART = [("der", "bestimmter Artikel"), ("die", "bestimmter Artikel"), ("das", "bestimmter Artikel"), ("den", "bestimmter Artikel"), ("dem", "bestimmter Artikel"),
       ("ein", "unbestimmter Artikel"), ("eine", "unbestimmter Artikel"), ("einen", "unbestimmter Artikel"), ("einem", "unbestimmter Artikel")]
fw = [
    lesson("Grundstufe und Vergleichsstufen", "🪜", [
        ch("d3-fw-st", "Wie heißt das Fachwort?", f"{reihe}: Was ist „{w}“?", STUFEN, a,
           "Grundstufe: so ist es. 1. Vergleichsstufe (Komparativ): -er. 2. Vergleichsstufe (Superlativ): am …sten.", regel="fachwoerter")
        for reihe, w, a in FW], regel="fachwoerter"),
    lesson("Steigerungstabelle", "📋", [
        wtab("d3-fw-tab", "Fülle die Lücken aus: Grundstufe – 1. Vergleichsstufe – 2. Vergleichsstufe", HEAD, stab(ST1[i:i + 4], i), regel="fachwoerter")
        for i in (0, 4)]),
    lesson("Ausnahmen: gut, viel, hoch", "⭐", [
        wtab("d3-fw-aus", "Diese Wörter steigert man ganz anders. Fülle die Lücken aus!", HEAD, [["gut", "?besser", "?am besten"], ["?viel", "mehr", "?am meisten"], ["hoch", "?höher", "?am höchsten"]],
             explain="Ausnahmen: gut – besser – am besten, viel – mehr – am meisten, hoch – höher – am höchsten (ohne c!)."),
        ch("d3-fw-aus", "Was ist richtig?", "Mein Bild ist gut, aber deins ist …", ["besser", "guter", "güter"], "besser"),
        ch("d3-fw-aus", "Was ist richtig?", "Tim hat viele Murmeln, Lea hat noch …", ["mehr", "vieler", "mehrer"], "mehr"),
        ch("d3-fw-aus", "Was ist richtig?", "Der Turm ist am …", ["höchsten", "hochsten", "hochesten"], "höchsten"),
    ]),
    lesson("Steigern mit Umlaut", "🔤", [
        wtab("d3-fw-uml", "Hier kommt ein Umlaut dazu (a → ä, o → ö, u → ü). Fülle die Lücken aus!", HEAD, stab(UMLA[i:i + 3], i))
        for i in (0, 3, 6)]),
    lesson("Steigern mit -esten", "🔥", [
        wtab("d3-fw-est", "Nach s, ß, sch, t und z kommt -esten. Fülle die Lücken aus!", HEAD, stab(ESTEN[i:i + 3], i + 1),
             explain="am heißesten, am süßesten, am frischesten: So kann man es besser sprechen.") for i in (0, 3)] + [
        ch("d3-fw-est", "Was ist richtig?", "Der Sommer war am …", ["heißesten", "heißten", "heißsten"], "heißesten"),
        ch("d3-fw-est", "Was ist richtig?", "Dieses Brot ist am …", ["frischesten", "frischsten", "frischten"], "frischesten"),
    ]),
    lesson("Umformen", "🔁", [ty("d3-fw-umf", f"Forme um: {a}", b, c, regel="adjektive") for a, b, c in UMF]
           + [ty("d3-fw-umf", f"Forme um: {a}", b, c, regel="adjektive") for a, b, c in UMR], mix=True),
    lesson("Adjektive grün markieren", "🖍️", [mark("d3-fw-mk", "Male alle Adjektive grün an!", t, colors("Adjektiv")) for t in AMARK]),
    lesson("Einzahl (Singular) und Mehrzahl (Plural)", "👥", [
        ch("d3-fw-ez", "Einzahl (Singular) oder Mehrzahl (Plural)?", w, ["Einzahl (Singular)", "Mehrzahl (Plural)"], a, regel="mehrzahl")
        for w, a in [("die Kinder", "Mehrzahl (Plural)"), ("der Vogel", "Einzahl (Singular)"), ("die Blume", "Einzahl (Singular)"), ("die Blumen", "Mehrzahl (Plural)")]
    ] + [ty("d3-fw-mz", "Schreib die Mehrzahl (Plural) immer mit Artikel!", f"Einzahl (Singular): {e}", m, regel="mehrzahl") for e, m in MZ[:6]], regel="mehrzahl"),
    lesson("Mehrzahl-Tabelle", "📋", [
        wtab("d3-fw-mzt", "Fülle die Tabelle aus. Immer mit Artikel!", ["Einzahl (Singular)", "Mehrzahl (Plural)"],
             [[e, "?" + m] if i % 2 == 0 else ["?" + e, m] for i, (e, m) in enumerate(MZ[k:k + 5])], regel="mehrzahl") for k in (0, 5)]),
    lesson("Artikel (Begleiter)", "🎩", [
        ch("d3-fw-art", "Fachwörter", "Wie nennt man Artikel noch?", ["Begleiter", "Tunwörter", "Wiewörter"], "Begleiter",
           "Artikel begleiten das Nomen: der Hund, eine Katze.", regel="artikel"),
        sort("d3-fw-art", "Bestimmter oder unbestimmter Artikel?", "Bestimmter oder unbestimmter Artikel?", ["bestimmter Artikel", "unbestimmter Artikel"], ART),
        *[ty("d3-fw-artu", "Setze den unbestimmten Artikel ein.", f"{b} {n} → ___ {n}", u, regel="artikel") for b, n, u in
          [("der", "Hund", "ein"), ("die", "Katze", "eine"), ("das", "Pferd", "ein"), ("die", "Schule", "eine")]],
        *[ty("d3-fw-artb", "Setze den bestimmten Artikel ein.", f"{u} {n} → ___ {n}", b, regel="artikel") for u, n, b in
          [("ein", "Apfel", "der"), ("eine", "Birne", "die"), ("ein", "Buch", "das")]],
    ], regel="artikel"),
    test(15),
]
save("k3-fachwoerter.json", unit("d3-fachwoerter", "Fachwörter: Steigern, Einzahl, Artikel", "🎓", "#1f9d5c", fw))

# =====================================================================================
# 5) Fehlertext „Ein schöner Herbsttag“ (Verlängern) + Groß und klein
# =====================================================================================
FEHLER = [("Tak", "Tag", "die Tage"), ("fliekt", "fliegt", "fliegen"), ("Felt", "Feld", "die Felder"), ("bund", "bunt", "bunte"),
          ("Wint", "Wind", "die Winde"), ("vertreipt", "vertreibt", "vertreiben"), ("Kint", "Kind", "die Kinder"), ("Korp", "Korb", "die Körbe"),
          ("hänkt", "hängt", "hängen"), ("wiekt", "wiegt", "wiegen"), ("Hunt", "Hund", "die Hunde"), ("liept", "liebt", "lieben"),
          ("jakt", "jagt", "jagen"), ("Wek", "Weg", "die Wege"), ("Abent", "Abend", "die Abende"), ("fekt", "fegt", "fegen")]
FT = ("Heute ist ein schöner {Tak}. Die Sonne scheint, und ein Drachen {fliekt} hoch über dem {Felt}. Er ist {bund} und hat einen langen Schwanz. "
      "Der kühle {Wint} {vertreipt} die letzten Wolken. Ein {Kint} trägt einen {Korp} voller Äpfel nach Hause. Am Apfelbaum {hänkt} noch eine rote Frucht. "
      "Oma {wiekt} die Äpfel auf der Küchenwaage. Unser {Hunt} Bello {liept} das Laub. Er {jakt} die Blätter über den {Wek}. Am {Abent} {fekt} Papa das Laub zusammen.")
ft_mark = re.sub(r"\{(\w+)\}", r"[\1|Fehler]", FT)
ft_plain = re.sub(r"\{(\w+)\}", r"\1", FT)
assert len(re.findall(r"\{", FT)) == 16
FCOL = [{"key": "Fehler", "label": "Fehler", "color": "#e07a2e"}]
fsent = {w: s for s in re.split(r"(?<=\.) ", ft_plain) for w in re.findall(r"\w+", s)}


def vtab_row(f, r, v, i):
    va = v.split(" ", 1)[1] if v.startswith("die ") else v
    alt = f"?{v}|{va}" if v != va else (f"?{v}|wir {v}" if v.endswith("en") and f[0].islower() else f"?{v}")
    return [f, alt, f"?{r}"]


KLEIN = "am morgen geht lisa in die schule. sie trägt ihre neue jacke. in der pause spielt sie mit ihrer freundin ella. die beiden lachen viel."
KLEIN_SA = "[am|Satzanfang] morgen geht lisa in die schule. [sie|Satzanfang] trägt ihre neue jacke. [in|Satzanfang] der pause spielt sie mit ihrer freundin ella. [die|Satzanfang] beiden lachen viel."
KLEIN_N = "Am [morgen|Nomen] geht [lisa|Nomen] in die [schule|Nomen]. Sie trägt ihre neue [jacke|Nomen]. In der [pause|Nomen] spielt sie mit ihrer [freundin|Nomen] [ella|Nomen]. Die beiden lachen viel."
GROSS_F = "Der Hund [Bellt|Fehler] laut. Die [katze|Fehler] sitzt auf dem [Hohen|Fehler] Dach. Sie [Schaut|Fehler] auf die [straße|Fehler]. Dort fährt ein [Rotes|Fehler] [auto|Fehler]."
fe = [
    lesson("Fehlertext: Fehler finden", "🔍", [
        mark("d3-fe-mk", "Ein schöner Herbsttag: In diesem Text sind Fehler am Wortende. Tippe die falsch geschriebenen Wörter an!", ft_mark, FCOL,
             explain="Verlängern hilft: Tak → die Tage, also Tag.", regel="verlaengern", hideLeft=True),
        ty("d3-fe-anz", "Zähle nach!", "Wie viele Fehler hast du im Text gefunden?", "16", num=True),
    ], regel="verlaengern"),
    lesson("Fehlertext: Richtig schreiben", "✏️", [
        ty("d3-fe-ty", f"Verlängere und schreib das Wort richtig: {f}", fsent[f], r, regel="verlaengern") for f, r, v in FEHLER[:8]]),
    lesson("Fehlertext: Richtig schreiben 2", "✏️", [
        ty("d3-fe-ty", f"Verlängere und schreib das Wort richtig: {f}", fsent[f], r, regel="verlaengern") for f, r, v in FEHLER[8:]]),
    lesson("Tabelle: Wort – Verlängerung – also", "📋", [
        wtab("d3-fe-tab", "Fülle die Tabelle aus: Wie heißt das verlängerte Wort? Wie schreibt man es also?", ["Wort", "Verlängerung", "also"],
             [vtab_row(f, r, v, i) for i, (f, r, v) in enumerate(FEHLER[k:k + 4])], regel="verlaengern") for k in (0, 4, 8, 12)]),
    lesson("Groß oder klein? Verbessere die Fehler!", "🔠", [
        mark("d3-fe-gk", "Verbessere die Fehler! Tippe die Wörter an, die falsch geschrieben sind (groß statt klein oder klein statt groß).", GROSS_F, FCOL,
             explain="Groß: Nomen und Satzanfänge. Klein: Verben und Adjektive.", regel="nomen-gross"),
        mark("d3-fe-sa", "Hier ist alles klein geschrieben. Schritt 1: Tippe alle Satzanfänge an!", KLEIN_SA, [{"key": "Satzanfang", "label": "Satzanfang", "color": "#7a4fd6"}], regel="satzanfang"),
        mark("d3-fe-no", "Schritt 2: Tippe jetzt alle Nomen an! Sie müssen auch groß geschrieben werden.", KLEIN_N, colors("Nomen"), regel="nomen-gross"),
        ty("d3-fe-ab", "Schreib den Satz richtig ab.", "am morgen geht lisa in die schule.", "Am Morgen geht Lisa in die Schule."),
        ty("d3-fe-ab", "Schreib den Satz richtig ab.", "sie trägt ihre neue jacke.", "Sie trägt ihre neue Jacke."),
        ty("d3-fe-ab", "Schreib den Satz richtig ab.", "in der pause spielt sie mit ihrer freundin ella.", "In der Pause spielt sie mit ihrer Freundin Ella."),
    ]),
    test(15),
]
save("k3-fehlertext.json", unit("d3-fehlertext", "Fehlertext: Verlängern und Groß/klein", "🔍", "#e07a2e", fe))

# =====================================================================================
# 6) Wortarten-Fallen + 7) Regelfragen
# =====================================================================================
KEINS = "keins davon"
WA = ["Nomen", "Verb", "Adjektiv", KEINS]
WHY = {
    "sehr": "„sehr“ ist kein Verb (man sagt nicht „ich sehre“) und kein Adjektiv („Der Ball ist sehr“ geht nicht).",
    "viel": "„viel“ sagt, wie viel. Ein Verb ist es nicht: Man sagt nicht „ich viele“.",
    "trotzdem": "„trotzdem“ ist weder Nomen noch Verb noch Adjektiv. Es verbindet Gedanken.",
    "oft": "„oft“ sagt, wie häufig etwas passiert. „ich ofte“ gibt es nicht, also kein Verb.",
    "gern": "„gern“ ist kein Verb: „ich gerne“ ist kein Tun. Das Verb im Satz ist ein anderes Wort.",
    "nicht": "„nicht“ verneint nur. Man kann nichts damit tun, also kein Verb.",
    "dort": "„dort“ sagt, wo etwas ist. Kein Nomen (kein der/die/das davor), kein Verb.",
    "auch": "„auch“ ist ein kleines Füllwort. Keine der drei Wortarten.",
    "und": "„und“ verbindet Wörter. Keine der drei Wortarten.",
}
FALLEN = ["sehr", "viel", "trotzdem", "oft", "gern", "nicht", "dort", "auch"]
SORT1 = [("Schule", "Nomen"), ("Freude", "Nomen"), ("Hund", "Nomen"), ("Blume", "Nomen"), ("springen", "Verb"), ("steht", "Verb"),
         ("lacht", "Verb"), ("malen", "Verb"), ("rot", "Adjektiv"), ("roter", "Adjektiv"), ("müde", "Adjektiv"), ("schnell", "Adjektiv"),
         ("sehr", KEINS), ("oft", KEINS), ("nicht", KEINS), ("dort", KEINS)]
SORT2 = [("Mut", "Nomen"), ("Tante", "Nomen"), ("Wald", "Nomen"), ("Kakao", "Nomen"), ("isst", "Verb"), ("singen", "Verb"),
         ("fliegt", "Verb"), ("weiß", "Verb"), ("blauen", "Adjektiv"), ("kalt", "Adjektiv"), ("lustige", "Adjektiv"), ("weich", "Adjektiv"),
         ("viel", KEINS), ("trotzdem", KEINS), ("gern", KEINS), ("auch", KEINS)]
CWA = colors("Nomen", "Verb", "Adjektiv")
FMARK = [
    "Der [Hund|Nomen] [steht|Verb] sehr [still|Adjektiv] im [Garten|Nomen].",
    "Lea [malt|Verb] oft mit dem [roten|Adjektiv] [Stift|Nomen].",
    "Ich [esse|Verb] gern [süße|Adjektiv] [Kirschen|Nomen], aber nicht [saure|Adjektiv].",
    "Dort [liegt|Verb] auch ein [blauer|Adjektiv] [Ball|Nomen].",
    "Es [regnet|Verb], trotzdem [spielen|Verb] die [Kinder|Nomen] viel [draußen|Adjektiv].",
]
FMARK[4] = "Es [regnet|Verb], trotzdem [spielen|Verb] die [Kinder|Nomen] viel im [nassen|Adjektiv] [Sand|Nomen]."
NOM4 = ["Menschen", "Tiere", "Pflanzen", "Dinge"]
NS = [("Lehrerin", "Menschen"), ("Opa", "Menschen"), ("Bäcker", "Menschen"), ("Freundin", "Menschen"), ("Fuchs", "Tiere"), ("Igel", "Tiere"),
      ("Schnecke", "Tiere"), ("Adler", "Tiere"), ("Tulpe", "Pflanzen"), ("Eiche", "Pflanzen"), ("Gras", "Pflanzen"), ("Kaktus", "Pflanzen"),
      ("Schere", "Dinge"), ("Tasse", "Dinge"), ("Fahrrad", "Dinge"), ("Lampe", "Dinge")]
WOLKE = [
    "Haus [bunt|Adjektiv] laufen [klein|Adjektiv] Baum sehr [lustig|Adjektiv] singt [weich|Adjektiv] Katze oft [hell|Adjektiv] Tisch [nass|Adjektiv] gern",
    "[schnelle|Adjektiv] Wolke springen [dunkel|Adjektiv] auch [süß|Adjektiv] Ball schreibt [laute|Adjektiv] nicht Blume [freundlich|Adjektiv] dort",
]
RF7 = [
    ("Woran erkennst du Nomen?", ["Man kann der, die oder das davorsetzen.", "Sie sagen, was jemand tut.", "Sie sagen, wie etwas ist.", "Sie stehen immer am Satzanfang."],
     "Artikelprobe: der Hund, die Freude. Nomen schreibt man groß."),
    ("Woran erkennst du Verben?", ["Man kann ich, du, er davorsetzen, und das Wort verändert sich.", "Man schreibt sie groß.", "Sie stehen immer hinter einem Artikel.", "Jedes kurze Wort ist ein Verb."],
     "ich-Probe: ich laufe, du läufst, er läuft. „sehr“ oder „oft“ kann man so nicht verändern."),
    ("Woran erkennst du Adjektive?", ["Man kann fragen: Wie ist es? Und man kann sie oft steigern.", "Sie haben immer einen Artikel.", "Sie sagen, was jemand tut.", "Sie enden immer auf -en."],
     "Wie ist der Ball? rot. schnell – schneller – am schnellsten."),
    ("Vor welcher Wortart stehen Artikel?", ["vor Nomen", "vor Verben", "vor Adjektiven allein", "am Satzende"],
     "Artikel begleiten Nomen. Manchmal steht ein Adjektiv dazwischen: der rote Ball."),
    ("Wie schreibt man Nomen?", ["groß", "klein", "mal groß, mal klein"], "Nomen schreibt man immer groß."),
    ("Welches Wort kann man steigern?", ["schnell", "laufen", "Tisch", "sehr"], "schnell – schneller – am schnellsten. Das geht nur mit Adjektiven."),
    ("Ist „sehr“ ein Verb?", ["Nein, man kann nicht „ich sehre“ sagen.", "Ja, weil es kurz ist.", "Ja, weil es klein geschrieben wird."],
     "Klein geschrieben heißt nicht Verb. Mach die ich-Probe!"),
    ("Welche Wortart ist „blauen“ in „die blauen Schuhe“?", ["Adjektiv", "Nomen", "Verb"], "Wie sind die Schuhe? blau. Die Endung -en ändert nichts: Es bleibt ein Adjektiv."),
    ("Welche Wortart ist „steht“ in „Der Baum steht im Wald“?", ["Verb", "Adjektiv", "Nomen"], "ich stehe, er steht: Das ist ein Verb."),
    ("Welche Probe zeigt dir ein Verb?", ["ich-Probe: ich laufe", "Artikelprobe: der Lauf", "Wie-Probe: Wie ist es?"], "Mit der ich-Probe findest du Verben."),
]
wf = [
    lesson("Wortarten-Fallen", "🪤", [
        ch("d3-wf-fa", "Welche Wortart ist das? Pass auf, das ist eine Falle!", f"„{w}“", WA, KEINS, WHY[w], regel="wortarten-fallen") for w in FALLEN], mix=True, regel="wortarten-fallen"),
    lesson("Sortieren mit Fallen 1", "🗂️", [sort("d3-wf-s1", "Nomen, Verb, Adjektiv oder keins davon? Sortiere!", "Welche Wortart?", WA, SORT1, regel="wortarten-fallen")]),
    lesson("Sortieren mit Fallen 2", "🗂️", [sort("d3-wf-s2", "Nomen, Verb, Adjektiv oder keins davon? Sortiere!", "Welche Wortart?", WA, SORT2, regel="wortarten-fallen")]),
    lesson("Im Text: blau, rot, grün", "🖍️", [
        mark("d3-wf-mk", "Male Nomen blau, Verben rot und Adjektive grün an. Achtung, Fallen: Manche Wörter bekommen keine Farbe!", t, CWA, why=WHY,
             regel="wortarten-fallen") for t in FMARK]),
    lesson("Nomen sortieren", "👥", [sort("d3-wf-ns", "Sind es Menschen, Tiere, Pflanzen oder Dinge?", "Menschen, Tiere, Pflanzen oder Dinge?", NOM4, NS)]),
    lesson("Wortwolke: Adjektive finden", "☁️", [
        mark("d3-wf-wo", "Wortwolke: Finde alle Adjektive und male sie grün an!", t, colors("Adjektiv"), why=WHY, cloud=True) for t in WOLKE]),
    lesson("Regelfragen", "❓", [ch("d3-wf-rf", "Regelfrage: Was stimmt?", q, opts, opts[0], ex, keep=False) for q, opts, ex in RF7], mix=True),
    test(15),
]
save("k3-wortarten-fallen.json", unit("d3-wortarten-fallen", "Wortarten-Fallen und Regelfragen", "🪤", "#3b6fd8", wf))

# =====================================================================================
# 9) Einladung: Stichpunkte in 5 Farben
# =====================================================================================
SP = {"Wer": "#e5484d", "Anlass": "#3b6fd8", "Wann": "#1f9d5c", "Ort": "#f2b705", "Mitbringen": "#8b5a2b"}
SPC = [{"key": k, "label": k + ("?" if k in ("Wer", "Wann") else ""), "color": c} for k, c in SP.items()]
SPT = "Stichpunkt-Farben (keine Wortarten!): Wer rot, Anlass blau, Wann grün, Ort gelb, Mitbringen braun. Markiere!"
EIN_TEXTE = [
    "Liebe [Lea|Wer], ich lade dich zu meinem [Geburtstag|Anlass] ein. Wir feiern [am Samstag, 6. Dezember, um 15 Uhr|Wann] [im Hallenbad|Ort]. Bitte bring [deine Badesachen|Mitbringen] mit. Dein [Nathan|Wer]",
    "Hallo [Ben|Wer], wir machen eine [Halloween-Party|Anlass]! Sie ist [am Freitag, 31. Oktober, um 17 Uhr|Wann] [bei uns im Garten|Ort]. Bring [eine Taschenlampe|Mitbringen] mit! Viele Grüße von [Mia|Wer]",
    "Liebe [Oma|Wer], wir laden dich zu unserem [Weihnachtskonzert|Anlass] ein. Es beginnt [am 18. Dezember um 18 Uhr|Wann] [in der Turnhalle|Ort]. Bitte bring [ein Kissen|Mitbringen] mit. Deine [Klasse 3b|Wer]",
]
STICH = [
    ("Liebe Lea, ich lade dich zu meinem Geburtstag ein. Wir feiern am Samstag, 6. Dezember, um 15 Uhr im Hallenbad. Bitte bring deine Badesachen mit. Dein Nathan",
     [("Anlass?", "Geburtstag", ["mein Geburtstag", "Nathans Geburtstag"]), ("Wann? Die Uhrzeit:", "15 Uhr", ["um 15 Uhr", "15:00 Uhr", "15.00 Uhr"]),
      ("Ort?", "Hallenbad", ["im Hallenbad", "das Hallenbad"]), ("Mitbringen?", "Badesachen", ["deine Badesachen", "die Badesachen"])]),
    ("Hallo Ben, wir machen eine Halloween-Party! Sie ist am Freitag, 31. Oktober, um 17 Uhr bei uns im Garten. Bring eine Taschenlampe mit! Viele Grüße von Mia",
     [("Wer lädt ein?", "Mia", []), ("Wann? Das Datum:", "31. Oktober", ["Freitag, 31. Oktober", "am Freitag, 31. Oktober", "31.10."]),
      ("Ort?", "Garten", ["im Garten", "bei uns im Garten", "bei Mia im Garten"]), ("Mitbringen?", "Taschenlampe", ["eine Taschenlampe"])]),
]
DENK = ["Wen lade ich ein?", "Wozu? (Anlass)", "Wann? Datum und Uhrzeit!", "Wo?", "Woran denken? (Mitbringen)", "Wer lädt ein?", "Gruß!"]
el = [
    lesson("Stichpunkte in 5 Farben", "🖍️", [mark("d3-es-mk", SPT, t, SPC, gehoert=True,
                                                  explain="Mit den Stichpunkten vergisst du nichts: Wer, Anlass, Wann (Datum und Uhrzeit!), Ort und was man mitbringen soll.") for t in EIN_TEXTE],
           regel="einladung"),
    lesson("Stichpunkte ergänzen", "📝", [ty("d3-es-st", f"Lies die Einladung und ergänze den Stichpunkt: {q}", txt, a, also=al, letter=True)
                                          for txt, qs in STICH for q, a, al in qs]),
    lesson("Was fehlt?", "🔎", [
        ch("d3-es-fehlt", "Welcher Stichpunkt fehlt in dieser Einladung?", "Liebe Emma, ich lade dich zu meiner Übernachtungsparty ein. Wir feiern am Freitag, 9. Januar, bei mir zu Hause. Bring deinen Schlafsack mit. Deine Sofia",
           ["die Uhrzeit", "der Ort", "der Anlass", "wer einlädt"], "die Uhrzeit", "Bei Wann? immer Datum UND Uhrzeit aufschreiben!", letter=True, big=False),
        ch("d3-es-fehlt", "Welcher Stichpunkt fehlt in dieser Einladung?", "Lieber Tim, ich lade dich zu meinem Geburtstag ein. Wir feiern am Sonntag, 14. Juni, um 14 Uhr. Bring gute Laune mit! Dein Jonas",
           ["der Ort", "die Uhrzeit", "der Anlass", "der Gruß"], "der Ort", "Wo? Ohne Ort weiß Tim nicht, wohin er gehen soll.", letter=True, big=False),
        ch("d3-es-fehlt", "Welcher Stichpunkt fehlt in dieser Einladung?", "Liebe Klasse 3a, wir laden euch am Montag, 2. März, um 10 Uhr in die Aula ein. Bitte bringt etwas zu trinken mit. Eure Klasse 3b",
           ["der Anlass", "der Ort", "das Datum", "die Uhrzeit"], "der Anlass", "Wozu? Die 3a weiß nicht, was gefeiert wird.", letter=True, big=False),
    ]),
    lesson("Meine eigene Einladung", "💌", [photo("d3-es-eigene", "Schreib eine eigene Einladung auf ein Blatt. Denk an alles in der Denkblase! Mach dann ein Foto.", show=DENK)]),
    test(10),
]
save("k3-einladung-stichpunkte.json", unit("d3-einladung-stichpunkte", "Einladung: Stichpunkte", "💌", "#7a4fd6", el))
print("Fertig.")
