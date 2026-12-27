# Mehr Übungen für Sachthemen 1. Klasse (2026-12-27, Wunsch Christin): pro Lektion ein Extra-Kreis
# mit neuen Aufgaben (IDs "h1x-"), hinten in der Einheit (siehe werkzeug/k1_extra.py).
# Mehrfach ausführbar. Eigene Aufgaben, nichts kopiert.
import json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k1_extra import make_extra_lessons

BASE = sys.argv[1] if len(sys.argv) > 1 else "inhalte/hsu"
R = random.Random(2712)
P = "h1x-"
used = set()

def slug(s):
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:34]

def uid(u, s):
    i = f"{P}{u}-{slug(s)}"; k = i; n = 2
    while k in used: k = f"{i}-{n}"; n += 1
    used.add(k); return k

def ch(u, q, opts):
    """Bildfrage: erstes Bild ist richtig."""
    o = list(opts); R.shuffle(o)
    return {"kind": "choice", "id": uid(u, q), "task": q, "prompt": q, "options": o, "answer": opts[0], "picOptions": True}

def tf(u, s, ok, pic):
    return {"kind": "choice", "id": uid(u, s), "task": "Stimmt das? " + s, "prompt": s, "options": ["✅", "❌"], "answer": "✅" if ok else "❌", "picOptions": True, "keepOrder": True, "pic": pic}

def srt(u, task, groups, items):
    its = [{"id": uid(u, t), "pic": p, "text": t, "group": groups[g]} for t, p, g in items]
    return {"kind": "sort", "pics": True, "task": task, "groups": groups, "items": its}

def order(u, task, tiles):
    return {"kind": "order", "pics": True, "id": uid(u, task), "task": task, "tiles": tiles}

X = {}  # (Datei, Lektionstitel) -> neue Aufgaben

u = "koerper"
X[("k1-koerper.json", "Körperteile")] = [
    ch(u, "Tipp auf die Hand!", ["🖐️", "🦵", "👄"]), ch(u, "Tipp auf die Zunge!", ["👅", "👃", "👀"]),
    ch(u, "Tipp auf das Bein!", ["🦵", "👂", "🦷"]), ch(u, "Tipp auf den Fuß!", ["🦶", "🖐️", "👅"]),
    ch(u, "Womit läufst du?", ["🦶", "👂", "👃"]), ch(u, "Womit beißt du in den Apfel?", ["🦷", "👀", "🦶"]),
    tf(u, "Wir haben zwei Hände.", True, "🖐️"), tf(u, "Wir haben drei Augen.", False, "👀"),
]
X[("k1-koerper.json", "Die fünf Sinne")] = [
    ch(u, "Womit hörst du die Glocke?", ["👂", "👅", "🖐️"]), ch(u, "Womit siehst du den Regenbogen?", ["👀", "👃", "👂"]),
    ch(u, "Womit riechst du die Blume?", ["👃", "🖐️", "👀"]), ch(u, "Womit schmeckst du das Eis?", ["👅", "👂", "🦶"]),
    ch(u, "Womit fühlst du, ob der Tee heiß ist?", ["🖐️", "👂", "👀"]),
    tf(u, "Mit den Augen kannst du riechen.", False, "👀"), tf(u, "Mit der Hand kannst du fühlen.", True, "🖐️"),
    tf(u, "Laute Musik direkt am Ohr ist gut für die Ohren.", False, "👂"),
]
X[("k1-koerper.json", "Was merkst du womit?")] = [
    srt(u, "Womit merkst du das? Tipp auf den richtigen Sinn!", ["👀 sehen", "👂 hören", "👃 riechen", "👅 schmecken"],
        [("Schmetterling", "🦋", 0), ("Wecker", "⏰", 1), ("Zwiebel", "🧅", 2), ("Honig", "🍯", 3), ("Mond", "🌙", 0), ("Musik", "🎵", 1), ("Blume", "🌸", 2), ("Salz", "🧂", 3)]),
    ch(u, "Es ist sehr laut. Was schützt deine Ohren?", ["👐", "🧦", "🕶️"]),
    tf(u, "Im Dunkeln sehen wir weniger.", True, "🌙"),
]

