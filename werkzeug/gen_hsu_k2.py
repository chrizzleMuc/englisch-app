# Erzeugt HSU (Sachunterricht) 2. Klasse: inhalte/hsu/k2-*.json
# Vertieft die Themen der 1. Klasse nach LehrplanPLUS Bayern HSU 1/2 (Inhaltsverzeichnis vom 2026-12-27).
# Eigene Aufgaben, nichts aus Büchern oder Apps kopiert. Jede Antwort erklärt kurz, warum.
import json, re, sys, os, random

OUT = sys.argv[1] if len(sys.argv) > 1 else "inhalte"
R = random.Random(2732)
ids = set()

def slug(s):
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:28] or "x"

def uid(i):
    n, k = i, 2
    while n in ids: n = f"{i}-{k}"; k += 1
    ids.add(n); return n

def bild(p, task, options, answer, explain=None, pic=None):
    assert answer in options, (task, answer)
    o = list(options); R.shuffle(o)
    t = {"kind": "choice", "id": uid(f"{p}-{slug(task)}"), "task": task, "prompt": task, "options": o, "answer": answer, "picOptions": True}
    if pic: t["pic"] = pic
    if explain: t["explain"] = explain
    return t

def ch(p, task, options, answer, explain=None, pic=None, keep=False):
    assert answer in options, (task, answer)
    o = list(options)
    if not keep: R.shuffle(o)
    t = {"kind": "choice", "id": uid(f"{p}-{slug(task)}"), "task": task, "prompt": task, "options": o, "answer": answer}
    if keep: t["keepOrder"] = True
    if pic: t["pic"] = pic
    if explain: t["explain"] = explain
    return t

def stimmt(p, aussage, ja, explain=None, pic=None):
    t = {"kind": "choice", "id": uid(f"{p}-{slug(aussage)}"), "task": f"Stimmt das? {aussage}", "prompt": aussage,
         "options": ["✅", "❌"], "answer": "✅" if ja else "❌", "picOptions": True, "keepOrder": True}
    if pic: t["pic"] = pic
    if explain: t["explain"] = explain
    return t

def bildsort(p, task, groups, items):
    return {"kind": "sort", "pics": True, "task": task, "groups": groups,
            "items": [{"id": uid(f"{p}-{slug(n)}"), "pic": e, "text": n, "group": g} for e, n, g in items]}

def sort(p, task, groups, items):
    return {"kind": "sort", "task": task, "review": task, "groups": groups,
            "items": [{"id": uid(f"{p}-{slug(t)}"), "text": t, "group": g} for t, g in items]}

def reihe(p, task, tiles, explain=None, pics=False):
    t = {"kind": "order", "id": uid(f"{p}-{slug(task + ' ' + tiles[0])}"), "task": task, "tiles": tiles}
    if pics: t["pics"] = True
    if explain: t["explain"] = explain
    return t

def pairs(p, task, prs):
    return {"kind": "pairs", "task": task, "review": task, "pairs": [{"id": uid(f"{p}-{slug(a)}"), "a": a, "b": b} for a, b in prs]}

def lesson(title, icon, tasks, mix=True):
    l = {"title": title, "icon": icon, "tasks": tasks}
    if mix: l["mix"] = True
    return l

def test(n=10): return {"title": "Test", "icon": "⭐", "test": True, "count": n}
def unit(id_, title, image, color, lessons): return {"id": id_, "type": "schule", "title_de": title, "image": image, "color": color, "lessons": lessons}
units = []

