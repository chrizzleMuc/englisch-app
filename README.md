# Learnino

Eine Englisch-Lern-App für Grundschulkinder: Hören und Sprechen mit Bildern und britischer Aussprache, ganz ohne Werbung, Konten oder Datenweitergabe. Sie läuft im Browser, lässt sich auf Android-Tablets und -Handys als App installieren und funktioniert danach offline.

## Aufbau

Fach → Stufe → Einheit → 5 Lektionen (Neue Wörter, Wörter üben, Sätze, Geschichte, Abschluss).
Jede Sitzung beginnt mit bis zu 5 fälligen Wiederholungen aus der Lernkartei (5 Kästen: 1, 2, 4, 7, 14 Tage).

## Inhalte ändern oder ergänzen

Alle Inhalte stehen im Ordner `inhalte/`:

- `inhalte/uebersicht.json` listet Fächer, Stufen und die Dateien der Einheiten.
- `inhalte/englisch/s1-....json` ist je eine Einheit mit Wörtern, Sätzen, Geschichte, Fragen und Reim.

Neue Einheit: eine vorhandene Datei kopieren, Inhalte und IDs ändern, Dateinamen in `uebersicht.json` eintragen. Fehler in den Dateien zeigt die App im Elternbereich an.

## Echte Aufnahmen

Für jede ID kann eine Aufnahme `audio/en/<ID>.mp3` abgelegt werden, z. B. `audio/en/s1-animals-horse.mp3`. Gibt es keine, spricht die Stimme des Geräts.

Damit die Stimme offline britisch spricht: Android-Einstellungen, Suche nach „Sprachausgabe“, bei Google-Sprachausgabe „Englisch (Vereinigtes Königreich)“ installieren.

## Nach Änderungen am Code

In `sw.js` die Zahl bei `VERSION` und in `js/app.js` `APP_VERSION` erhöhen, damit installierte Apps das Update laden. Danach **immer** `python3 werkzeug/sw-hashes.py` ausführen: Es schreibt `sw-hashes.js` (Prüfsumme je Datei), damit ein Update nur geänderte Dateien lädt. Neue Dateien zuerst in `FILES` in `sw.js` eintragen. Wird das Skript vergessen, lädt das Update zur Sicherheit wieder alle Dateien.

## Lokal ansehen

```
python3 -m http.server 8000
```
Dann im Browser `http://localhost:8000` öffnen.

## Schulfächer (seit Version 8)

Schul-Einheiten liegen in `inhalte/<fach>/` und haben `"type": "schule"`. Jede Einheit hat Lektionen mit Aufgaben:

- `pairs` – Paare verbinden (z. B. wir singen – wir sangen)
- `type` – Antwort eintippen, optional vorher wählen (`choose`, z. B. hat/ist)
- `choice` – auswählen, auch „Stimmt das?“ mit `explain`
- `sort` – Wörter in Gruppen sortieren (z. B. Wortfamilien)
- `syllables` – Wort in Silben trennen (`answer` mit Bindestrichen)
- `photo` – im Heft schreiben, Foto als Nachweis (Fotomappe im Elternbereich)
- `column` – schriftlich rechnen (`nums`, `op` „+“ oder „-“): Ziffer für Ziffer ab den Einern, Plus mit Übertrag, Minus mit Entbündeln (bayerisches Verfahren)
- `chain` – Rechenweg in Schritten (`prompt`, `lines` = Liste aus [Text, Ergebnis])

Lektionen mit `"test": true` ziehen zufällige Aufgaben der ganzen Einheit, `"pick": "<id-anfang>"` übt eine Auswahl. Falsche Antworten kommen am Ende der Lektion nochmal und landen in der Lernkartei. Eine Stufe mit `"kinder": ["pirat"]` ist nur für diese Kinder voreingestellt, im Elternbereich änderbar.

## Version 56

- Elternbereich: Extra-Belohnungen zählen nur Diamanten seit Kontostart (alte nicht mehr), Löschen-Kreuz gut sichtbar, Auswertung zeigt „7 Tage keine, zuletzt …“ statt „noch keine Durchgänge“.

## Version 55

- Zockzeit-Konto: Diamanten zum Eintauschen zählen jetzt nur, was ab dem Start des Kontos neu verdient wurde (jeder Diamant mit Zeitpunkt). Damit steht das Konto auf allen Geräten verlässlich bei 0, auch wenn sie vorher nicht abgeglichen waren.

