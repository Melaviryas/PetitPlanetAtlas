"""Rebuild the single-file v0.4.6 atlas using the original public image pack."""

from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
ORIGINAL = (
    "https://github.com/Melaviryas/PetitPlanetAtlas/releases/download/"
    "v0.4.1/PetitPlanetAtlas-v0.4.1-Preview.1.html"
)
ORIGINAL_HASH = "597089714d41d172970a21df244574eeedc3853cc29b126d4c2148fb493b66e8"
OUTPUT_HASH = "b612264ac6cc230245240cd772b7898c6479d72c40d45aa898f4f5e40b076567"
OUTPUT_NAME = "PetitPlanetAtlas-v0.4.6-Preview.html"


def require_hash(data, expected, filename):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {filename}")


def build():
    with urlopen(ORIGINAL, timeout=60) as response:
        original = response.read()
    require_hash(original, ORIGINAL_HASH, "v0.4.1 HTML")
    javascript = original.decode("utf-8")
    data = json.loads(javascript.split("const preview=", 1)[1].split(";\nconst $=", 1)[0])
    region_groups = json.loads((ROOT / "regions.json").read_text(encoding="utf-8"))
    regions = {identifier: region for region, identifiers in region_groups.items() for identifier in identifiers}
    updated = set()
    for group in data["rows"]:
        for row in group:
            if row[8] in regions:
                if row[3] != "星屿特产":
                    raise ValueError(f"Unexpected previous region for {row[8]}")
                row[3] = regions[row[8]]
                updated.add(row[8])
    if updated != set(regions) or len(updated) != 112 or len(data["images"]) != 317:
        raise ValueError("Unexpected atlas entry or image count")

    template = (ROOT / "index.template.html").read_text(encoding="utf-8")
    if template.count("/*DATA*/null") != 1:
        raise ValueError("Missing or repeated data placeholder")
    output = template.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)).encode("utf-8")
    require_hash(output, OUTPUT_HASH, OUTPUT_NAME)
    (Path.cwd() / OUTPUT_NAME).write_bytes(output)
    print(f"{OUTPUT_NAME}  SHA-256 {OUTPUT_HASH}")


if __name__ == "__main__":
    build()