# ---------- 1. Tiere im Winter ----------
p = "h2-winter"
units.append(("k2-tiere-winter.json", unit(p, "Tiere im Winter", "🦔", "#a0663a", [
    lesson("Wer macht was im Winter?", "❄️", [
        bildsort(f"{p}-s1", "Wie verbringt das Tier den Winter?", ["😴 Winterschlaf", "🛏️ Winterruhe", "🏃 aktiv"], [
            ("🦔", "Igel", "😴 Winterschlaf"), ("🦇", "Fledermaus", "😴 Winterschlaf"), ("🐿️", "Eichhörnchen", "🛏️ Winterruhe"), ("🐻", "Braunbär", "🛏️ Winterruhe"),
            ("🦊", "Fuchs", "🏃 aktiv"), ("🦌", "Reh", "🏃 aktiv"), ("🐦", "Meise", "🏃 aktiv")]),
        ch(p, "Was ist Winterschlaf?", ["Das Tier schläft den ganzen Winter fest und frisst nichts.", "Das Tier wacht manchmal auf und frisst.", "Das Tier fliegt in den Süden."], "Das Tier schläft den ganzen Winter fest und frisst nichts.", "Beim Winterschlaf wird das Tier ganz kalt, das Herz schlägt langsam. Es lebt von seinem Fett."),
        ch(p, "Was ist Winterruhe?", ["Das Tier schläft viel, wacht aber auf und frisst von seinem Vorrat.", "Das Tier schläft nie.", "Das Tier friert ein."], "Das Tier schläft viel, wacht aber auf und frisst von seinem Vorrat.", "Das Eichhörnchen wacht auf und holt sich Nüsse aus seinem Versteck."),
        ch(p, "Was ist Winterstarre?", ["Das Tier wird ganz steif und kalt, bis es wieder warm wird.", "Das Tier rennt herum.", "Das Tier baut ein Nest."], "Das Tier wird ganz steif und kalt, bis es wieder warm wird.", "Frösche, Eidechsen und Insekten fallen in Winterstarre."),
        bild(p, "Welches Tier fällt in Winterstarre?", ["🐸", "🦊", "🐦"], "🐸", "Frösche verstecken sich im Schlamm und werden ganz starr."),
        bild(p, "Wo hält der Igel Winterschlaf?", ["🍂", "🏖️", "🏠"], "🍂", "Der Igel schläft in einem Haufen aus Laub und Zweigen."),
        bild(p, "Was frisst sich der Igel im Herbst an?", ["🐛", "🍫", "🍕"], "🐛", "Der Igel frisst Käfer, Würmer und Schnecken und wird dick. Von dem Fett lebt er im Winter."),
        stimmt(p, "Das Eichhörnchen versteckt im Herbst Nüsse.", True, "Im Winter sucht es seine Verstecke wieder. Manche findet es nicht, daraus wachsen neue Bäume."),
        stimmt(p, "Der Fuchs hält Winterschlaf.", False, "Der Fuchs bleibt wach. Er bekommt ein dickes Winterfell."),
        stimmt(p, "Viele Vögel fliegen im Herbst in den warmen Süden.", True, "Zugvögel wie Storch und Schwalbe fliegen nach Afrika. Meisen und Spatzen bleiben hier."),
        bild(p, "Welcher Vogel fliegt im Winter in den Süden?", ["🐦", "🦉", "🐔"], "🐦", "Die Schwalbe ist ein Zugvogel. Im Frühling kommt sie zurück."),
        ch(p, "Wie kann man Vögeln im Winter helfen?", ["Futter ins Vogelhaus streuen", "Brot ins Wasser werfen", "Die Vögel fangen"], "Futter ins Vogelhaus streuen", "Körner und Meisenknödel helfen. Brot ist nicht gut für Vögel."),
        stimmt(p, "Man darf einen schlafenden Igel einfach aufwecken.", False, "Wird der Igel geweckt, verbraucht er zu viel Kraft. Lass ihn schlafen!"),
        ch(p, "Was bekommt das Reh im Winter?", ["ein dickeres, graues Fell", "Federn", "Stacheln"], "ein dickeres, graues Fell", "Das Winterfell hält warm."),
    ]),
    test(10)])))

# ---------- 2. Bauernhof ----------
p = "h2-hof"
units.append(("k2-bauernhof.json", unit(p, "Tiere auf dem Bauernhof", "🐮", "#6b8e23", [
    lesson("Was gibt uns das Tier?", "🥛", [
        bild(p, "Von welchem Tier bekommen wir Milch?", ["🐮", "🐔", "🐷"], "🐮", "Die Kuh gibt Milch. Daraus macht man auch Käse, Butter und Joghurt."),
        bild(p, "Von welchem Tier bekommen wir Eier?", ["🐔", "🐑", "🐴"], "🐔", "Das Huhn legt fast jeden Tag ein Ei."),
        bild(p, "Von welchem Tier bekommen wir Wolle?", ["🐑", "🐮", "🦆"], "🐑", "Das Schaf wird im Frühling geschoren. Aus der Wolle strickt man Pullover."),
        bild(p, "Was macht man aus Milch?", ["🧀", "🍞", "🍯"], "🧀", "Käse wird aus Milch gemacht."),
        bild(p, "Was kommt von der Biene?", ["🍯", "🥛", "🥚"], "🍯", "Bienen machen Honig aus dem süßen Saft der Blüten."),
        stimmt(p, "Butter wird aus Milch gemacht.", True, "Butter macht man aus der Sahne der Milch."),
        stimmt(p, "Wolle kommt vom Schwein.", False, "Wolle kommt vom Schaf."),
    ]),
    lesson("Tiermutter und Tierkind", "🐣", [
        pairs(f"{p}-kind", "Wie heißt das Tierkind?", [("Kuh", "Kalb"), ("Pferd", "Fohlen"), ("Schaf", "Lamm"), ("Schwein", "Ferkel"), ("Huhn", "Küken")]),
        pairs(f"{p}-mann", "Wie heißt das Männchen?", [("Kuh", "Stier"), ("Huhn", "Hahn"), ("Schwein", "Eber"), ("Schaf", "Schafbock"), ("Ziege", "Ziegenbock")]),
        bild(p, "Welches Tier ist ein Küken?", ["🐥", "🐷", "🐮"], "🐥", "Das Küken schlüpft aus dem Ei."),
        bild(p, "Welches Tier ist das Fohlen?", ["🐴", "🐑", "🐔"], "🐴", "Das Fohlen ist ein Pferdekind."),
    ]),
    lesson("Was fressen sie?", "🌾", [
        bild(p, "Was frisst die Kuh?", ["🌿", "🍖", "🐟"], "🌿", "Kühe fressen Gras und Heu. Sie kauen das Futter zweimal: Sie sind Wiederkäuer."),
        bild(p, "Was frisst das Huhn gern?", ["🌽", "🍰", "🍖"], "🌽", "Hühner picken Körner und Würmer."),
        stimmt(p, "Kühe kauen ihr Futter zweimal.", True, "Kühe sind Wiederkäuer: Das Futter kommt aus dem Magen wieder ins Maul."),
        stimmt(p, "Schweine schwitzen gern in der Sonne.", False, "Schweine können kaum schwitzen. Darum suhlen sie sich im Schlamm, das kühlt."),
        bildsort(f"{p}-ort", "Wo wohnt das Tier auf dem Hof?", ["🐄 Stall", "🐔 Hühnerstall", "🏠 im Haus"], [
            ("🐮", "Kuh", "🐄 Stall"), ("🐴", "Pferd", "🐄 Stall"), ("🐷", "Schwein", "🐄 Stall"), ("🐔", "Huhn", "🐔 Hühnerstall"), ("🐥", "Küken", "🐔 Hühnerstall"), ("🐱", "Katze", "🏠 im Haus"), ("🐶", "Hund", "🏠 im Haus")]),
    ]),
    test(10)])))

