"""Asset loader with path resolution independent of working directory."""
from pathlib import Path
from pygame import image, transform

_IMGS_DIR = Path(__file__).resolve().parent.parent / "imgs"


def _load_2x(filename: str):
    return transform.scale2x(image.load(str(_IMGS_DIR / filename)))


BIRD_IMGS = [
    _load_2x("bird1.png"),
    _load_2x("bird2.png"),
    _load_2x("bird3.png"),
]
PIPE_IMG = _load_2x("pipe.png")
BG_IMG = _load_2x("bg.png")
BASE_IMG = _load_2x("base.png")