## Version 53

- Schnellerer Start: Alle Lektionen werden gleichzeitig geladen statt nacheinander.
- Die Startseite erscheint sofort, der Online-Abgleich läuft im Hintergrund. Nur beim allerersten Start auf einem Gerät wartet sie kurz darauf (sonst stimmen die Diamanten im Zockzeit-Konto nicht).
- Updates laden nur noch geänderte Dateien statt aller rund 640. Beim normalen Öffnen wird nichts mehr nachgeladen.
- Kommt ein Update mitten in einer Lektion, startet die App erst beim nächsten Wechsel zur Profilauswahl neu.
- Herunterwischen lädt die App nicht mehr versehentlich neu.

## Version 52

- Elternbereich zeigt beim Kind die eintauschbaren Diamanten statt der Gesamtzahl.

## Version 51

- Zockzeit-Konto: Kommt ein neuer Stand von einem anderen Gerät (Online-Speicherung), wird der offene Kontostand sofort neu angezeigt.
- Online-Speicherung: „Kein Internet“ erscheint nur noch, wenn das Gerät wirklich offline ist. Sonst steht der echte Grund da (z. B. Online-Speicher nicht erreichbar).

## Version 50

- Diamanten auch für Wiederholungen: Jede richtig gelöste fällige Aufgabe aus der Lernkartei gibt 1 💎, höchstens 10 am Tag. So können Kinder weiter Diamanten verdienen, wenn alle Lektionen geschafft sind.
- Neu beim Buchen: **+ Anton**. Eltern zählen die richtigen Antworten (✓) aus dem Anton-Verlauf zusammen und tragen sie ein; die App rechnet nach Kurs um (Voreinstellung 20 ✓ = 1 Minute Zockzeit, je Kind im Elternbereich einstellbar). Die Zeit zählt nicht, weil sie auch bei Untätigkeit weiterläuft.
- Oben im Profil stehen nur noch die Diamanten, die man ins Zockzeit-Konto tauschen kann (nicht mehr die Gesamtzahl).

## Version 49

- Neu auf der Startseite: **Belohnungen**, ein Zockzeit-Konto je Kind mit eigener Farbwelt (Nachtblau-Türkis).
- Zeit verdienen: Klavier üben (Mikrofon prüft, ob gespielt wird, Hörproben für Eltern), Ich komponiere (nur 3. Klasse, Lieder mit Namen, Notenblatt-Foto oder Vorspielen), Vorlesen. Alles 1 : 1, Eltern bestätigen mit dem Eltern-Code.
- Learnino-Diamanten tauschen: Kurs je Kind im Elternbereich (Start 50 💎 bzw. 20 💎 = 15 Min.). Beim Start zählen die bisherigen Diamanten als eingetauscht.
- Vorschuss-Deal: höchstens 30 Min., nur einer auf einmal, Zinsen vorher sichtbar vereinbart.
- Eltern buchen gezockte Minuten ab oder schenken Minuten mit „wofür“, für ein Kind oder beide; letzte Buchung rückgängig.
- Fach „Sachunterricht“ heißt jetzt „HSU“.
- Hörproben, Aufnahmen und Fotos bleiben nur auf dem Gerät; Hörproben werden nach 30 Tagen gelöscht.

## Version 48
- **Deutsch 3. Klasse für Nathans Probe „Wir wiederholen fleißig!“**, nur Wörter aus dem Unterricht, nichts auf Zeit:
  - **Lernwörter 2** (zählen, fühlen, fahren, der Stuhl, führen, sehr, der Zahn, nehmen, kehren, rühren, mehr, die Zahl, der Lehrer, die Lehrerin, wohnen, wählen): richtig geschrieben?, Silben trennen, Mehrzahl, Verben beugen (du nimmst, er nimmt, ihr nehmt; du fährst), Wortarten, ABC, Lückentext zum Diktat „Ein besonderes Schulprojekt“, Ins Heft, Test.
  - **Probe-Training** (wie das Übersichtsblatt der Lehrerin): stummes h (auch in Sätzen), Auslautverhärtung (Nomen, Verben, Adjektive aus dem Rechtschreibheft S. 49–51, Lernwörter 1, Arbeitsblätter), Adjektive steigern als Tabelle und Lückentext (Adjektive von den Steigerungsblättern), Wortstamm und Wortfamilie, Krönchenaufgabe (richtigen Satz finden, falsches Wort verbessern), Test.