# ---------- 3. Frühblüher ----------
p = "h2-blumen"
units.append(("k2-fruehblueher.json", unit(p, "Frühblüher und Pflanzen", "🌷", "#d0558a", [
    lesson("Frühblüher", "🌷", [
        ch(p, "Was sind Frühblüher?", ["Blumen, die im Frühling als Erste blühen", "Blumen, die nur im Herbst blühen", "Bäume im Winter"], "Blumen, die im Frühling als Erste blühen", "Schneeglöckchen, Krokus, Tulpe und Osterglocke blühen schon im März."),
        ch(p, "Woher haben Frühblüher so früh ihre Kraft?", ["aus der Zwiebel oder Knolle in der Erde", "aus dem Schnee", "aus den Blättern der Bäume"], "aus der Zwiebel oder Knolle in der Erde", "In der Zwiebel ist Nahrung gespeichert. Damit kann die Blume schnell wachsen."),
        ch(p, "Welche Blume blüht oft sogar im Schnee?", ["das Schneeglöckchen", "die Sonnenblume", "die Rose"], "das Schneeglöckchen", "Das Schneeglöckchen hat weiße Blüten, die wie Glöckchen hängen."),
        bild(p, "Welche Blume ist eine Tulpe?", ["🌷", "🌻", "🌹"], "🌷", "Die Tulpe wächst aus einer Zwiebel."),
        stimmt(p, "Die Sonnenblume ist ein Frühblüher.", False, "Die Sonnenblume blüht im Sommer."),
        stimmt(p, "Die Tulpe wächst aus einer Zwiebel.", True, "Auch Osterglocke und Krokus wachsen aus Zwiebeln oder Knollen."),
        ch(p, "Warum blühen Frühblüher so früh?", ["Die Bäume haben noch keine Blätter, so bekommen die Blumen viel Licht.", "Weil sie Schnee mögen.", "Weil sie im Sommer schlafen."], "Die Bäume haben noch keine Blätter, so bekommen die Blumen viel Licht.", "Später machen die Blätter der Bäume Schatten auf dem Boden."),
    ]),
    lesson("Was Pflanzen brauchen", "🌱", [
        bild(p, "Was braucht eine Pflanze zum Wachsen?", ["💧", "🍫", "📺"], "💧", "Pflanzen brauchen Wasser, Licht, Luft, Erde und Wärme."),
        bild(p, "Was braucht eine Pflanze noch?", ["☀️", "🎈", "🧸"], "☀️", "Ohne Licht werden Pflanzen gelb und schwach."),
        reihe(p, "Wie wächst eine Bohne? Bring die Bilder in die richtige Reihenfolge.", ["🥜", "🌱", "🌿", "🪴"], "Erst der Samen, dann der Keimling, dann wächst die Pflanze.", pics=True),
        stimmt(p, "Eine Pflanze im dunklen Schrank wächst gut.", False, "Ohne Licht wird die Pflanze blass und schwach."),
        stimmt(p, "Die Wurzeln holen Wasser aus der Erde.", True, "Die Wurzeln halten die Pflanze fest und trinken Wasser."),
        pairs(f"{p}-teile", "Welcher Pflanzenteil macht was?", [("Wurzel", "hält fest und holt Wasser"), ("Stängel", "trägt die Blätter und Blüte"), ("Blatt", "fängt Sonnenlicht"), ("Blüte", "lockt Bienen an")]),
    ]),
    test(10)])))

