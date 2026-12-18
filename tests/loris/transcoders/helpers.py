from contextlib import contextmanager
from loris.transcoders.kakadu_jp2_transcoder import KakaduJp2Transcoder
from loris.transcoders.openjpeg_jp2_transcoder import OpenJpegJp2Transcoder
from os import unlink
from os.path import exists
from PIL import Image
from pytest import mark

BLACK = (0, 0, 0)
BLUE = (0, 0, 150)
DARK_SLATE = (49, 79, 79)
GREEN = (0, 150, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
RED = (150, 0, 0)
WHITE = (255, 255, 255)

requires_kakadu = mark.skipif(
    not exists(KakaduJp2Transcoder._find_kakadu()[1]),
    reason="no bundled Kakadu binary for this platform",
)
requires_openjpeg = mark.skipif(
    not exists(OpenJpegJp2Transcoder._find_openjpeg()[1]),
    reason="no bundled OpenJPEG binary for this platform",
)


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