- Erzeuger: `werkzeug/gen_deutsch_probe.py`.

## Version 47
- **HSU 3. Klasse nach Nathans Schulheft (Einträge 11–13, 10.–18.12.)**: neues Thema „Blinde Menschen und Blindenschrift“ (Blinde Menschen, Hilfsmittel, Lesetext „Leon kann nicht sehen“ mit 🔊, Helfen aber richtig, Die Blindenschrift, Blindenschrift schreiben, Test). In „Auge und Ohr“ neu: „Augen schützen“ und „Lernwörter für die Probe“.
- Neue Aufgabenart `braille` (`word`, `mode`: `write` = Punkte antippen wie „Kreise ausmalen“, `read` = Wort aufschreiben; Blindenalphabet aufklappbar). Alphabet in `js/content.js` (`BRAILLE`).
- Lesetexte im Sachunterricht haben jetzt einen 🔊-Knopf für den ganzen Text.
- Erzeuger: `werkzeug/gen_hsu.py` (Runde 5).

## Version 46
- **Deutsch 3. Klasse nach Nathans Heft (Dezember)**, nichts auf Zeit:
  - **Briefumschlag beschriften**: Absender, Briefmarke, Poststempel, Empfänger und die Teile der Adresse am gezeichneten Umschlag zuordnen, richtigen Umschlag erkennen, Adresse ordnen, Postleitzahl (DE 5, AT 4 Ziffern), Foto vom eigenen Umschlag.
  - **Texte überarbeiten**: Korrekturzeichen R, Gr, W, A, Z, Sb (wie auf dem Schulblatt), Sätze verbessern, Lenas Einladung mit Randzeichen überarbeiten, Checkliste „Überarbeitungstipps“ (Was fehlt?).
  - **Das stumme Dehnungs-h**: vor l, m, n, r; kein h nach qu, sch, sp, t; nicht jedes lange Wort hat ein h. Regelkarte nach dem Heft.
- **HSU 3. Klasse, Auge**: „Was Augen sehen“ (Farben, Formen, Bewegung, groß – klein, hell – dunkel, nah – fern) und **optische Täuschungen** (8 eigene Zeichnungen). Nach der Antwort zeigt das Bild Messlinien oder ein Lineal (`after` bei `choice`).
- Erzeuger: `werkzeug/gen_deutsch_texte2.py`, Zeichnungen `tm-*` und `umschlag*` in `werkzeug/gen_zeichnungen.py`.

## Version 45
- **Deutsch 3. Klasse wie auf den Schulblättern** (nach Nathans Deutsch-Blättern, nichts auf Zeit):
  - **Lesen und verstehen**: 6 eigene Lesetexte (St. Martin, Wiesn, Eichhörnchen, Pilze, Herbstdrachen, neue Mitschülerin) mit Zeilennummern. Der Text bleibt bei den Fragen oben stehen (aufklappbar). Richtig/falsch + verbessern, Sätze nummerieren, Lückentext, Satzenden, W-Fragen, Wörter in Zeilen finden, ähnliche Bedeutung, Eigenschaften zuordnen, im Text unterstreichen, freie Antworten im ganzen Satz (Foto). Am Ende Punkte mit 3 Smileys.
  - **Rätsel zu den Lesetexten** (freiwillig, nicht in Tests und Proben): Kreuzworträtsel mit Lösungswort, Silbenrätsel, Geheimcode.
  - **Silbenhäuschen** A/B/C und **Silben trennen** (auch einsilbige Wörter), **Verben** ich/du/er mit Wortkasten, Tabelle und Umlaut, **Fachwörter** (Grundstufe, Vergleichsstufen, Singular/Plural, bestimmter/unbestimmter Artikel), **Fehlertext** „Ein schöner Herbsttag“ (Verlängern) und Groß/klein, **Wortarten-Fallen** (sehr, viel, oft …) und **Regelfragen**, **Einladung: Stichpunkte** in 5 Farben.
  - **Blitzlesen ohne Zeit**: Das Wort bleibt stehen, bis „Gelesen“ getippt wird (`stay: true`).