# ---------- 4. Wasser und Luft ----------
p = "h2-wasser"
units.append(("k2-wasser-luft.json", unit(p, "Wasser und Luft", "💧", "#2f8fb0", [
    lesson("Eis, Wasser, Dampf", "🧊", [
        bildsort(f"{p}-z", "Ist das Wasser fest, flüssig oder gasförmig?", ["🧊 fest", "💧 flüssig", "☁️ gasförmig"], [
            ("🧊", "Eiswürfel", "🧊 fest"), ("⛄", "Schneemann", "🧊 fest"), ("💧", "Tropfen", "💧 flüssig"), ("🌧️", "Regen", "💧 flüssig"), ("☕", "Dampf über dem Tee", "☁️ gasförmig")]),
        ch(p, "Was passiert, wenn Eis warm wird?", ["Es schmilzt und wird zu Wasser.", "Es wird härter.", "Es wird zu Sand."], "Es schmilzt und wird zu Wasser.", "Ab 0 Grad schmilzt Eis."),
        ch(p, "Was passiert, wenn Wasser sehr kalt wird?", ["Es gefriert zu Eis.", "Es wird heiß.", "Es verschwindet."], "Es gefriert zu Eis.", "Unter 0 Grad wird Wasser zu Eis."),
        ch(p, "Was passiert, wenn man Wasser kocht?", ["Es wird zu Dampf.", "Es wird zu Eis.", "Es wird blau."], "Es wird zu Dampf.", "Bei 100 Grad kocht Wasser. Der Dampf steigt auf."),
        stimmt(p, "Eine Pfütze trocknet in der Sonne aus.", True, "Das Wasser verdunstet und steigt als Wasserdampf in die Luft."),
    ]),
    lesson("Schwimmt oder sinkt?", "⛵", [
        bildsort(f"{p}-ss", "Schwimmt es oder sinkt es?", ["🏊 schwimmt", "⚓ sinkt"], [
            ("🪵", "Holz", "🏊 schwimmt"), ("🦆", "Gummiente", "🏊 schwimmt"), ("🍎", "Apfel", "🏊 schwimmt"), ("🎈", "Luftballon", "🏊 schwimmt"),
            ("🪨", "Stein", "⚓ sinkt"), ("🔑", "Schlüssel", "⚓ sinkt"), ("🔩", "Schraube", "⚓ sinkt"), ("🪙", "Münze", "⚓ sinkt")]),
        stimmt(p, "Ein schweres Schiff aus Eisen kann schwimmen.", True, "Weil im Schiff viel Luft ist und es eine große Form hat."),
        stimmt(p, "Ein kleiner Stein schwimmt.", False, "Ein Stein ist schwerer als das Wasser, das er verdrängt. Er sinkt."),
    ]),
    lesson("Luft", "🌬️", [
        ch(p, "Kann man Luft sehen?", ["Nein, aber man kann sie spüren.", "Ja, sie ist blau.", "Ja, sie ist grün."], "Nein, aber man kann sie spüren.", "Wenn der Wind weht, spürst du die Luft auf der Haut."),
        stimmt(p, "In einem leeren Glas ist Luft.", True, "Drück ein Glas mit der Öffnung nach unten ins Wasser: Das Wasser kommt nicht hinein, weil Luft drin ist."),
        bild(p, "Was wird mit Luft gefüllt?", ["🎈", "🍎", "📖"], "🎈", "Ein Luftballon ist mit Luft gefüllt."),
        ch(p, "Was ist Wind?", ["Luft, die sich bewegt", "Wasser, das fällt", "Licht von der Sonne"], "Luft, die sich bewegt", "Wind kann einen Drachen steigen lassen oder ein Windrad drehen."),
        bild(p, "Was braucht Wind, damit es geht?", ["🪁", "🚲", "🧸"], "🪁", "Der Drachen steigt nur, wenn Wind weht."),
    ]),
    test(10)])))

# ---------- 5. Wetter ----------
p = "h2-wetter"
units.append(("k2-wetter.json", unit(p, "Wetter", "🌦️", "#3b6fd8", [
    lesson("Wetterzeichen", "🌈", [
        bild(p, "Welches Zeichen bedeutet Regen?", ["🌧️", "☀️", "❄️"], "🌧️"), bild(p, "Welches Zeichen bedeutet Schnee?", ["❄️", "🌧️", "🌩️"], "❄️"),
        bild(p, "Welches Zeichen bedeutet Gewitter?", ["🌩️", "☀️", "🌦️"], "🌩️", "Bei Gewitter gibt es Blitz und Donner."), bild(p, "Welches Zeichen bedeutet Wind?", ["🌬️", "☀️", "❄️"], "🌬️"),
        bild(p, "Was siehst du, wenn Sonne und Regen zusammenkommen?", ["🌈", "⛄", "🌙"], "🌈", "Der Regenbogen entsteht, wenn die Sonne durch Regentropfen scheint."),
        ch(p, "Womit misst man, wie warm es ist?", ["mit dem Thermometer", "mit dem Lineal", "mit der Uhr"], "mit dem Thermometer", "Die Temperatur misst man in Grad Celsius.", pic="🌡️"),
        ch(p, "Was bedeutet: Es hat minus 5 Grad?", ["Es ist kalt, Wasser gefriert.", "Es ist heiß.", "Es regnet sicher."], "Es ist kalt, Wasser gefriert.", "Unter 0 Grad ist es frostig."),
    ]),
    lesson("Kleidung zum Wetter", "🧥", [
        bild(p, "Was ziehst du bei Regen an?", ["🧥", "🩳", "🩴"], "🧥", "Bei Regen helfen Regenjacke, Gummistiefel und Schirm."),
        bild(p, "Was brauchst du bei Schnee?", ["🧤", "🕶️", "🩳"], "🧤", "Handschuhe, Mütze und Schal halten warm."),
        bild(p, "Was hilft bei viel Sonne?", ["🧢", "🧣", "🧤"], "🧢", "Eine Kappe schützt vor Sonnenbrand. Sonnencreme auch!"),
        bild(p, "Was nimmst du mit, wenn es regnet?", ["☂️", "🛷", "🏐"], "☂️"),
        stimmt(p, "Bei Gewitter sollte man unter einem einzelnen Baum stehen.", False, "Blitze schlagen oft in hohe Bäume ein. Geh lieber in ein Haus."),
    ]),
    test(10)])))

