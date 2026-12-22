# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli>=1.1"]
# ///
"""Run `uv run tools/fonts.py` to refresh the self-hosted WOFF2 files after adding posts.

Hexo uses the committed files directly. New characters fall back to local fonts
until this optional refresh. The upstream fonts and licenses are pinned here.
"""
from hashlib import sha256
from io import BytesIO
from math import radians, tan
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
from urllib.request import urlopen
from zipfile import ZipFile

from fontTools import subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "themes/cyberpunk2077"
DEST = THEME / "source/fonts"
GOOGLE = "https://raw.githubusercontent.com/google/fonts/ba5b6e57f9ba58c967fbe54dafb5eaa12fcc77c9/ofl"
SMILEY = "https://github.com/atelier-anchor/smiley-sans/releases/download/v2.0.1/smiley-sans-v2.0.1.zip"
FONTS = [
    # Family, source name, filename, SHA-256 of the original TTF, fixed weight (if any)
    ("Grid", "orbitron", "Orbitron[wght].ttf", "f42db2dd16e642258e35782916eceb1dcdbea06fb958d77ad71dc5963587e8fd", None),
    ("Type", "oxanium", "Oxanium[wght].ttf", "2ce01d946e1e1ffc8d7eecfffbda8623bedd63eaf811a20488c4b69af45babb0", None),
    ("Mono", "jetbrainsmono", "JetBrainsMono[wght].ttf", "48715a42ec242c21e9f02692891e147d022299a52e48d5e413e1a942193ffeda", 450),
    ("Text", "notosanssc", "NotoSansSC[wght].ttf", "a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da", 420),
    ("Slant", "smiley", "SmileySans-Oblique.ttf", "b447d7e781f08bc95c4c9f23ba71ed2b8ebb639aa7184485c71c4ca5afcd25c4", None),
]


def fetch(url):
    with urlopen(url, timeout=60) as response:
        return response.read()


def source_files(source, filename):
    if source == "smiley":
        with ZipFile(BytesIO(fetch(SMILEY))) as archive:
            ttf = archive.read(filename)
        return ttf, fetch("https://raw.githubusercontent.com/atelier-anchor/smiley-sans/v2.0.1/LICENSE")
    return fetch(f"{GOOGLE}/{source}/{quote(filename)}"), fetch(f"{GOOGLE}/{source}/OFL.txt")


def characters():
    chars = set("“”‘’、。「」《》【】（）？！：；，…—　")
    for directory in (ROOT / "source", THEME / "layout", THEME / "source/js"):
        for path in directory.rglob("*"):
            if path.suffix in {".md", ".ejs", ".html", ".js", ".yml"}:
                chars.update(c for c in path.read_text() if ord(c) >= 0x3000)
    return set(map(ord, chars))


def incline(font):
    """Match the angle, width and optical center of the adjacent Han lettering."""
    glyphs = font.getGlyphSet()
    paths = {}
    for name in font.getGlyphOrder():
        recording = DecomposingRecordingPen(glyphs)
        glyphs[name].draw(recording)
        pen = TTGlyphPen(None)
        recording.replay(TransformPen(pen, (.94, 0, tan(radians(8)), 1.045, -46, 24)))
        paths[name] = pen.glyph()
    for name, glyph in paths.items():
        font["glyf"][name] = glyph
        glyph.recalcBounds(font["glyf"])
        advance, _ = font["hmtx"][name]
        font["hmtx"][name] = (round(advance * .94), glyph.xMin)
    font["post"].italicAngle = -8


def webfont(ttf, name, weight, cjk, path):
    font = TTFont(BytesIO(ttf), recalcTimestamp=False)
    options = subset.Options()
    options.name_IDs += [13, 14]
    options.layout_features += ["zero"]
    if name == "Angle":
        options.hinting = False
    plan = subset.Subsetter(options)
    plan.populate(unicodes=cjk if name in {"Text", "Slant"} else range(0x3000))
    plan.subset(font)
    if weight:
        instantiateVariableFont(font, {"wght":weight}, inplace=True)
    if name == "Angle":
        incline(font)
    # Use new family, PostScript and unique names for derivative subsets (SIL OFL).
    family = "Chao Lab " + name
    for key in (1, 3, 4, 6, 16, 21, 25):
        font["name"].removeNames(nameID=key)
    for key in (1, 3, 4, 6):
        font["name"].setName(family.replace(" ", "") if key == 6 else family, key, 3, 1, 0x409)
    if "fvar" in font:
        for instance in font["fvar"].instances:
            if instance.postscriptNameID != 0xFFFF:
                style = font["name"].getDebugName(instance.subfamilyNameID)
                postscript = f"{family}-{style}".replace(" ", "")
                font["name"].setName(postscript, instance.postscriptNameID, 3, 1, 0x409)
    font.flavor = "woff2"
    font.save(path)
    print(f"{name}: {len(font.getBestCmap())} characters, {path.stat().st_size:,} bytes")


def build():
    cjk = characters()
    with TemporaryDirectory(dir=THEME) as tmp:
        for name, source, filename, digest, weight in FONTS:
            ttf, license_text = source_files(source, filename)
            if sha256(ttf).hexdigest() != digest or b"SIL OPEN FONT LICENSE" not in license_text.upper():
                raise ValueError(f"Check the upstream source and license for {filename}")
            license_text = b"\n".join(line.rstrip() for line in license_text.splitlines()) + b"\n"
            (Path(tmp) / f"OFL-{source}.txt").write_bytes(license_text)
            webfont(ttf, name, weight, cjk, Path(tmp) / f"{name.lower()}.woff2")
            if name == "Type":
                webfont(ttf, "Angle", 675, cjk, Path(tmp) / "angle.woff2")
        DEST.mkdir(exist_ok=True)
        for file in Path(tmp).iterdir():
            file.replace(DEST / file.name)


if __name__ == "__main__":
    build()