- Neue Aufgabenarten `lesen` (Text zuerst lesen), `wtab` (Worttabelle mit Lücken `?wort|andere`), `kreuz` (Lösungswort-Rätsel). Einheiten können `texts` (Lesetexte), `punkte` (Smileys am Ende) und `frei` (nicht in Proben) haben. Aufgaben mit `text` zeigen den Lesetext. Textmarker: `why` (Erklärung bei Fehlern), `gehoert`, `hideLeft`, `cloud`.
- Erzeuger: `werkzeug/gen_deutsch_schule.py`, Regelkarten in `werkzeug/gen_regeln.py`.

## Version 43
- **Mathe 3. Klasse wie auf den Arbeitsblättern der Schule** (nichts auf Zeit): neue Einheiten Teilen mit Rest (mit Bild, Probe, Hinweis wenn der Rest zu groß ist, Teilen-Häuser), Zahlen bis 1000 mit Bildern (Stellentafel, Geheimschrift lesen und schreiben, Entbündeln), Sachaufgaben Frage–Rechnung–Antwort (auch zwei Schritte), Halbschriftlich bis 100, Einmaleins knobeln (Rechendreiecke, Mal-Tabellen, Rechenzeichen, Vergleichen, „Welche Zahlen passen?“, Kernaufgaben, magische Päckchen, Punkt vor Strich, Lösungswort, „Eine Zahl bleibt übrig“), Zahlenmauern und Muster.
- Neue Aufgabenarten `felder` (Lücken `[5]`, Tabelle `table`, Teilen-Haus `haus`, Rest-Hinweis `teiler`), `mauer`, `dreieck`, `kontrolle`, `mehrfach`, `geheim`, `sach`. Neue Bilder `geheim:3:4:5`, `pack:38:7`, `hze:8,0,11`.
- Erzeuger: `werkzeug/gen_mathe_k3_schule.py`.

## Version 34
- **Rechenrätsel** (Mathe 3. Klasse, Einheit „Rechenrätsel“): Rechengitter (Rechnungen waagerecht und senkrecht über gemeinsame Kästchen verbunden, Zahlen bis 100, Mal und Geteilt im Einmaleins) und Zahlenschlange (Startzahl, Pfeile mit Rechenschritten, verzweigt; bis 100 und bis 1000). Kästchen antippen, Zahl mit der Zifferntastatur eintragen, erst „Prüfen“ zeigt grün/rot. Rote Kästchen darf man einmal verbessern, danach stehen die richtigen Zahlen gelb da. Zahlenschlange: orange = richtig gerechnet, aber mit einer falschen Zahl davor.
- Gewertet wird jedes Kästchen beim ersten Prüfen. Falsche Rechnungen kommen einzeln am Ende der Lektion nochmal und in die Lernkartei (ID `rr:7·?=56`).
- Neue Aufgabenarten `gitter` (`grid`: Zeilen aus "", Rechenzeichen, "=", Zahl oder "?Zahl") und `schlange` (`nodes`, `edges`). Einheiten können einen Vorrat `pool` haben, Lektionen mit `pick` ziehen daraus zufällig. Rätsel kommen nicht in Tests und Proben.
- Erzeuger: `werkzeug/gen_raetsel.py` (alle Rätsel selbst erzeugt und geprüft: Jedes Gitter lässt sich Schritt für Schritt eindeutig lösen).

## Version 33
- **Regeln**: Regelkarten („Merke!“) in `inhalte/regeln.json`. Die Karte kommt vor der ersten Lektion eines Themas, solange sie noch nicht geschafft ist. Nach einem Fehler gibt es den Knopf „Regel ansehen“. Alle Regeln stehen im „Regelheft“ auf der Fachseite. Für Eleanor werden die Karten vorgelesen.
- **Regel-Detektiv** (Deutsch und Mathe 3. Klasse): „Welche Regel hilft?“
- **Wortarten-Werkstatt** (Deutsch 3. Klasse): Nomen, Verben, Adjektive sortieren, im Text anmalen (neue Aufgabenart `mark`, Wörter in eckigen Klammern: `[Hund|Nomen]`) und ein Ausmalbild nach Wortarten (`werkzeug/malen/wortarten.py` macht aus einem Silben-Malbild ein Wortarten-Malbild).
- **Wiederholung 2. Klasse** (Deutsch und Mathe, nach den Merkblättern der Schule, in eigenen Worten): Wortfamilien, Laute, Grundform, Fragewörter, Tausch- und Umkehraufgabe, Hundertertafel, über den Zehner, Körper, Uhr und Längen. Einheiten mit `"einstreuen": true` liefern in jeder zweiten Lektion eine Frage „Weißt du das noch?“ vorneweg.
- Wortarten-Farben wie in der Schule: Nomen blau, Verben rot, Adjektive grün, Artikel gelb.
- Erzeuger: `werkzeug/gen_regeln.py` (Regeln, Wortarten, Regel-Detektiv, Wiederholung; Farben der Wortarten stehen dort).

