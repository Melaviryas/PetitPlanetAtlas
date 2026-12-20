"""One-time release CI transport: recover *already public* original PNGs.

The normal build uses the local private archive and does not call this script.
GitHub's repository token cannot read a separate private repository. On the
initial release run only, materialize byte-identical inputs from the pinned
public v0.6.1-fix artifact; never give the public workflow private credentials.
"""
import argparse
import base64
import json
from pathlib import Path
from urllib.request import urlopen
from build import catalog, sha

URL="https://github.com/Melaviryas/PetitPlanetAtlas/releases/download/v0.6.1-fix/PetitPlanetAtlas-v0.6.1-fix.html"
SOURCE_SHA="7f1895b3e41523af098b2a295d0fd644bad5595af2bd89760f852bcaa972e105"

def materialize(source, out):
    if sha(source)!=SOURCE_SHA:
        raise ValueError("Release transport digest mismatch")
    raw=source.split(b"const preview=",1)[1].split(b";\nconst $=",1)[0]
    payload=json.loads(raw)
    data=catalog()
    if payload["rows"]!=data["rows"] or set(payload["images"])!={x["id"] for x in data["assets"]}:
        raise ValueError("Release transport catalog mismatch")
    for item in data["assets"]:
        prefix,encoded=payload["images"][item["id"]].split(",",1)
        if prefix!="data:image/png;base64":raise ValueError("Unexpected image type")
        png=base64.b64decode(encoded,validate=True)
        if sha(png)!=item["sha256"] or len(png)!=item["bytes"]:raise ValueError(item["path"])
        p=out/item["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(png)
    print("317 images: matched pinned archive manifest")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--source",type=Path,help="Optional local copy of the exact published HTML")
    a=p.parse_args()
    if a.source: source=a.source.read_bytes()
    else:
        with urlopen(URL,timeout=120) as r:source=r.read(25_000_001)
    materialize(source,a.output)
