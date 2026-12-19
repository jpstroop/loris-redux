from abc import ABCMeta
from abc import abstractmethod
from contextlib import contextmanager
from logging import getLogger
from loris.transcoders.pillow_transcoder import PillowTranscoder
from math import ceil
from math import log
from os import makedirs
from os import mkfifo
from os import unlink
from os.path import isdir
from os.path import join
from PIL import Image
from random import choice
from shlex import split
from shutil import which
from string import ascii_lowercase
from subprocess import DEVNULL
from subprocess import Popen
from warnings import simplefilter

logger = getLogger("loris")
# Pillow thinks we leave our fifos open. We don't:
simplefilter("ignore", ResourceWarning)


def _not_found_message(binary_name: str) -> str:
    return f"{binary_name} not found on PATH; install it or set bin in the transcoder config"


class AbstractJp2Transcoder(metaclass=ABCMeta):
    """Shared behavior for transcoders that shell out to a JPEG2000 decoder.

    The decoder is ``bin`` from the transcoder config, or ``binary_name`` found
    on ``PATH`` when ``bin`` is null. ``lib``, when set, is the directory added
    to the decoder's library path.

    Attributes:
        binary_name: The decoder executable to look for on ``PATH``.
        bin: The resolved path to the decoder, or None when it was not found.
        env: The environment the decoder runs with.
    """

    binary_name: str

    def __init__(self, config):
        self.pillow_transcoder = PillowTranscoder()
        self.tmp = config.get("tmp", "/tmp/loris_tmp")
        makedirs(self.tmp, exist_ok=True)  # let errors bubble up for now
        self.bin = AbstractJp2Transcoder._resolve_bin(config.get("bin"), self.binary_name)
        self.env = AbstractJp2Transcoder._library_env(config.get("lib"))

    @staticmethod
    def _resolve_bin(configured: object, binary_name: str) -> str | None:
        if configured is None:
            found = which(binary_name)
            if found is None:
                logger.warning(_not_found_message(binary_name))
            return found
        if not isinstance(configured, str):
            raise ValueError(f"Transcoder bin must be a path to {binary_name}, got {configured!r}")
        resolved = which(configured)
        if resolved is None:
            raise ValueError(f"Transcoder bin {configured!r} is not an executable file")
        return resolved

    @staticmethod
    def _library_env(lib: object) -> dict[str, str]:
        if lib is None:
            return {}
        if not isinstance(lib, str) or not isdir(lib):
            raise ValueError(f"Transcoder lib {lib!r} is not a directory")
        return {"LD_LIBRARY_PATH": lib, "DYLD_LIBRARY_PATH": lib}

    @abstractmethod
    def _build_command(self, image_request, fifo_path):
        pass

    def execute(self, image_request):
        if self.bin is None:
            raise RuntimeError(_not_found_message(self.binary_name))
        with self._named_pipe() as fifo_path:
            cmd = self._build_command(image_request, fifo_path)
            self._run_cmd(cmd, fifo_path)
            pillow_image = self._run_cmd(cmd, fifo_path)
        return self.pillow_transcoder.execute_with_pil_image(pillow_image, image_request)

    def _run_cmd(self, cmd, fifo_path):
        # Note: if this is causing trouble, remove stdout and stderr arg for
        # debugging
        # proc = Popen(split(cmd), bufsize=-1, env=self.env)
        proc = Popen(split(cmd), stdout=DEVNULL, stderr=DEVNULL, bufsize=-1, env=self.env)
        # THIS CAN BLOCK. See http://stackoverflow.com/q/40352825/714478
        pillow_image = Image.open(fifo_path)
        proc.wait()
        return pillow_image

    @contextmanager
    def _named_pipe(self, extension="bmp"):
        # Make a unique named pipe and yield the path
        try:
            name = "".join(choice(ascii_lowercase) for x in range(6))
            pth = f"{join(self.tmp, name)}.{extension}"
            mkfifo(pth)
            yield pth
        finally:
            unlink(pth)
            logger.debug("Unlinked %s", pth)

    @staticmethod
    def reduce_arg_from_image_request(image_request):
        req_w = image_request.width
        req_h = image_request.height
        full_w = image_request.info.width
        full_h = image_request.info.height
        scales = image_request.info.all_scales
        scales_to_reduce_arg = AbstractJp2Transcoder._scales_to_reduce_arg
        return scales_to_reduce_arg(req_w, req_h, full_w, full_h, scales)

    @staticmethod
    def _scales_to_reduce_arg(req_w, req_h, full_w, full_h, scales=[]):
        get_closest_scale = AbstractJp2Transcoder._get_closest_scale
        closest_scale = get_closest_scale(req_w, req_h, full_w, full_h, scales)
        reduce_arg = int(log(closest_scale, 2))
        return str(reduce_arg)

    @staticmethod
    def _scale_dimension(dim, scale):
        return ceil(dim / scale)  # Kakadu and OpenJPEG always seem to ceil

    @staticmethod
    def _get_closest_scale(req_w, req_h, full_w, full_h, scales=[]):
        if (req_w > full_w or req_h > full_h) or not scales:
            return 1
        else:
            is_larger = AbstractJp2Transcoder._scale_is_larger
            larger_scales = [
                scale for scale in scales if is_larger(req_w, req_h, full_w, full_h, scale)
            ]
            return max(larger_scales)

    @staticmethod
    def _scale_is_larger(req_w, req_h, full_w, full_h, scale):
        # Returns True if scaling the full size image results in an image
        # that is larger than the request. The idea is to let the JP2 library
        # get us as close as possible to the image we want before PIL has to
        # take over.
        scale_dim = AbstractJp2Transcoder._scale_dimension
        w_larger = scale_dim(full_w, scale) >= req_w
        h_larger = scale_dim(full_h, scale) >= req_h
        return w_larger and h_larger
