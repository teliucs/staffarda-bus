#!/usr/bin/env python3
"""Rigenera stops.json (fermate GTT con coordinate) dal file stops.txt del GTFS di GTT.

Uso:
    curl -LO https://www.gtt.to.it/open_data/gtt_gtfs.zip
    unzip -o gtt_gtfs.zip stops.txt
    python3 tools/build-stops.py stops.txt

Formato di stops.json: [[palina, nome, indirizzo, lat, lon], ...]
Dati: GTT S.p.A. – Gruppo Torinese Trasporti (https://www.gtt.to.it), licenza GTFS di GTT.
Dopo averlo aggiornato, incrementa CACHE in sw.js.
"""

import csv
import json
import re
import sys
from pathlib import Path

# Parole che restano minuscole ("Ospedale Amedeo di Savoia") o maiuscole ("Grosseto FS")
LOWER = {"dopo", "di", "del", "della", "dei", "delle", "da", "de", "e", "la", "lo", "le", "il", "al", "alla", "ai", "in"}
UPPER = {"fs", "gtt", "ii", "iii", "iv", "xx", "xxv", "asl", "h"}


def nice_name(raw):
    name = re.sub(r"^Fermata\s+\S+\s*-\s*", "", raw.strip())
    name = re.sub(r"\s+", " ", name)
    words = []
    for i, word in enumerate(name.lower().split()):
        if word in UPPER:
            words.append(word.upper())
        elif i > 0 and word in LOWER:
            words.append(word)
        else:
            # Maiuscola anche dopo apostrofo, punto, trattino o parentesi: "D'Azeglio", "Torino (Stradella)"
            words.append(re.sub(r"(^|['.\-/(])(\w)", lambda m: m.group(1) + m.group(2).upper(), word))
    return " ".join(words)


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "stops.txt")
    out = Path(__file__).resolve().parent.parent / "stops.json"

    stops = {}
    with src.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            code = row["stop_code"].strip()
            # Solo le paline con numero (le stazioni "contenitore" non hanno orari)
            if row.get("location_type") or not code.isdigit() or code in stops:
                continue
            try:
                lat, lon = float(row["stop_lat"]), float(row["stop_lon"])
            except ValueError:
                continue
            stops[code] = [code, nice_name(row["stop_name"]), nice_name(row.get("stop_desc") or ""), round(lat, 5), round(lon, 5)]

    data = sorted(stops.values(), key=lambda s: int(s[0]))
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(data)} fermate scritte in {out}")


if __name__ == "__main__":
    main()
