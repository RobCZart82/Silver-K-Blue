"""Reproduce the two Blue glass fader exports in memory and verify their pixels."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "blue"


def check(root=ROOT):
    from PIL import Image

    with Image.open(root / "Design/Masters/fader-blue-glass.png") as source:
        master = source.convert("RGBA")
    box = master.getchannel("A").point(lambda a: 255 if a >= 16 else 0).getbbox()
    if not box:
        raise ValueError("No visible glass fader in master")
    for variant, scale in (("Standard", 1), ("Retina 4K", 4)):
        path = root / "Skins" / f"Silver-K Blue {variant} v1.0/assets/faderThumb-blue-glass.png"
        cap = master.crop(box).resize((36 * scale, 18 * scale), Image.Resampling.LANCZOS)
        expected = Image.new("RGBA", (40 * scale, 22 * scale))
        expected.alpha_composite(cap, (2 * scale, 2 * scale))
        with Image.open(path) as actual:
            if actual.size != expected.size or actual.convert("RGBA").tobytes() != expected.tobytes():
                raise ValueError(f"{variant}: exported pixels differ from master")
        print(f"{variant}: pixels match")


if __name__ == "__main__":
    try:
        check()
    except ImportError:
        raise SystemExit("Install Pillow==11.3.0 in a virtual environment")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
