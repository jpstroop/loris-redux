from logging import getLogger
from loris.constants import KEYWORD_FULL
from loris.transcoders.abstract_jp2_transcoder import AbstractJp2Transcoder
from loris.transcoders.api import AbstractTranscoder
from shlex import quote

logger = getLogger("loris")


class OpenJpegJp2Transcoder(AbstractJp2Transcoder, AbstractTranscoder):
    binary_name = "opj_decompress"

    def __init__(self, config):
        AbstractTranscoder.__init__(self, config)
        AbstractJp2Transcoder.__init__(self, config)

    def _build_command(self, image_request, fifo_path):
        i_param = f"-i {image_request.file_path}"
        o_param = f"-o {fifo_path}"
        d_param = OpenJpegJp2Transcoder.decode_area_from_image_request(image_request)
        r_param = OpenJpegJp2Transcoder.reduce_from_image_request(image_request)
        return f"{quote(self.bin)} {i_param} {o_param} {d_param} {r_param}"

    @staticmethod
    def decode_area_from_image_request(image_request):
        # analogous to kdu_expand -{region} but works w/ pixels
        if image_request.region_request_type is KEYWORD_FULL:
            return ""
        else:
            x = image_request.region_pixel_x
            y = image_request.region_pixel_y
            w = image_request.region_pixel_x + image_request.region_pixel_w
            h = image_request.region_pixel_y + image_request.region_pixel_h
            return f"-d {x},{y},{w},{h}"

    @staticmethod
    def reduce_from_image_request(image_request):
        arg = OpenJpegJp2Transcoder.reduce_arg_from_image_request(image_request)
        return f"-r {arg}"
