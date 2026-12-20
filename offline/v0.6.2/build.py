"""Build three standalone offline HTML files from a checked-out asset archive.

The normal build never downloads old versions or reads local collection progress.
"""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent
VARIANTS = ("原图", "标准", "轻量")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def catalog():
    data = json.loads((ROOT / "catalog.json").read_text())
    assert [len(group) for group in data["rows"]] == [139, 96, 82]
    ids = [str(row[8]) for group in data["rows"] for row in group]
    assert len(ids) == len(set(ids)) == len(data["assets"]) == 317
    assert set(ids) == {image["id"] for image in data["assets"]}
    return data

def encode(path, item):
    raw = path.read_bytes()
    if len(raw) != item["bytes"] or sha(raw) != item["sha256"]:
        raise ValueError(f"Unexpected source bytes: {item['path']}")
    with Image.open(io.BytesIO(raw)) as image:
        if image.format != "PNG" or image.size != (item["width"], item["height"]):
            raise ValueError(f"Unexpected source PNG: {item['path']}")
        src = image.convert("RGBA")
    result = [("png", raw)]
    for lossless in (True, False):
        buf = io.BytesIO()
        src.save(buf, format="WEBP", lossless=lossless, quality=88 if not lossless else 75,
                 method=4, exact=False)
        encoded = buf.getvalue()
        with Image.open(io.BytesIO(encoded)) as image:
            dst = image.convert("RGBA")
        if dst.size != src.size or ImageChops.difference(src.getchannel("A"), dst.getchannel("A")).getbbox():
            raise ValueError(f"WebP size/alpha changed: {item['path']}")
        if lossless and src.tobytes() != dst.tobytes():
            # Ignore unused RGB values under pixels whose alpha is zero.
            a = src.getchannel("A").point(lambda x: 255 if x else 0)
            diff = ImageChops.multiply(ImageChops.difference(src.convert("RGB"),dst.convert("RGB")),
                                        Image.merge("RGB",(a,a,a)))
            if any(c.getbbox() for c in diff.split()):
                raise ValueError(f"Lossless visible RGB changed: {item['path']}")
        result.append(("webp", encoded))
    return result

def build(assets, output):
    data = catalog()
    manifest = assets / "manifest.json"
    if manifest.exists() and sha(manifest.read_bytes()) != data["asset_manifest_sha256"]:
        raise ValueError("Asset archive manifest differs from pinned snapshot")
    images = [{}, {}, {}]
    for item in data["assets"]:
        for i, (kind, raw) in enumerate(encode(assets / item["path"], item)):
            images[i][item["id"]] = f"data:image/{kind};base64,"+base64.b64encode(raw).decode("ascii")
    template = (ROOT / "index.template.html").read_text()
    assert template.count("/*DATA*/null") == 1 and template.count("/*VARIANT*/") == 2
    output.mkdir(parents=True, exist_ok=True)
    for i, variant in enumerate(VARIANTS):
        payload=json.dumps({"rows":data["rows"],"images":images[i]}, ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
        html=template.replace("/*DATA*/null",payload).replace("/*VARIANT*/",variant)
        file=output / f"PetitPlanetAtlas-v0.6.2-{variant}.html"
        file.write_bytes(html.encode("utf-8"))
        print(f"{file.name}: {file.stat().st_size:,} bytes; SHA256 {sha(file.read_bytes())}")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets",type=Path,required=True,help="Root of the pinned original asset archive")
    parser.add_argument("--output",type=Path,default=Path("dist-v0.6.2"))
    args=parser.parse_args()
    build(args.assets,args.output)
