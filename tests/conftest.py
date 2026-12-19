import cherrypy
from loris.compliance import Compliance
from loris.helpers.safe_lru_dict import SafeLruDict
from loris.info.jp2_extractor import Jp2Extractor
from loris.loris_app import cherrypy_app_conf
from loris.loris_app import LorisApp
from loris.requests.iiif_request import IIIFRequest
from os import path
import pytest
from tests.loris.handlers.base_handler_test import SOCKET_HOST
from tests.loris.handlers.base_handler_test import SOCKET_PORT
from tests.loris.transcoders.helpers import kakadu_available
from tests.loris.transcoders.helpers import openjpeg_available
from warnings import simplefilter
import yaml

HERE = path.abspath(path.dirname(__file__))
FIXTURES_DIR = path.join(HERE, "fixtures")
IMAGES_DIR = path.join(FIXTURES_DIR, "images")
COMPLIANCE_DIR = path.join(FIXTURES_DIR, "compliance")

LORIS_CONFIG_FILE = path.join(HERE, "../loris/config.yaml")
COLOR_JP2 = path.join(IMAGES_DIR, "color.jp2")
GRAY_JP2 = path.join(IMAGES_DIR, "gray.jp2")
COLOR_PROFILE_JP2 = path.join(IMAGES_DIR, "weird_color_profile.jp2")
PRECINCTS_JP2 = path.join(IMAGES_DIR, "precincts.jp2")
COLOR_JPG = path.join(IMAGES_DIR, "color.jpg")
COLOR_PNG = path.join(IMAGES_DIR, "color.png")
COLOR_TIF = path.join(IMAGES_DIR, "color.tif")
GRAY_JPG = path.join(IMAGES_DIR, "gray.jpg")
GRAY_PNG = path.join(IMAGES_DIR, "gray.png")
GRAY_TIF = path.join(IMAGES_DIR, "gray.tif")
REGION_TEST_JPG = path.join(IMAGES_DIR, "region_test.jpg")
REGION_TEST_JP2 = path.join(IMAGES_DIR, "region_test.jp2")
PILLOW_TRANSCODER_TESTS_PNG = path.join(IMAGES_DIR, "pillow_transcoder_tests.png")

simplefilter("ignore", ResourceWarning)

DECODER_SKIPS = {
    "openjpeg": (openjpeg_available, "opj_decompress not found on PATH"),
    "kakadu": (kakadu_available, "KDU_EXPAND is not set to a kdu_expand executable"),
}


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip tests marked for a decoder that is not installed."""
    skips = {
        name: pytest.mark.skip(reason=reason)
        for name, (available, reason) in DECODER_SKIPS.items()
        if not available()
    }
    for item in items:
        for name, skip in skips.items():
            if item.get_closest_marker(name) is not None:
                item.add_marker(skip)


def _load_yaml(path):
    with open(path, "r") as f:
        return yaml.safe_load(f)


@pytest.fixture(scope="session", autouse=True)
def app_server():
    """Test server for handler tests"""
    _configure_test_server()
    cherrypy.engine.start()
    cherrypy.engine.wait(cherrypy.engine.states.STARTED)
    yield
    cherrypy.engine.exit()
    cherrypy.engine.block()


def _configure_test_server():
    server_conf = {
        "server.socket_port": SOCKET_PORT,
        "server.socket_host": SOCKET_HOST,
    }
    cherrypy.config.update(server_conf)
    cherrypy.tree.mount(LorisApp(), "/", config=cherrypy_app_conf)


@pytest.fixture(scope="function")
def default_configs():
    # wish we didn't have to load this from disk every time, but it seems like
    # the only way to have it reset
    return _load_yaml(LORIS_CONFIG_FILE)


@pytest.fixture(scope="function")
def app_configs(default_configs):
    return default_configs["application"]


@pytest.fixture(scope="function")
def fixtures_dir(default_configs):
    return FIXTURES_DIR


@pytest.fixture(scope="session")
def tiled_jp2():
    return COLOR_JP2


@pytest.fixture(scope="session")
def gray_jp2():
    return GRAY_JP2


@pytest.fixture(scope="session")
def color_profile_jp2():
    return COLOR_PROFILE_JP2


@pytest.fixture(scope="session")
def precincts_jp2():
    return PRECINCTS_JP2


@pytest.fixture(scope="session")
def region_test_jp2():
    return REGION_TEST_JP2


@pytest.fixture(scope="session")
def color_jpg():
    return COLOR_JPG


@pytest.fixture(scope="session")
def region_test_jpg():
    return REGION_TEST_JPG


@pytest.fixture(scope="session")
def pillow_transcoder_test_png():
    return PILLOW_TRANSCODER_TESTS_PNG


@pytest.fixture(scope="session")
def color_png():
    return COLOR_PNG


@pytest.fixture(scope="session")
def color_tif():
    return COLOR_TIF


@pytest.fixture(scope="session")
def gray_jpg():
    return GRAY_JPG


@pytest.fixture(scope="session")
def gray_png():
    return GRAY_PNG


@pytest.fixture(scope="session")
def gray_tif():
    return GRAY_TIF


# JSON fixtures for features


@pytest.fixture(scope="session")
def level0_scales_enabled_yaml():
    pth = path.join(COMPLIANCE_DIR, "level0_scales_enabled.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def level1_exactly_yaml():
    pth = path.join(COMPLIANCE_DIR, "level1_exactly.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def everything_enabled_yaml():
    pth = path.join(COMPLIANCE_DIR, "everything_enabled.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def level0_plus_sizeByW_yaml():
    pth = path.join(COMPLIANCE_DIR, "level0_plus_sizeByW.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def level1_plus_sizeByConfinedWh_yaml():
    pth = path.join(COMPLIANCE_DIR, "level1_plus_sizeByConfinedWh.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def level2_plus_yaml():
    pth = path.join(COMPLIANCE_DIR, "level2_plus.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def everything_but_regionByPx_yaml():
    pth = path.join(COMPLIANCE_DIR, "everything_but_regionByPx.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def everything_but_sizeByConfinedWh_yaml():
    pth = path.join(COMPLIANCE_DIR, "everything_but_sizeByConfinedWh.yaml")
    return _load_yaml(pth)


@pytest.fixture(scope="session")
def level0_nothing_yaml():
    pth = path.join(COMPLIANCE_DIR, "level0.yaml")
    return _load_yaml(pth)


# Compliance Fixtures


@pytest.fixture()
def compliance_2(everything_enabled_yaml):
    return Compliance(everything_enabled_yaml)


@pytest.fixture()
def compliance_1(level1_exactly_yaml):
    return Compliance(level1_exactly_yaml)


@pytest.fixture()
def compliance_0(level0_nothing_yaml):
    return Compliance(level0_nothing_yaml)


# Sets up IIIFRequest as the application would have it.
@pytest.fixture(autouse=True, scope="function")
def set_up_iiif_request(app_configs, compliance_2):
    IIIFRequest.app_configs = app_configs
    IIIFRequest.extractors = {"jp2": Jp2Extractor(compliance_2, app_configs)}
    IIIFRequest.info_cache = SafeLruDict()
    IIIFRequest.compliance = compliance_2