u = "essen"
X[("k1-essen.json", "Obst oder Gemüse?")] = [
    srt(u, "Ist das Obst oder Gemüse?", ["🍎 Obst", "🥕 Gemüse"],
        [("Apfel", "🍎", 0), ("Tomate", "🍅", 1), ("Orange", "🍊", 0), ("Knoblauch", "🧄", 1), ("Melone", "🍉", 0), ("Karotte", "🥕", 1), ("Zitrone", "🍋", 0), ("Ananas", "🍍", 0)]),
    ch(u, "Was ist Obst?", ["🍐", "🥦", "🧅"]), ch(u, "Was ist Gemüse?", ["🥒", "🍒", "🍇"]),
    tf(u, "Die Banane ist ein Gemüse.", False, "🍌"),
]
X[("k1-essen.json", "Jeden Tag oder nur ab und zu?")] = [
    srt(u, "Isst du das jeden Tag oder nur ab und zu?", ["💪 jeden Tag", "🍬 nur ab und zu"],
        [("Birne", "🍐", 0), ("Gurke", "🥒", 0), ("Bonbon", "🍬", 1), ("Torte", "🍰", 1), ("Milch", "🥛", 0), ("Kekse", "🍪", 1), ("Käse", "🧀", 0), ("Eis", "🍦", 1)]),
    ch(u, "Was ist gesund für jeden Tag?", ["🥗", "🍩", "🍭"]),
    tf(u, "Wasser kann man jeden Tag trinken.", True, "💧"),
]
X[("k1-essen.json", "Gesunde Pause")] = [
    ch(u, "Was passt gut in die Brotdose?", ["🍏", "🍬", "🍟"]), ch(u, "Was trinkst du in der Pause?", ["💧", "☕", "🥤"]),
    ch(u, "Was ist ein gesundes Frühstück?", ["🥣", "🍰", "🍭"]), ch(u, "Welches Gemüse kannst du gut knabbern?", ["🥕", "🍩", "🍫"]),
    tf(u, "Vor dem Essen wasche ich mir die Hände.", True, "🧼"), tf(u, "Jeden Tag Pommes ist gesund.", False, "🍟"),
    tf(u, "Viel trinken hilft beim Lernen.", True, "💧"),
]
X[("k1-essen.json", "Zähne putzen")] = [
    ch(u, "Was brauchst du zum Zähneputzen?", ["🪥", "🧦", "✏️"]), tf(u, "Die Zahnärztin hilft, wenn ein Zahn weh tut.", True, "🦷"),
    ch(u, "Was ist schlecht für die Zähne?", ["🍭", "🥕", "💧"]),
    tf(u, "Ich putze die Zähne nur einmal in der Woche.", False, "🪥"), tf(u, "Nach dem Putzen spüle ich den Mund aus.", True, "💧"),
    tf(u, "Kinder verlieren ihre Milchzähne.", True, "🦷"), tf(u, "Zucker macht die Zähne stark.", False, "🍬"),
]

u = "gefuehle"
X[("k1-gefuehle.json", "Wie fühlt sich das Kind?")] = [
    ch(u, "Tipp auf das lachende Gesicht!", ["😂", "😢", "😴"]), ch(u, "Tipp auf das Gesicht, das weint!", ["😢", "😀", "😮"]),
    ch(u, "Tipp auf das schlafende Gesicht!", ["😴", "😠", "😀"]), ch(u, "Tipp auf das verliebte Gesicht!", ["😍", "😠", "😢"]),
    ch(u, "Tipp auf das Gesicht, das staunt!", ["😮", "😴", "😢"]), ch(u, "Tipp auf das Gesicht, das sich ärgert!", ["😠", "😊", "😴"]),
]
X[("k1-gefuehle.json", "Wie fühlst du dich?")] = [
    ch(u, "Du hast Geburtstag. Wie fühlst du dich?", ["😀", "😢", "😠"]), ch(u, "Dein Freund zieht weg. Wie fühlst du dich?", ["😢", "😀", "😴"]),
    ch(u, "Jemand macht dein Bild kaputt. Wie fühlst du dich?", ["😠", "😀", "😴"]), ch(u, "Du hast lange gespielt und bist sehr müde. Wie fühlst du dich?", ["😴", "😠", "😮"]),
    ch(u, "Im Dunkeln knackt es laut. Wie fühlst du dich vielleicht?", ["😱", "😀", "😴"]),
    tf(u, "Wenn ich traurig bin, kann ich es jemandem erzählen.", True, "💬"),
]
X[("k1-gefuehle.json", "Regeln in der Klasse")] = [
    tf(u, "Wir rufen alle laut durcheinander.", False, "🗣️"), tf(u, "Wir helfen einander.", True, "🤝"),
    tf(u, "Wir gehen leise in die Pause.", True, "🚶"), tf(u, "Wir nehmen anderen die Stifte weg.", False, "✏️"),
    tf(u, "Wir sagen bitte und danke.", True, "🙏"), tf(u, "Wir werfen Müll auf den Boden.", False, "🧹"),
    tf(u, "Wenn die Lehrerin spricht, sind wir leise.", True, "🧑‍🏫"),
]
X[("k1-gefuehle.json", "Streit lösen")] = [
    ch(u, "Du hast jemandem weh getan. Was sagst du?", ["🙏", "😂", "👊"]), ch(u, "Ihr wollt beide das gleiche Spiel. Was hilft?", ["🤝", "👊", "😠"]),
    tf(u, "Beim Streit hören wir einander zu.", True, "👂"), tf(u, "Wer stärker ist, hat immer recht.", False, "💪"),
    tf(u, "Wir können uns abwechseln.", True, "🔁"), tf(u, "Ich lache das andere Kind aus.", False, "😂"),
]

