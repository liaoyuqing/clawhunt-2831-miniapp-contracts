"""契约加载、必需字段展开、HTTP 校验与内嵌服务启动。

只依赖 jsonschema / httpx / uvicorn，测试与 CLI 共用这一份逻辑，避免两套判定标准。
"""

from __future__ import annotations

import json
import socket
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

import httpx
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_DIR = ROOT / "contracts" / "mini"
REGISTRY_PATH = CONTRACT_DIR / "_registry.json"


@dataclass(frozen=True)
class Page:
    key: str
    name: str
    contract_path: Path
    miniapp_path: Path
    contract: dict[str, Any]

    @property
    def api(self) -> dict[str, Any]:
        return self.contract["x-api"]

    @property
    def cases(self) -> list[dict[str, Any]]:
        return self.contract["x-cases"]

    @property
    def endpoint(self) -> str:
        return f"{self.api['method']} {self.api['path']}"


def load_pages() -> list[Page]:
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    pages: list[Page] = []
    for entry in registry["pages"]:
        path = CONTRACT_DIR / entry["contract"]
        contract = json.loads(path.read_text(encoding="utf-8"))
        pages.append(
            Page(
                key=entry["key"],
                name=entry["name"],
                contract_path=path,
                miniapp_path=ROOT / entry["miniapp"],
                contract=contract,
            )
        )
    return pages


def required_paths(schema: dict[str, Any], prefix: str = "") -> list[str]:
    """把 required 递归展开成 `venue.name` / `items[].signup_state` 形式的路径列表。"""
    paths: list[str] = []
    for name in schema.get("required", []):
        path = f"{prefix}{name}"
        paths.append(path)
        prop = (schema.get("properties") or {}).get(name, {})
        paths.extend(_child_paths(prop, path))
    return paths


def _child_paths(prop: dict[str, Any], path: str) -> list[str]:
    if not isinstance(prop, dict):
        return []
    paths: list[str] = []
    if prop.get("type") == "object" or "properties" in prop:
        paths.extend(required_paths(prop, path + "."))
    if prop.get("type") == "array" and isinstance(prop.get("items"), dict):
        paths.extend(required_paths(prop["items"], path + "[]."))
    return paths


def node_at(schema: dict[str, Any], path: str) -> dict[str, Any] | None:
    """按展开前的路径取 schema 节点（数组段用 name[] 表示）。"""
    node: Any = schema
    for segment in path.split("."):
        if not isinstance(node, dict):
            return None
        if segment.endswith("[]"):
            name = segment[:-2]
            if name:
                node = (node.get("properties") or {}).get(name)
                if not isinstance(node, dict):
                    return None
            node = node.get("items")
        else:
            node = (node.get("properties") or {}).get(segment)
        if not isinstance(node, dict):
            return None
    return node


def validate_payload(contract: dict[str, Any], payload: Any) -> list[str]:
    validator = Draft202012Validator(contract, format_checker=FormatChecker())
    problems = []
    for error in sorted(validator.iter_errors(payload), key=lambda e: list(e.path)):
        location = "/".join(str(part) for part in error.path) or "<root>"
        problems.append(f"字段 {location}: {error.message}")
    return problems


def build_url(api: dict[str, Any], case: dict[str, Any], base_url: str) -> str:
    path = api["path"]
    for name, value in (case.get("path_params") or {}).items():
        path = path.replace("{" + name + "}", str(value))
    return base_url.rstrip("/") + path


def request_case(
    client: httpx.Client,
    base_url: str,
    page: Page,
    case: dict[str, Any],
) -> httpx.Response:
    return client.request(
        page.api["method"],
        build_url(page.api, case, base_url),
        params=case.get("query") or {},
        timeout=10.0,
    )


def check_page(client: httpx.Client, base_url: str, page: Page) -> list[str]:
    """逐用例请求接口并用 jsonschema 校验响应；返回人类可读的问题列表（空表示通过）。"""
    problems: list[str] = []
    for case in page.cases:
        response = request_case(client, base_url, page, case)
        url = build_url(page.api, case, base_url)
        if response.status_code != 200:
            problems.append(
                f"用例 {case['id']} 请求 {page.endpoint}（{url}）返回 HTTP {response.status_code}: "
                f"{response.text[:200]}"
            )
            continue
        try:
            payload = response.json()
        except ValueError:
            problems.append(f"用例 {case['id']} 响应不是 JSON: {response.text[:200]}")
            continue
        for message in validate_payload(page.contract, payload):
            problems.append(f"用例 {case['id']} 响应 {url} 违反契约: {message}")
    return problems


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@contextmanager
def serve(host: str = "127.0.0.1", timeout: float = 30.0) -> Iterator[str]:
    """在后台线程起 uvicorn，返回 base_url；退出时优雅关闭。"""
    import uvicorn

    from backend.main import app

    port = free_port()
    config = uvicorn.Config(app, host=host, port=port, log_level="warning", access_log=False)
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, name="mini-api-stub", daemon=True)
    thread.start()

    base_url = f"http://{host}:{port}"
    deadline = time.time() + timeout
    last_error: Exception | None = None
    while time.time() < deadline:
        if not thread.is_alive():
            raise RuntimeError("接口桩进程提前退出")
        try:
            response = httpx.get(base_url + "/healthz", timeout=1.0)
            if response.status_code == 200:
                break
        except Exception as exc:  # 服务尚未 listen
            last_error = exc
        time.sleep(0.05)
    else:
        raise RuntimeError(f"接口桩在 {timeout}s 内未就绪: {last_error}")

    try:
        yield base_url
    finally:
        server.should_exit = True
        thread.join(timeout=10)