## Version 32
- Deutsch 3. Klasse: neue Stufe „3. Klasse · Sätze und Lesen“ mit Satzarten und Satzzeichen (inkl. Komma bei Aufzählungen), Subjekt und Prädikat (Umstellprobe, Satzglieder zählen), wörtliche Rede (Begleitsatz vorne/hinten) und Blitzlesen.
- Neue Aufgabenarten `build` (Satz aus Bausteinen bauen, jede richtige Reihenfolge zählt) und `flash` (Wort kurz zeigen, dann aus ähnlichen Wörtern wählen).
- Erzeuger: `werkzeug/gen_deutsch_k3c.py`.

## Version 31
- Mathe 3. Klasse stark erweitert (Gliederung nach Anton-Übersicht, abgeglichen mit LehrplanPLUS Bayern): Zahlen bis 1000 entdecken, Rechenwege, schriftlich plus und minus, Mal und geteilt mit großen Zahlen (inkl. Punkt vor Strich), Längen und Gewichte, Uhrzeit, Geld, Körper/Linien/Symmetrie, Daten und Zufall. Neue Stufe „3. Klasse · Extra für Profis“ (großes Einmaleins, Vielfache und Teiler, Flächeninhalt, Kommazahlen).
- Neue Aufgabenarten `column` und `chain`, neue Mathe-Bilder (Stellentafel, Hunderter/Zehner/Einer, Zahlenstrahl, Tausendertafel, Malkreuz, Körper, Würfelnetze, Würfelgebäude, Linien, Kästchenflächen).
- Erzeuger: `werkzeug/gen_mathe_k3.py` (JSON nicht von Hand ändern, sondern das Skript).

## Version 26
- Elternbereich nach Kind geordnet: je Kind ein Kasten mit Auswertung, „Das klappt noch nicht“, Belohnungen, Einstellungen (Name, Bestehen, Vorlesen) und Freigeschaltet.
- Lautsprecher sagt bei schon bekannter Aufgabe nur das Wort (z. B. „Affe“).
- Vorlesen: Die gleiche Aufgabenstellung wird pro Lektion nur beim ersten Mal von selbst vorgelesen. Danach nur auf Tipp aufs 🔊.

## Version 25
- Lektionen nur der Reihe nach: Die nächste Lektion öffnet sich erst, wenn die vorige bestanden ist (Testmodus ausgenommen).
- Bestehen ab 90 % beim ersten Versuch, pro Kind im Elternbereich einstellbar (70/80/90/100 %). Unter der Marke: "Fast geschafft", nochmal üben, Fehler kommen zuerst.
- Sterne zählen weiter geschaffte Lektionen. Neu: Diamanten für Qualität (3 = alles gleich richtig, 2 = bestanden, 1 = unter der Marke), pro Lektion zählt das beste Ergebnis.
- Belohnungen: Eltern legen fest "ab X Diamanten: Text". Beim Erreichen erscheint ein Feuerwerk mit dem Text.
- Probe: Sobald 2 Themen einer Stufe ganz geschafft sind, gibt es eine Probe mit 20 gemischten Aufgaben ohne Rückmeldung und mit Note. Notenspiegel im Elternbereich (Standard 1 ab 95, 2 ab 80, 3 ab 65, 4 ab 50, 5 ab 25 %).
- Auswertung im Elternbereich: letzte Durchgänge mit Ergebnis, Fehlklicks und Dauer, häufigste Fehler mit der falsch getippten Antwort.
- Alles davon wird online mit abgeglichen.