u = "tiere"
X[("k1-tiere.json", "Wo lebt das Tier?")] = [
    srt(u, "Wo lebt das Tier? Tipp auf das richtige Bild!", ["🏠 Zuhause", "🚜 Bauernhof", "🌲 Wald"],
        [("Kaninchen", "🐰", 0), ("Pferd", "🐴", 1), ("Igel", "🦔", 2), ("Wellensittich", "🐦", 0), ("Ente", "🦆", 1), ("Wolf", "🐺", 2)]),
    ch(u, "Welches Tier lebt im Wald?", ["🦊", "🐄", "🐹"]), ch(u, "Welches Tier lebt auf dem Bauernhof?", ["🐷", "🦉", "🦌"]),
    tf(u, "Der Fisch lebt im Wasser.", True, "🐟"),
]
X[("k1-tiere.json", "Was gibt uns das Tier?")] = [
    ch(u, "Was legt das Huhn?", ["🥚", "🥛", "🧶"]), ch(u, "Was macht die Biene für uns?", ["🍯", "🥚", "🧀"]),
    ch(u, "Woraus macht man Käse?", ["🥛", "🍯", "🥚"]), ch(u, "Was bekommen wir vom Schaf?", ["🧶", "🍯", "🥛"]),
    tf(u, "Das Fohlen ist das Kind vom Pferd.", True, "🐴"), tf(u, "Das Ferkel ist das Kind vom Huhn.", False, "🐔"),
    tf(u, "Das Lamm ist das Kind vom Schaf.", True, "🐑"),
]
X[("k1-tiere.json", "Was frisst das Tier?")] = [
    ch(u, "Was frisst die Katze gern?", ["🐟", "🍫", "🍭"]), ch(u, "Was frisst das Pferd gern?", ["🥕", "🍖", "🍕"]),
    ch(u, "Was frisst der Igel gern?", ["🐛", "🍕", "🍫"]), ch(u, "Was knabbert der Hamster gern?", ["🌰", "🍬", "🍟"]),
    tf(u, "Hunde dürfen viel Schokolade fressen.", False, "🍫"), tf(u, "Die Kuh frisst Gras und Heu.", True, "🐄"),
]
X[("k1-tiere.json", "Tiere im Winter")] = [
    ch(u, "Wer sammelt im Herbst Nüsse?", ["🐿️", "🐄", "🐟"]), ch(u, "Wer schläft im Winter in einem Laubhaufen?", ["🦔", "🐶", "🐔"]),
    ch(u, "Was kannst du im Winter den Vögeln geben?", ["🌰", "🍬", "🍕"]),
    tf(u, "Der Bär hält im Winter Winterruhe in seiner Höhle.", True, "🐻"), tf(u, "Im Winter finden Tiere draußen viel Futter.", False, "❄️"),
    tf(u, "Manche Vögel fliegen im Herbst in den Süden.", True, "🐦"),
]

