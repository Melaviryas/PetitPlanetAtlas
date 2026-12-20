"""Build PetitPlanetAtlas v0.6.1 from the public v0.4.6 catalog and images."""

from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/Melaviryas/PetitPlanetAtlas/releases/download/v0.4.6/PetitPlanetAtlas-v0.4.6-Preview.html"
BASE_HASH = "b612264ac6cc230245240cd772b7898c6479d72c40d45aa898f4f5e40b076567"


def build():
    with urlopen(BASE, timeout=60) as response:
        source = response.read(25_000_001)
    if sha256(source).hexdigest() != BASE_HASH:
        raise ValueError("Public v0.4.6 asset checksum mismatch")
    raw = source.decode("utf-8").split("const preview=", 1)[1].split(";\nconst $=", 1)[0]
    public = json.loads(raw)
    rows, images = public["rows"], public["images"]
    ids = {str(row[8]) for group in rows for row in group}
    if [len(group) for group in rows] != [139, 96, 82] or len(ids) != 317 or len(images) != 317:
        raise ValueError("Unexpected catalog or image inventory")
    data = json.dumps({"rows": rows, "images": images}, ensure_ascii=False).replace("</", "<\\/")
    template = (ROOT / "index.template.html").read_text(encoding="utf-8")
    if template.count("/*DATA*/null") != 1:
        raise ValueError("Missing or repeated data placeholder")
    output = Path.cwd() / "PetitPlanetAtlas-v0.6.1.html"
    output.write_bytes(template.replace("/*DATA*/null", data, 1).encode("utf-8"))
    print(output.name, sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    build()
