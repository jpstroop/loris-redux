from logging import WARNING
from loris.transcoders.abstract_jp2_transcoder import AbstractJp2Transcoder
import os
import pytest
import stat
from tests.loris.transcoders.helpers import make_executable
from unittest.mock import Mock

FAKE_DECODER = "fake_decoder"


class ActualJp2Transcoder(AbstractJp2Transcoder):
    binary_name = FAKE_DECODER

    def _build_command(self, image_request, fifo_path):
        pass


class TestAbstractJp2Transcoder(object):
    def test_bin_found_on_path(self, tmp_path, monkeypatch):
        binary = make_executable(tmp_path, FAKE_DECODER)
        monkeypatch.setenv("PATH", str(tmp_path))
        assert ActualJp2Transcoder({}).bin == str(binary)

    def test_bin_missing_from_path_is_none(self, tmp_path, monkeypatch, caplog):
        monkeypatch.setenv("PATH", str(tmp_path))
        with caplog.at_level(WARNING, logger="loris"):
            assert ActualJp2Transcoder({}).bin is None
        assert [
            record
            for record in caplog.records
            if record.name == "loris"
            and record.levelno == WARNING
            and "fake_decoder not found on PATH" in record.getMessage()
        ]

    def test_bin_from_config_empty_string_message_shows_value(self):
        with pytest.raises(ValueError, match="Transcoder bin '' is not an executable file"):
            ActualJp2Transcoder({"bin": ""})

    def test_bin_null_in_config_searches_path(self, tmp_path, monkeypatch):
        binary = make_executable(tmp_path, FAKE_DECODER)
        monkeypatch.setenv("PATH", str(tmp_path))
        assert ActualJp2Transcoder({"bin": None}).bin == str(binary)

    def test_bin_from_config(self, tmp_path, monkeypatch):
        monkeypatch.setenv("PATH", "")
        binary = make_executable(tmp_path, "custom_decoder")
        assert ActualJp2Transcoder({"bin": str(binary)}).bin == str(binary)

    def test_bin_from_config_wins_over_path(self, tmp_path, monkeypatch):
        on_path = tmp_path / "on_path"
        on_path.mkdir()
        make_executable(on_path, FAKE_DECODER)
        monkeypatch.setenv("PATH", str(on_path))
        configured = make_executable(tmp_path, FAKE_DECODER)
        assert ActualJp2Transcoder({"bin": str(configured)}).bin == str(configured)

    def test_bin_from_config_missing_raises(self, tmp_path):
        missing = tmp_path / "nope"
        with pytest.raises(ValueError, match="is not an executable file"):
            ActualJp2Transcoder({"bin": str(missing)})

    def test_bin_from_config_not_executable_raises(self, tmp_path):
        binary = tmp_path / FAKE_DECODER
        binary.write_text("")
        with pytest.raises(ValueError, match="is not an executable file"):
            ActualJp2Transcoder({"bin": str(binary)})

    def test_bin_from_config_not_a_string_raises(self):
        with pytest.raises(ValueError, match="must be a path to fake_decoder"):
            ActualJp2Transcoder({"bin": 42})

    def test_env_without_lib_is_empty(self):
        assert ActualJp2Transcoder({}).env == {}

    def test_env_with_lib_sets_library_paths(self, tmp_path):
        transcoder = ActualJp2Transcoder({"lib": str(tmp_path)})
        expected = {"LD_LIBRARY_PATH": str(tmp_path), "DYLD_LIBRARY_PATH": str(tmp_path)}
        assert transcoder.env == expected

    def test_lib_missing_raises(self, tmp_path):
        missing = tmp_path / "nope"
        with pytest.raises(ValueError, match="is not a directory"):
            ActualJp2Transcoder({"lib": str(missing)})

    def test_lib_not_a_string_raises(self):
        with pytest.raises(ValueError, match="is not a directory"):
            ActualJp2Transcoder({"lib": ["/usr/lib"]})

    def test_execute_without_bin_raises(self, tmp_path, monkeypatch):
        monkeypatch.setenv("PATH", str(tmp_path))
        transcoder = ActualJp2Transcoder({})
        with pytest.raises(RuntimeError, match="fake_decoder not found on PATH"):
            transcoder.execute(Mock())

    def test__named_pipe(self):
        transcoder = ActualJp2Transcoder({})
        with transcoder._named_pipe() as pipe_path:
            assert stat.S_ISFIFO(os.stat(pipe_path).st_mode)
            assert pipe_path.endswith(".bmp")
        assert not os.path.exists(pipe_path)

    def test__get_closest_scale(self):
        req_w = 300
        req_h = 400
        full_w = 6000
        full_h = 8000
        scales = [1, 2, 4, 8, 16, 32, 64]
        meth = AbstractJp2Transcoder._get_closest_scale
        assert meth(req_w, req_h, full_w, full_h, scales) == 16

    def test__get_closest_scale_empty_returns_1(self):
        req_w = 300
        req_h = 400
        full_w = 6000
        full_h = 8000
        scales = []
        meth = AbstractJp2Transcoder._get_closest_scale
        assert meth(req_w, req_h, full_w, full_h, scales) == 1

    def test__scales_to_reduce_arg(self):
        req_w = 300
        req_h = 400
        full_w = 5999
        full_h = 7600
        scales = [1, 2, 4, 8, 16, 32, 64]
        meth = AbstractJp2Transcoder._scales_to_reduce_arg
        assert meth(req_w, req_h, full_w, full_h, scales) == "4"

    def test__scales_to_reduce_arg_no_scales_returns_0(self):
        req_w = 300
        req_h = 400
        full_w = 5999
        full_h = 7600
        scales = []
        meth = AbstractJp2Transcoder._scales_to_reduce_arg
        assert meth(req_w, req_h, full_w, full_h, scales) == "0"

    def test_reduce_arg_from_image_request_portrait(self):
        # Mock
        info = Mock(width=5000, height=6500, all_scales=[1, 2, 4, 8, 16, 32, 64])
        args = {
            "width": 250,  # can discard 4 (312px)
            "height": 400,  # can discard 4 (407px)
            "info": info,
        }
        image_request = Mock(**args)
        meth = AbstractJp2Transcoder.reduce_arg_from_image_request
        assert meth(image_request) == "4"

    def test_reduce_arg_from_image_request_landscape(self):
        # Mock
        info = Mock(width=7200, height=4128, all_scales=[1, 2, 4, 8, 16, 32, 64])
        args = {
            "width": 200,  # can discard 5 (225px)
            "height": 118,  # can discard 5 (129px)
            "info": info,
        }
        image_request = Mock(**args)
        meth = AbstractJp2Transcoder.reduce_arg_from_image_request
        assert meth(image_request) == "5"