u = "pflanzen"
X[("k1-pflanzen.json", "Was braucht die Pflanze?")] = [
    ch(u, "Die Pflanze steht im dunklen Keller. Was fehlt ihr?", ["☀️", "🍫", "🧸"]), ch(u, "Womit gießt du die Blumen?", ["🪣", "🍴", "✏️"]),
    ch(u, "Worin wächst die Blume im Zimmer?", ["🪴", "🥣", "🧦"]),
    tf(u, "Pflanzen brauchen Limo.", False, "🥤"), tf(u, "Ohne Wasser wird die Pflanze welk.", True, "💧"),
    tf(u, "Pflanzen wachsen im Licht.", True, "☀️"),
]
X[("k1-pflanzen.json", "Wie wächst das?")] = [
    order(u, "Wie wächst die Tulpe? Leg die Bilder der Reihe nach!", ["🌱", "🌿", "🌷"]),
    ch(u, "Welche Blume ist im Sommer groß und gelb?", ["🌻", "🌷", "🍂"]),
    ch(u, "Was wächst an einem Busch?", ["🫐", "🍌", "🥥"]), ch(u, "Was wächst unter der Erde?", ["🧅", "🍒", "🍎"]),
    tf(u, "Aus einem Samen wächst eine Pflanze.", True, "🌱"), tf(u, "Äpfel wachsen unter der Erde.", False, "🍎"),
]
X[("k1-pflanzen.json", "Baum oder Blume?")] = [
    srt(u, "Ist das ein Baum oder eine Blume?", ["🌳 Baum", "💐 Blume"],
        [("Laubbaum", "🌳", 0), ("Kirschblüte", "🌸", 1), ("Tannenbaum", "🎄", 0), ("Gänseblümchen", "🌼", 1)]),
    tf(u, "Ein Baum hat einen dicken Stamm.", True, "🌳"), tf(u, "Die Blüte ist unter der Erde.", False, "🌸"),
    tf(u, "Im Herbst fallen viele Blätter vom Baum.", True, "🍂"),
]

u = "jahr"
J = ["🌷 Frühling", "☀️ Sommer", "🍂 Herbst", "⛄ Winter"]
X[("k1-jahreszeiten.json", "Die vier Jahreszeiten")] = [
    srt(u, "Wann ist das? Tipp auf die richtige Jahreszeit!", J,
        [("Drachen steigen lassen", "🪁", 2), ("Schwimmen im See", "🏊", 1), ("Schlittenfahren", "🛷", 3), ("Blumen blühen", "🌼", 0), ("Laub fällt", "🍂", 2), ("Schneeflocke", "❄️", 3)]),
    ch(u, "Wann bauen wir einen Schneemann?", ["⛄", "🌷", "☀️"]), ch(u, "Wann fallen die Blätter?", ["🍂", "🌷", "☀️"]),
    tf(u, "Im Sommer ist es meistens heiß.", True, "☀️"),
]
X[("k1-jahreszeiten.json", "Was kommt danach?")] = [
    order(u, "Leg die Jahreszeiten der Reihe nach. Fang mit dem Sommer an!", ["☀️", "🍂", "⛄", "🌷"]),
    order(u, "Leg die Jahreszeiten der Reihe nach. Fang mit dem Winter an!", ["⛄", "🌷", "☀️", "🍂"]),
    ch(u, "Was kommt vor dem Sommer?", ["🌷", "🍂", "⛄"]), ch(u, "Was kommt vor dem Winter?", ["🍂", "☀️", "🌷"]),
    tf(u, "Ein Jahr hat vier Jahreszeiten.", True, "📅"),
]
X[("k1-jahreszeiten.json", "Das Wetter")] = [
    ch(u, "Tipp auf die Sonne!", ["☀️", "🌧️", "❄️"]), ch(u, "Tipp auf die Wolke!", ["☁️", "☀️", "🌩️"]),
    ch(u, "Es ist kalt und windig. Was ziehst du an?", ["🧣", "🩳", "🩴"]), ch(u, "Die Sonne scheint sehr hell. Was setzt du auf?", ["🕶️", "🧤", "🧣"]),
    ch(u, "Es gewittert. Wo bist du sicher?", ["🏠", "🌳", "🏊"]),
    tf(u, "Nach dem Regen sieht man manchmal einen Regenbogen.", True, "🌈"), tf(u, "Schnee ist warm.", False, "❄️"),
]
X[("k1-jahreszeiten.json", "Feste im Jahr")] = [
    ch(u, "Was gehört zu Ostern?", ["🥚", "🎄", "🏮"]), ch(u, "Was gehört zu Weihnachten?", ["🎁", "🐣", "🎭"]),
    ch(u, "Was gehört zu Sankt Martin?", ["🏮", "🎂", "🐰"]), ch(u, "Was gehört zu Halloween?", ["🎃", "🎄", "🐣"]),
    tf(u, "Am Geburtstag gibt es oft einen Kuchen.", True, "🎂"), tf(u, "Weihnachten ist im Sommer.", False, "🎄"),
]