## Version 23
- Bilder in Aufgaben deutlich größer (Fragebild und Bild-Antworten).
- Schlecht erkennbare Bilder entfernt: Esel, Leopard, Teddy (beim Klatschen jetzt „Bär“ mit einer Silbe). Wo sie nur falsche Antwort waren, ersetzt durch eindeutige Bilder.

## Version 22
- Online-Abgleich holt bei offener App jede Minute den Stand der anderen Geräte und zeigt ihn auf Start- und Fachseite gleich an.

## Version 19
- **Online-Speicherung** (Supabase, optional): Nach einmaliger Anmeldung per E-Mail gleicht sich der Lernstand automatisch zwischen Tablet und Handy ab. Ohne Internet läuft alles lokal weiter. Beide Geräte werden zusammengeführt statt überschrieben (pro Aufgabe gewinnt die zuletzt geübte). Fotos bleiben auf dem Gerät. Einrichtung: `docs/supabase.sql` im Supabase-SQL-Editor ausführen, dann Projekt-URL und Publishable-Key in `js/cloud-config.js` eintragen.
- Offline-Speicher (Service Worker) repariert: `sw.js` war seit Version 16 versehentlich leer, die App lief dadurch ohne Internet nicht mehr.

## Version 18
- Elternbereich übersichtlicher: Alle Abschnitte sind zugeklappt und lassen sich einzeln aufklappen, „Freigeschaltet“ nach Kind und Fach, „Lernstand“ nach Fach und Stufe. Offene Abschnitte bleiben offen, solange die App läuft.
- Häkchen-Beschriftungen im Elternbereich wieder lesbar (waren weiß auf hellem Grund).

## Version 17
- **Namen** im Elternbereich eintragen: Die Startseite zeigt den Namen groß und die Klasse klein darunter. Die Namen stehen nur auf dem Gerät und in der Sicherungsdatei, nicht im Programmcode.

## Version 16
- Fehler behoben: Im Eltern-Code-Feld erschienen auf dem Handy keine Ziffern.
- Zurück-Knopf oben links größer und gelb mit „Zurück“.

## Version 15
- **Eltern-Code** statt Rechenaufgabe: Beim ersten Öffnen des Elternbereichs legt man auf jedem Gerät einen Code (4–8 Ziffern) fest. Nach 3 Fehlversuchen eine Minute Sperre. Der Code liegt nur als Prüfsumme auf dem Gerät, ist nicht in der Sicherungsdatei und bleibt beim Zurücksetzen erhalten. Ändern im Elternbereich.

## Version 14
- **Aufgaben vorlesen** pro Kind (Elternbereich): „Vorlesen“ (Aufgabe wird automatisch vorgelesen, Standard für die 1. Klasse), „Erst selbst lesen“ (🔊 geht erst nach ein paar Sekunden, am Ende steht, wie viele Aufgaben das Kind allein gelesen hat) oder „Aus“ (Standard 3. Klasse). Englische Wörter werden immer vorgesprochen.
- **Leserichtung** (Deutsch 1. Klasse, neu): gleiche Silbe finden (am/ma), fehlende Silbe ergänzen, am/ma und im/mi im Satz, Wörter richtig herum lesen.
- Neu aus den Heft-Anweisungen: „Was passt nicht?“ (Anfangsbuchstaben), Silben lesen und „Welcher Satz passt zum Bild?“, Namen in zwei Farben schreiben (Heft).

## Version 12
- **Testmodus** (im Elternbereich): eigener Lernstand, sieht alle Fächer und Stufen, alle Lektionen offen. „Test-Fortschritt löschen“ setzt nur den Testmodus zurück.
- **Deutsch 1. Klasse** (Profil „1. Klasse“): Anfangsbuchstaben, Silben (hören, klatschen, erste Silbe), Wörter lesen und „ist oder sind“. Alles mit Bild und Vorlesen, Antworten als große Buchstaben oder Bilder.
- **Deutsch 3. Klasse**: neu Nomen, Verlängern (d/t, g/k, b/p), doppelte Mitlaute mit ck und tz, lange Selbstlaute (ie, h, aa/ee/oo, ß), Ableiten (ä/e, äu/eu).
- Auswahl-Aufgaben können jetzt ein Bild zeigen (`pic`), Bilder als Antworten haben (`picOptions`) und große Antwortknöpfe (`bigOptions`).
