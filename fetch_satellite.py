#!/usr/bin/env python3
"""Download the satellite backdrops for each place in data/places.json.

Imagery: Sentinel-2 cloudless 2016 by EOX IT Services GmbH, CC BY 4.0
(contains modified Copernicus Sentinel data 2016 & 2017). This is the only
edition of that mosaic licensed for commercial use; later years are
non-commercial. Tiles are saved under src/static/sat/<place>/ and kept in the
repo, so the Friday build never needs to fetch them. Run again only after adding
a place:  python3 fetch_satellite.py
"""
import json
import math
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
COLS, ROWS = 5, 3


def tile_xy(lat, lon, z):
    n = 2 ** z
    r = math.radians(lat)
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n


def main():
    places = json.loads((ROOT / "data" / "places.json").read_text(encoding="utf-8"))
    for p in places:
        x, y = tile_xy(p["lat"], p["lon"], p["z"])
        x0, y0 = int(x - COLS / 2), int(y - ROWS / 2)
        out = ROOT / "src" / "static" / "sat" / p["id"]
        out.mkdir(parents=True, exist_ok=True)
        tiles = []
        for j in range(ROWS):
            for i in range(COLS):
                tx, ty = x0 + i, y0 + j
                f = out / f"{p['z']}-{tx}-{ty}.jpg"
                if not f.exists():
                    req = urllib.request.Request(URL.format(z=p["z"], x=tx, y=ty), headers={"User-Agent": "Mozilla/5.0"})
                    f.write_bytes(urllib.request.urlopen(req, timeout=30).read())
                    time.sleep(0.05)
                tiles.append(f"sat/{p['id']}/{f.name}")
        p["tiles"] = tiles
        p["cols"], p["rows"] = COLS, ROWS
        print(f"{p['id']}: {len(tiles)} tiles")
    (ROOT / "data" / "places.json").write_text(json.dumps(places, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
