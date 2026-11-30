#!/usr/bin/env python3
"""Verwerkt review_*.json in pt/<pagina>.txt en overrides.json (regel-specifiek, letterlijke vervanging).
Volgorde: de opgegeven bestanden na elkaar; een correctie die niet meer past (regel al gewijzigd) gaat naar conflicts_pt.json.
Gebruik: python3 apply_reviews.py review_C.json review_A.json review_B.json"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ovr = json.load(open(os.path.join(HERE, "overrides.json"), encoding="utf-8"))
L = {}
def lines(p):
    if p not in L:
        L[p] = open(os.path.join(HERE, "pt", p + ".txt"), encoding="utf-8").read().rstrip("\n").split("\n")
    return L[p]
conf, stats = [], {}
for fn in sys.argv[1:]:
    n = 0
    for i, e in enumerate(json.load(open(os.path.join(HERE, fn), encoding="utf-8"))):
        p, ln, old, new = e.get("page", "").replace(".txt", ""), e.get("line"), e.get("old", ""), e.get("new", "")
        if not old or old == new or not os.path.exists(os.path.join(HERE, "pt", p + ".txt")):
            conf.append({"src": fn, "i": i, "reason": "geen tekstwijziging", **e}); continue
        ls = lines(p)
        if not isinstance(ln, int) or not 0 < ln <= len(ls):
            conf.append({"src": fn, "i": i, "reason": "regelnummer", **e}); continue
        cur = ls[ln - 1]
        if cur.startswith("@@OVR"):
            key = cur.strip()[6:-2]; txt = ovr[key]
            if txt.count(old) == 1:
                ovr[key] = txt.replace(old, new); n += 1
            else:
                conf.append({"src": fn, "i": i, "reason": "past niet (override)", **e})
            continue
        if cur.count(old) == 1:
            ls[ln - 1] = cur.replace(old, new); n += 1
        else:
            conf.append({"src": fn, "i": i, "reason": "past niet", "now": cur[:200], **e})
    stats[fn] = n
for p, ls in L.items():
    open(os.path.join(HERE, "pt", p + ".txt"), "w", encoding="utf-8").write("\n".join(ls) + "\n")
json.dump(ovr, open(os.path.join(HERE, "overrides.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(conf, open(os.path.join(HERE, "conflicts_pt.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(stats, "conflicten:", len(conf))