# ---------- 6. Müll trennen ----------
p = "h2-muell"
units.append(("k2-muell.json", unit(p, "Müll trennen", "🥫", "#4f8a3c", [
    lesson("In welche Tonne?", "🥫", [
        bildsort(f"{p}-s1", "In welche Tonne gehört der Müll?", ["🟨 Gelber Sack", "🟦 Papier", "🟫 Bio"], [
            ("🥫", "Dose", "🟨 Gelber Sack"), ("🥤", "Plastikbecher", "🟨 Gelber Sack"), ("🧴", "Shampooflasche", "🟨 Gelber Sack"), ("📦", "Karton", "🟦 Papier"),
            ("📒", "altes Heft", "🟦 Papier"), ("🍌", "Bananenschale", "🟫 Bio"), ("🍎", "Apfelrest", "🟫 Bio"), ("🥚", "Eierschale", "🟫 Bio")]),
        ch(p, "Wohin kommt eine leere Glasflasche?", ["in den Glascontainer", "in den Biomüll", "in die Papiertonne"], "in den Glascontainer", "Glas wird nach Farben getrennt: weiß, grün und braun."),
        ch(p, "Was gehört in den Restmüll?", ["ein kaputtes Spielzeug aus vielen Teilen", "eine Zeitung", "eine Apfelschale"], "ein kaputtes Spielzeug aus vielen Teilen", "Restmüll ist alles, was nicht in die anderen Tonnen passt."),
        ch(p, "Wohin gehören alte Batterien?", ["in die Batterie-Sammelbox", "in den Biomüll", "in den Gelben Sack"], "in die Batterie-Sammelbox", "Batterien sind giftig. Im Supermarkt gibt es Sammelboxen."),
        ch(p, "Warum trennen wir Müll?", ["Damit man daraus Neues machen kann.", "Damit die Tonnen bunt sind.", "Weil es lustig ist."], "Damit man daraus Neues machen kann.", "Aus altem Papier wird neues Papier. Das nennt man Recycling."),
        ch(p, "Wie macht man weniger Müll?", ["eine Brotdose statt Alufolie nehmen", "alles doppelt einpacken", "jeden Tag neue Plastiktüten kaufen"], "eine Brotdose statt Alufolie nehmen", "Am besten ist Müll, der gar nicht erst entsteht."),
        stimmt(p, "Aus Bioabfall wird Erde für den Garten.", True, "Im Kompost wird Bioabfall zu Erde."),
    ]),
    test(8)])))

# ---------- 7. Zähne ----------
p = "h2-zaehne"
units.append(("k2-zaehne.json", unit(p, "Zähne", "🦷", "#c2417a", [
    lesson("Milchzähne und Zahnwechsel", "🦷", [
        ch(p, "Wie heißen die ersten Zähne eines Kindes?", ["Milchzähne", "Weisheitszähne", "Goldzähne"], "Milchzähne", "Kinder haben 20 Milchzähne."),
        ch(p, "Was passiert beim Zahnwechsel?", ["Ein Milchzahn fällt aus und ein bleibender Zahn wächst nach.", "Alle Zähne fallen auf einmal aus.", "Die Zähne werden kleiner."], "Ein Milchzahn fällt aus und ein bleibender Zahn wächst nach.", "Der Zahnwechsel beginnt mit etwa 6 Jahren."),
        ch(p, "Wie viele Milchzähne hat ein Kind?", ["20", "10", "50"], "20", "Erwachsene haben bis zu 32 Zähne.", keep=True),
        stimmt(p, "Die bleibenden Zähne bleiben ein ganzes Leben.", True, "Darum muss man sie gut pflegen. Neue wachsen nicht nach."),
        pairs(f"{p}-arten", "Welcher Zahn macht was?", [("Schneidezahn", "beißt ab"), ("Eckzahn", "hält fest"), ("Backenzahn", "zermahlt das Essen")]),
    ]),
    lesson("Zähne pflegen", "🪥", [
        ch(p, "Wie oft soll man Zähne putzen?", ["morgens und abends", "einmal in der Woche", "nie"], "morgens und abends", "Zwei Minuten lang, mit Zahnpasta.", pic="🪥"),
        bild(p, "Was ist gut für die Zähne?", ["🥕", "🍬", "🍭"], "🥕", "Rohes Gemüse ist gesund. Süßes greift die Zähne an."),
        bild(p, "Was schadet den Zähnen?", ["🍬", "🥛", "🍎"], "🍬", "Zucker mögen die Kariesbakterien."),
        stimmt(p, "Man soll zweimal im Jahr zum Zahnarzt gehen.", True, "Der Zahnarzt schaut nach, ob die Zähne gesund sind."),
        stimmt(p, "Nach dem Zähneputzen abends noch Gummibärchen essen ist gut.", False, "Nach dem Putzen gibt es nur noch Wasser."),
        reihe(p, "Wie putzt du deine Zähne? Bring die Schritte in die richtige Reihenfolge.", ["Zahnpasta auf die Bürste", "Kauflächen putzen", "Außenflächen putzen", "Innenflächen putzen", "Mund ausspülen"], "Merkwort KAI: Kauflächen, Außenflächen, Innenflächen."),
    ]),
    test(10)])))

