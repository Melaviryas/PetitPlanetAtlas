"""Build the exact v0.6.1-fix single HTML from public v0.6.1 data."""
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/Melaviryas/PetitPlanetAtlas/releases/download/v0.6.1/PetitPlanetAtlas-v0.6.1.html"
BASE_SHA = "c05acb376c181bba9cc73c693e2b0172b0fc0b1ecf046baaad3cbc37cdfb960a"
FIX_SHA = "7f1895b3e41523af098b2a295d0fd644bad5595af2bd89760f852bcaa972e105"
with urlopen(BASE, timeout=60) as response:
    source = response.read(25_000_001)
if sha256(source).hexdigest() != BASE_SHA:
    raise ValueError("Public catalog SHA-256 mismatch")
raw = source.split(b"const preview=", 1)[1].split(b";\nconst $=", 1)[0]
public = json.loads(raw)
if [len(group) for group in public["rows"]] != [139, 96, 82] or len(public["images"]) != 317:
    raise ValueError("Unexpected public catalog")
template = (ROOT / "index.template.html").read_bytes()
if template.count(b"/*DATA*/null") != 1:
    raise ValueError("Expected one data placeholder")
data = template.replace(b"/*DATA*/null", raw)
if sha256(data).hexdigest() != FIX_SHA:
    raise ValueError("Build differs from the verified local HTML")
Path("PetitPlanetAtlas-v0.6.1-fix.html").write_bytes(data)
print(FIX_SHA)