u = "tag"
X[("k1-tag.json", "Morgens, mittags, abends")] = [
    srt(u, "Wann machst du das? Morgens, mittags oder abends?", ["🌅 morgens", "☀️ mittags", "🌙 abends"],
        [("aufstehen", "⏰", 0), ("Zähne putzen und anziehen", "🪥", 0), ("Mittagessen", "🍽️", 1), ("Schlafanzug anziehen", "🛏️", 2), ("Mond scheint", "🌙", 2), ("Schulbus fahren", "🚌", 0)]),
    tf(u, "Abends wird es dunkel.", True, "🌙"),
]
X[("k1-tag.json", "Was kommt zuerst?")] = [
    order(u, "Am Abend: Leg die Bilder der Reihe nach!", ["🍽️", "🪥", "🛏️"]),
    ch(u, "Was machst du, bevor du zur Schule gehst?", ["🎒", "🛏️", "🌙"]),
    ch(u, "Was machst du gleich nach dem Aufstehen?", ["🪥", "🛏️", "🌙"]), ch(u, "Was kommt nach dem Morgen?", ["☀️", "🌙", "🌅"]),
]
X[("k1-tag.json", "Die Woche")] = [
    ch(u, "Wie viele Tage hat das Wochenende?", ["2️⃣", "7️⃣", "5️⃣"]), ch(u, "An wie vielen Tagen ist Schule?", ["5️⃣", "2️⃣", "7️⃣"]),
    tf(u, "Nach dem Montag kommt der Dienstag.", True, "📅"), tf(u, "Der Sonntag ist ein Schultag.", False, "🏫"),
    tf(u, "Samstag und Sonntag sind das Wochenende.", True, "🎉"), tf(u, "Nach der Nacht kommt der Morgen.", True, "🌅"),
]
X[("k1-tag.json", "Früher und heute")] = [
    srt(u, "War das früher oder ist das heute?", ["👵 früher", "🧒 heute"],
        [("Brief mit der Feder schreiben", "🖋️", 0), ("Tablet", "📱", 1), ("Kutsche mit Pferd", "🐴", 0), ("Bus", "🚌", 1), ("Wasser vom Brunnen holen", "🪣", 0), ("Wasser aus der Dusche", "🚿", 1)]),
    tf(u, "Früher gab es noch keine Handys.", True, "📱"),
]

u = "verkehr"
X[("k1-verkehr.json", "Die Ampel")] = [
    ch(u, "Die Ampel ist grün. Was machst du?", ["🚶", "🧍", "🏃"]), ch(u, "Welche Farbe ist oben an der Ampel?", ["🔴", "🟢", "🔵"]),
    ch(u, "Welches Schild sagt: Hier dürfen Kinder sicher über die Straße?", ["🚸", "🛑", "⛔"]),
    tf(u, "Bei Rot bleibe ich stehen, auch wenn kein Auto kommt.", True, "🔴"), tf(u, "Bei Grün darf ich über die Straße rennen, ohne zu schauen.", False, "🟢"),
    tf(u, "Ein Polizist kann den Verkehr regeln.", True, "🚦"),
]
X[("k1-verkehr.json", "Über die Straße")] = [
    ch(u, "Wo gehst du zu Fuß?", ["🚶", "🚗", "🚌"]), ch(u, "Wo ist es sicher, über die Straße zu gehen?", ["🦓", "🌳", "🚗"]),
    tf(u, "Ich renne hinter einem Ball auf die Straße.", False, "⚽"), tf(u, "An der Bordsteinkante bleibe ich stehen.", True, "🧍"),
    tf(u, "Ich schaue erst links, dann rechts, dann noch einmal links.", True, "👀"), tf(u, "Ich gehe mitten auf der Straße.", False, "🚗"),
]
X[("k1-verkehr.json", "Gut sichtbar")] = [
    ch(u, "Was macht dich im Dunkeln gut sichtbar?", ["🦺", "🧥", "🧦"]),
    ch(u, "Womit siehst du im Dunkeln den Weg?", ["🔦", "🕶️", "🧢"]),
    tf(u, "Am Fahrrad brauche ich ein Licht.", True, "🚲"), tf(u, "Im Auto sitze ich ohne Gurt.", False, "🚗"),
    tf(u, "Reflektoren am Ranzen leuchten, wenn Licht darauf fällt.", True, "🎒"), tf(u, "Schwarze Kleidung sieht man im Dunkeln am besten.", False, "🌙"),
]