# ---------- 8. Feuer und Notruf ----------
p = "h2-feuer"
units.append(("k2-feuer.json", unit(p, "Feuer und Notruf", "🔥", "#e5484d", [
    lesson("Feuer", "🔥", [
        ch(p, "Was braucht ein Feuer zum Brennen?", ["Holz, Luft und Hitze", "nur Wasser", "nur Sand"], "Holz, Luft und Hitze", "Fehlt eines davon, geht das Feuer aus."),
        ch(p, "Womit löscht man ein kleines Feuer?", ["mit Wasser oder einer Decke", "mit Papier", "mit Öl"], "mit Wasser oder einer Decke", "Die Decke nimmt dem Feuer die Luft."),
        stimmt(p, "Kinder dürfen allein mit Streichhölzern spielen.", False, "Feuer ist gefährlich. Nur mit Erwachsenen!"),
        stimmt(p, "Ein Rauchmelder piept, wenn es brennt.", True, "Der Rauchmelder warnt, auch wenn alle schlafen."),
        ch(p, "Es brennt in der Wohnung. Was tust du zuerst?", ["Raus aus der Wohnung und Hilfe holen", "Mich unter dem Bett verstecken", "Mein Spielzeug suchen"], "Raus aus der Wohnung und Hilfe holen", "Nie verstecken! Tür zumachen, raus und laut um Hilfe rufen."),
        ch(p, "Was tust du, wenn viel Rauch im Flur ist?", ["Mich bücken und am Boden rauskrabbeln", "Aufrecht durch den Rauch rennen", "Die Augen zumachen und warten"], "Mich bücken und am Boden rauskrabbeln", "Unten am Boden ist die Luft besser."),
    ]),
    lesson("Notruf 112", "☎️", [
        ch(p, "Welche Nummer rufst du bei Feuer oder einem Unfall an?", ["112", "110", "123"], "112", "112 ist die Nummer für Feuerwehr und Rettungsdienst.", keep=True),
        ch(p, "Welche Nummer hat die Polizei?", ["110", "112", "111"], "110", keep=True),
        reihe(p, "Was sagst du am Telefon beim Notruf? Bring es in die richtige Reihenfolge.", ["Wo ist es passiert?", "Was ist passiert?", "Wie viele sind verletzt?", "Warten auf Fragen"], "Bleib ruhig am Telefon, bis die Leitstelle auflegt."),
        stimmt(p, "Beim Notruf legst du gleich wieder auf.", False, "Warte auf Fragen. Die Leitstelle legt auf, nicht du."),
        stimmt(p, "Den Notruf kann man auch ohne Geld anrufen.", True, "112 ist kostenlos, auch vom Handy."),
        bildch(p, "Wer kommt, wenn es brennt?", ["die Feuerwehr", "der Postbote", "der Bäcker"], "die Feuerwehr", "Die Feuerwehr löscht Brände und rettet Menschen und Tiere."),
    ]),
    test(10)])))

