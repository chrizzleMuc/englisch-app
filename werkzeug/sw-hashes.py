#!/usr/bin/env python3
"""Schreibt sw-hashes.js: Prüfsumme je Datei aus FILES in sw.js.

Nach jeder Änderung (zusammen mit VERSION in sw.js) ausführen:
    python3 werkzeug/sw-hashes.py
Mit --check: nur prüfen, Fehlercode 1 wenn sw-hashes.js nicht passt.
"""
import hashlib, json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
sw = (root / "sw.js").read_text(encoding="utf-8")
block = re.search(r"const FILES = \[(.*?)\];", sw, re.S).group(1)
version = re.search(r'const VERSION = "([^"]+)"', sw).group(1)
files = re.findall(r'"([^"]+)"', block)
hashes, missing = {}, []
for f in files:
    p = root / ("index.html" if f == "./" else f)
    if not p.is_file():
        missing.append(f)
        continue
    hashes[f] = hashlib.sha1(p.read_bytes()).hexdigest()[:12]
out = ("// Automatisch erzeugt von werkzeug/sw-hashes.py, nicht von Hand ändern.\n"
       + "self.HASHES_VERSION = " + json.dumps(version) + ";\n"
       + "self.HASHES = " + json.dumps(hashes, indent=0, sort_keys=True) + ";\n")
target = root / "sw-hashes.js"
if missing:
    print("Fehlt (steht in FILES, Datei gibt es nicht):", *missing, sep="\n  ")
if "--check" in sys.argv:
    ok = target.is_file() and target.read_text(encoding="utf-8") == out
    print("sw-hashes.js passt." if ok else "sw-hashes.js ist veraltet: python3 werkzeug/sw-hashes.py ausführen.")
    sys.exit(0 if ok and not missing else 1)
target.write_text(out, encoding="utf-8")
print(f"sw-hashes.js: {len(hashes)} Dateien.")
sys.exit(1 if missing else 0)
