# Extra-Kreise für die 1. Klasse (2026-12-27, Wunsch Christin):
# Die zusätzlichen Beispiele einer Lektion kommen nicht mehr in einen Vorrat ("draw"),
# sondern in eigene Lektionen ("extra": Nummer der Ausgangslektion). Sie werden HINTEN an die
# Einheit angehängt, damit die Nummern der alten Lektionen (und damit Eleanors Fortschritt,
# Sterne und Diamanten) gleich bleiben. Die App zeigt sie im Pfad direkt hinter ihrer Lektion.


def make_extra_lessons(u, is_extra, one=False):
    """u: Einheit; is_extra(task) -> True für neue Beispiele. Ändert u["lessons"].
    one=True: alle neuen Aufgaben einer Lektion in einen Extra-Kreis (Sachthemen)."""
    core = [l for l in u["lessons"] if "extra" not in l]
    extras = []
    for i, l in enumerate(core):
        l.pop("draw", None)
        ts = l.get("tasks")
        if not ts: continue
        old = [t for t in ts if not is_extra(t)]
        new = [t for t in ts if is_extra(t)]
        l["tasks"] = old
        if not new: continue
        size = len(new) if one else len(old)
        chunks = [new[k:k + size] for k in range(0, len(new), size)]
        if len(chunks) > 1 and len(chunks[-1]) < max(3, size // 2):
            rest = chunks.pop(); chunks[-1] += rest  # kleiner Rest kommt zur vorigen Extra-Lektion
        if not one: chunks = [c for c in chunks if len(c) >= 4]  # zu wenig Neues: keine eigene Lektion
        for k, c in enumerate(chunks):
            x = {"title": l["title"] + (" · Extra" if k == 0 else f" · Extra {k + 1}"), "icon": l.get("icon", "★"), "tasks": c, "extra": i}
            if l.get("mix"): x["mix"] = True
            extras.append(x)
    u["lessons"] = core + extras
    return len(extras)