# ---------- 9. Zeit ----------
p = "h2-zeit"
units.append(("k2-zeit.json", unit(p, "Zeit: Tage, Monate, Jahr", "📅", "#7b3fe4", [
    lesson("Wochentage", "📅", [
        reihe(p, "Bring die Wochentage in die richtige Reihenfolge.", ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag"], "Danach kommen Samstag und Sonntag."),
        reihe(p, "Bring die Tage in die richtige Reihenfolge.", ["Freitag", "Samstag", "Sonntag", "Montag"]),
        ch(p, "Welcher Tag kommt nach Mittwoch?", ["Donnerstag", "Dienstag", "Freitag"], "Donnerstag"),
        ch(p, "Welcher Tag kommt vor Montag?", ["Sonntag", "Dienstag", "Samstag"], "Sonntag"),
        ch(p, "Wie viele Tage hat eine Woche?", ["7", "5", "10"], "7", keep=True),
        ch(p, "Heute ist Dienstag. Welcher Tag war gestern?", ["Montag", "Mittwoch", "Sonntag"], "Montag"),
        ch(p, "Heute ist Freitag. Welcher Tag ist morgen?", ["Samstag", "Donnerstag", "Sonntag"], "Samstag"),
    ]),
    lesson("Monate und Jahreszeiten", "🍂", [
        reihe(p, "Bring die Monate in die richtige Reihenfolge.", ["Januar", "Februar", "März", "April"]),
        reihe(p, "Bring die Monate in die richtige Reihenfolge.", ["Juni", "Juli", "August", "September"]),
        reihe(p, "Bring die Jahreszeiten in die richtige Reihenfolge, angefangen mit dem Frühling.", ["Frühling", "Sommer", "Herbst", "Winter"]),
        ch(p, "Wie viele Monate hat ein Jahr?", ["12", "10", "7"], "12", keep=True),
        ch(p, "In welchem Monat ist Weihnachten?", ["Dezember", "Juli", "April"], "Dezember", pic="🎄"),
        ch(p, "In welcher Jahreszeit fallen die Blätter?", ["Herbst", "Frühling", "Sommer"], "Herbst", pic="🍂"),
        ch(p, "Welcher Monat kommt nach Mai?", ["Juni", "April", "Juli"], "Juni"),
        sort(f"{p}-jz", "Zu welcher Jahreszeit gehört der Monat?", ["Frühling", "Sommer", "Herbst", "Winter"], [("April", "Frühling"), ("Mai", "Frühling"), ("Juli", "Sommer"), ("August", "Sommer"), ("Oktober", "Herbst"), ("November", "Herbst"), ("Januar", "Winter"), ("Februar", "Winter")]),
    ]),
    lesson("Feste im Jahr", "🎉", [
        bild(p, "Welches Bild passt zu Ostern?", ["🐣", "🎄", "🎃"], "🐣", "Ostern ist im Frühling."),
        bild(p, "Welches Bild passt zu Weihnachten?", ["🎄", "🐣", "🏖️"], "🎄", "Weihnachten ist am 24. bis 26. Dezember."),
        bild(p, "Was trägt man an Sankt Martin?", ["🏮", "🎈", "☂️"], "🏮", "Am 11. November gehen Kinder mit Laternen."),
        bild(p, "Was feiert man im Februar an Fasching?", ["🎭", "🎄", "🐣"], "🎭", "An Fasching verkleidet man sich."),
        reihe(p, "Bring die Feste in die Reihenfolge des Jahres, angefangen im Januar.", ["Fasching", "Ostern", "Sankt Martin", "Weihnachten"]),
    ]),
    lesson("Früher und heute", "⏳", [
        pairs(f"{p}-frueher", "Was gehört zusammen: früher und heute?", [("Kerze", "Glühbirne"), ("Waschbrett", "Waschmaschine"), ("Kutsche", "Auto"), ("Brief", "Nachricht auf dem Handy"), ("Tafel und Kreide", "Tablet")]),
        stimmt(p, "Früher gab es kein Fernsehen.", True, "Das Fernsehen gibt es erst seit etwa 70 Jahren in fast allen Familien."),
        stimmt(p, "Oma hat als Kind mit dem Handy telefoniert.", False, "Als Oma Kind war, gab es nur Telefone mit Kabel."),
        ch(p, "Womit haben Kinder früher oft gespielt?", ["mit Murmeln, Kreisel und Holzspielzeug", "mit Spielekonsolen", "mit Tablets"], "mit Murmeln, Kreisel und Holzspielzeug"),
    ]),
    test(12)])))

# ---------- 10. Mein Schulweg ----------
p = "h2-weg"
units.append(("k2-schulweg.json", unit(p, "Mein Schulweg", "🚸", "#f2a33a", [
    lesson("Verkehrszeichen", "🚸", [
        bild(p, "Welches Zeichen heißt: Halt! Anhalten!", ["🛑", "🚸", "⛔"], "🛑", "Am Stoppschild muss jedes Auto anhalten."),
        bild(p, "Welches Zeichen warnt Autofahrer vor Kindern?", ["🚸", "🛑", "🚲"], "🚸", "Hier sind oft Kinder unterwegs. Autos fahren langsam."),
        bild(p, "Welches Zeichen heißt: Einfahrt verboten?", ["⛔", "🚸", "🚦"], "⛔"),
        ch(p, "Was bedeutet das rote Männchen an der Ampel?", ["Stehen bleiben!", "Gehen!", "Rennen!"], "Stehen bleiben!", pic="🚦"),
        ch(p, "Was bedeutet das grüne Männchen an der Ampel?", ["Gehen, aber vorher schauen!", "Stehen bleiben!", "Auf die Straße springen!"], "Gehen, aber vorher schauen!", "Auch bei Grün kurz nach links und rechts schauen.", pic="🚦"),
        ch(p, "Was ist ein Zebrastreifen?", ["ein sicherer Weg über die Straße", "ein Parkplatz", "ein Spielplatz"], "ein sicherer Weg über die Straße", "Autos müssen anhalten, wenn jemand über den Zebrastreifen gehen will.", pic="🦓"),
    ]),
    lesson("Sicher über die Straße", "🚶", [
        reihe(p, "Wie gehst du sicher über die Straße? Bring es in die richtige Reihenfolge.", ["Am Bordstein stehen bleiben", "Nach links schauen", "Nach rechts schauen", "Noch einmal links schauen", "Zügig gehen"], "Links, rechts, links: Dann ist die Straße frei."),
        stimmt(p, "Zwischen parkenden Autos kann man gut über die Straße gehen.", False, "Dort sehen dich die Autofahrer nicht. Geh lieber an eine Ampel oder einen Zebrastreifen."),
        stimmt(p, "Helle Kleidung und Reflektoren helfen im Dunkeln.", True, "So sehen dich die Autofahrer viel früher.", pic="🦺"),
        ch(p, "Wo gehst du auf dem Gehweg am sichersten?", ["auf der Seite weg von der Straße", "ganz am Rand zur Straße", "auf der Straße"], "auf der Seite weg von der Straße"),
        ch(p, "Ein Ball rollt auf die Straße. Was tust du?", ["Stehen bleiben und einen Erwachsenen holen", "Schnell hinterherrennen", "Die Augen zumachen"], "Stehen bleiben und einen Erwachsenen holen"),
    ]),
    lesson("Pläne lesen", "🗺️", [
        ch(p, "Ein Plan zeigt etwas …", ["von oben", "von unten", "von der Seite"], "von oben", "Auf einem Plan sieht man alles so, als würde man wie ein Vogel von oben schauen.", keep=True),
        ch(p, "Wie sieht ein Tisch von oben aus?", ["wie ein Rechteck", "wie ein Kreis mit Beinen", "wie ein Dreieck"], "wie ein Rechteck", "Von oben sieht man die Beine nicht."),
        ch(p, "Wie sieht ein Ball von oben aus?", ["wie ein Kreis", "wie ein Quadrat", "wie ein Dreieck"], "wie ein Kreis"),
        ch(p, "Wozu braucht man eine Legende auf einem Plan?", ["Sie erklärt, was die Zeichen bedeuten.", "Sie erzählt eine Geschichte.", "Sie zeigt die Uhrzeit."], "Sie erklärt, was die Zeichen bedeuten."),
    ]),
    test(10)])))

# ---------- 11. Berufe und Werkzeuge ----------
p = "h2-berufe"
units.append(("k2-berufe.json", unit(p, "Berufe und Werkzeuge", "🧑‍🏫", "#2a9d8f", [
    lesson("Wer arbeitet wo?", "🏫", [
        pairs(f"{p}-ort", "Wer arbeitet wo?", [("Lehrerin", "Schule"), ("Bäcker", "Backstube"), ("Ärztin", "Praxis"), ("Bauer", "Bauernhof"), ("Feuerwehrmann", "Feuerwache")]),
        pairs(f"{p}-ding", "Was braucht wer?", [("Friseurin", "Schere"), ("Koch", "Kochtopf"), ("Maler", "Pinsel"), ("Gärtnerin", "Gießkanne"), ("Zahnarzt", "Bohrer")]),
        ch(p, "Wer bringt Briefe und Pakete?", ["die Postbotin", "der Bäcker", "die Ärztin"], "die Postbotin"),
        ch(p, "Wer hilft kranken Tieren?", ["die Tierärztin", "der Koch", "die Lehrerin"], "die Tierärztin"),
        ch(p, "Wer baut Häuser?", ["die Maurerin", "der Friseur", "die Postbotin"], "die Maurerin"),
    ]),
    lesson("Werkzeuge", "✂️", [
        ch(p, "Womit schlägt man einen Nagel in die Wand?", ["mit dem Hammer", "mit der Schere", "mit dem Pinsel"], "mit dem Hammer"),
        ch(p, "Womit schneidet man Papier?", ["mit der Schere", "mit dem Hammer", "mit dem Löffel"], "mit der Schere", pic="✂️"),
        ch(p, "Womit dreht man eine Schraube hinein?", ["mit dem Schraubenzieher", "mit dem Lineal", "mit der Zange"], "mit dem Schraubenzieher", pic="🔩"),
        ch(p, "Womit sägt man ein Brett durch?", ["mit der Säge", "mit dem Pinsel", "mit dem Kamm"], "mit der Säge"),
        ch(p, "Womit zieht man eine gerade Linie?", ["mit dem Lineal", "mit dem Hammer", "mit der Säge"], "mit dem Lineal", pic="📏"),
        stimmt(p, "Mit Werkzeug arbeitet man vorsichtig und räumt es danach weg.", True),
    ]),
    test(8)])))

# ---------- 12. Zusammenleben ----------
p = "h2-zusammen"
units.append(("k2-zusammen.json", unit(p, "Zusammenleben", "🤝", "#5b3fa6", [
    lesson("Regeln in der Klasse", "🙋", [
        ch(p, "Du willst etwas sagen. Was machst du in der Klasse?", ["mich melden und warten", "laut dazwischenrufen", "aufstehen und rumlaufen"], "mich melden und warten", pic="🙋"),
        ch(p, "Ein Kind ist traurig. Was kannst du tun?", ["fragen, was los ist, und trösten", "es auslachen", "weggehen"], "fragen, was los ist, und trösten"),
        ch(p, "Zwei Kinder streiten um einen Ball. Was hilft?", ["abwechseln oder zusammen spielen", "den Ball wegwerfen", "lauter schreien"], "abwechseln oder zusammen spielen"),
        stimmt(p, "Regeln helfen, dass sich alle wohlfühlen.", True),
        stimmt(p, "Wenn jemand redet, hören die anderen zu.", True),
        stimmt(p, "Wer stärker ist, darf bestimmen.", False, "Alle sind gleich viel wert. Man redet miteinander und findet eine Lösung."),
    ]),
    lesson("Einkaufen und Taschengeld", "🛒", [
        ch(p, "Was ist Taschengeld?", ["Geld, das Kinder selbst einteilen dürfen", "Geld für die Miete", "Geld nur für die Schule"], "Geld, das Kinder selbst einteilen dürfen"),
        ch(p, "Du möchtest ein Spiel, das 20 € kostet. Du hast 8 €. Was kannst du tun?", ["weiter sparen", "es einfach mitnehmen", "traurig sein und aufgeben"], "weiter sparen", "Wer spart, kann sich später etwas Größeres kaufen."),
        ch(p, "Was ist eine Einkaufsliste?", ["Ein Zettel, auf dem steht, was man kaufen will", "Eine Rechnung", "Ein Spiel"], "Ein Zettel, auf dem steht, was man kaufen will", "Mit Liste vergisst man nichts und kauft nicht zu viel."),
        stimmt(p, "Werbung will, dass wir etwas kaufen.", True, "Überleg gut, ob du das wirklich brauchst."),
    ]),
    lesson("Medien", "📺", [
        ch(p, "Was ist gut beim Fernsehen oder Tablet?", ["mit den Eltern eine Zeit ausmachen", "so lange schauen, wie man will", "ganz allein im Internet surfen"], "mit den Eltern eine Zeit ausmachen", pic="📺"),
        ch(p, "Jemand Fremdes schreibt dir im Internet. Was tust du?", ["Mama oder Papa Bescheid sagen", "meinen Namen und meine Adresse schicken", "mich mit der Person treffen"], "Mama oder Papa Bescheid sagen"),
        stimmt(p, "Nach langem Spielen am Tablet tut eine Pause draußen gut.", True),
    ]),
    test(8)])))

# ---------- schreiben ----------
os.makedirs(f"{OUT}/hsu", exist_ok=True)
for fn, u in units:
    with open(f"{OUT}/hsu/{fn}", "w", encoding="utf-8") as f:
        json.dump(u, f, ensure_ascii=False, indent=1)
    n = sum(len(t.get("items", t.get("pairs", [0]))) if t["kind"] in ("sort", "pairs") else 1 for l in u["lessons"] for t in l.get("tasks", []))
    print(fn, len(u["lessons"]), "Lektionen", n, "Aufgaben")
