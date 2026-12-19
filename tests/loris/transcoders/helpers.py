from contextlib import contextmanager
from loris.transcoders.openjpeg_jp2_transcoder import OpenJpegJp2Transcoder
from os import environ
from os import unlink
from pathlib import Path
from PIL import Image
from shutil import which

BLACK = (0, 0, 0)
BLUE = (0, 0, 150)
DARK_SLATE = (49, 79, 79)
GREEN = (0, 150, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
RED = (150, 0, 0)
WHITE = (255, 255, 255)

KAKADU_CONFIG = {"bin": environ.get("KDU_EXPAND"), "lib": environ.get("KDU_LIB")}


def make_executable(directory: Path, name: str) -> Path:
    """Write an empty shell script named ``name`` in ``directory`` and make it executable."""
    binary = directory / name
    binary.write_text("#!/bin/sh\n")
    binary.chmod(0o755)
    return binary


def openjpeg_available() -> bool:
    """Return whether opj_decompress is on ``PATH``."""
    return which(OpenJpegJp2Transcoder.binary_name) is not None


def kakadu_available() -> bool:
    """Return whether ``KDU_EXPAND`` names a kdu_expand executable."""
    kdu_expand = KAKADU_CONFIG["bin"]
    return kdu_expand is not None and which(kdu_expand) is not None


def is_close_color(src_rgb, expected_rgb, threshold=10):
    # Try to account for variations in color that result from compression
    pairs = map(sorted, zip(src_rgb, expected_rgb))
    return all(d <= threshold for d in map(lambda t: t[1] - t[0], pairs))


@contextmanager
def tmp_image(bytes_io, fmt="jpg"):
    tmp = f"/tmp/loris_tmp/img.{fmt}"
    try:
        with open(tmp, "wb") as f:
            f.write(bytes_io.getvalue())
        i = Image.open(tmp)
        yield i
    finally:
        unlink(tmp)