u = "forschen"
X[("k1-forschen.json", "Was zieht der Magnet an?")] = [
    srt(u, "Zieht der Magnet das an?", ["🧲 zieht er an", "❌ zieht er nicht an"],
        [("Schlüssel", "🔑", 0), ("Socke", "🧦", 1), ("Schraube", "🔩", 0), ("Blatt Papier", "📝", 1), ("Löffel aus Eisen", "🥄", 0), ("Stein", "🪨", 1)]),
    tf(u, "Der Magnet zieht Papier an.", False, "📝"), tf(u, "Der Magnet zieht eine Büroklammer an.", True, "📎"),
]
X[("k1-forschen.json", "Schwimmt oder sinkt?")] = [
    srt(u, "Schwimmt das oder sinkt es?", ["🦆 schwimmt", "⚓ sinkt"],
        [("Ente aus Gummi", "🦆", 0), ("Münze", "🪙", 1), ("Blatt", "🍃", 0), ("Löffel", "🥄", 1), ("Korken", "🍾", 0), ("Stein", "🪨", 1)]),
    tf(u, "Ein Boot schwimmt auf dem Wasser.", True, "⛵"), tf(u, "Ein Schlüssel schwimmt.", False, "🔑"),
]
X[("k1-forschen.json", "Wasser")] = [
    ch(u, "Was wird aus Eis, wenn es warm wird?", ["💧", "🔥", "🪨"]), ch(u, "Was ist gefrorenes Wasser?", ["🧊", "🍦", "🧂"]),
    ch(u, "Was zeigt dir, wie warm oder kalt es ist?", ["🌡️", "🧭", "⏰"]),
    tf(u, "Wasser im Topf wird auf dem Herd heiß.", True, "🔥"), tf(u, "Eis ist wärmer als Wasser.", False, "🧊"),
    tf(u, "Zucker löst sich im Tee auf, wenn man rührt.", True, "☕"),
]

MAP = set(re.findall(r'"([^"]+)": "[0-9a-f-]+"', open("js/pics.js", encoding="utf-8").read().split("const MAP", 1)[1].split("};", 1)[0]))
miss = set()
for (fn, title), ts in X.items():
    for t in ts:
        for e in t.get("options", []) + [t.get("pic")] + t.get("tiles", []) + [i["pic"] for i in t.get("items", [])]:
            if e and e not in MAP: miss.add(e)
        if t["kind"] == "choice": assert t["answer"] in t["options"]
assert not miss, miss

for fn in sorted({k[0] for k in X}):
    path = os.path.join(BASE, fn)
    un = json.load(open(path, encoding="utf-8"))
    un["lessons"] = [l for l in un["lessons"] if "extra" not in l]
    titles = [l["title"] for l in un["lessons"]]
    for (f2, title), ts in X.items():
        if f2 != fn: continue
        assert title in titles, (fn, title)
        l = un["lessons"][titles.index(title)]
        l["tasks"] = [t for t in l["tasks"] if not t.get("id", "").startswith(P)] + ts
    n = make_extra_lessons(un, lambda t: t.get("id", "").startswith(P) or any(i["id"].startswith(P) for i in t.get("items", [])), one=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(un, f, ensure_ascii=False, indent=1)
    print(fn, "+", n, "Extra-Kreise")
