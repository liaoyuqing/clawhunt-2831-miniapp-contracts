import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx
import pytest

from tools.contract_lib import serve


@pytest.fixture(scope="session")
def api_base_url():
    """整个测试会话共用一台上游；默认起本地接口桩，也可指向已部署的 S3-MINI。"""
    external = os.environ.get("MINI_API_BASE_URL", "").strip()
    if external:
        yield external.rstrip("/")
        return
    with serve() as base_url:
        yield base_url


@pytest.fixture(scope="session")
def api_client():
    with httpx.Client() as client:
        yield client