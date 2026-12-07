"""小程序字段使用点 × 契约必需字段的一一比对，并生成页面/字段对照表。

扫描约定（见 docs/contract-conventions.md）：小程序页面把响应数据绑定到 `res.data` 后，
统一用 `const d = res.data` 读取对象字段、用 `<数组>.map((item) => ...)` 读取列表项字段。
扫描器据此还原 `venue.name`、`items[].signup_state` 这类路径，再与契约 required 展开集合求差集。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from tools.contract_lib import ROOT, Page, load_pages, node_at, required_paths

MATRIX_PATH = ROOT / "docs" / "field-usage-matrix.md"
ENUMS_PATH = ROOT / "miniapp" / "src" / "constants" / "enums.ts"

MAP_CALL = re.compile(
    r"((?:[A-Za-z_$][\w$]*\.)*[A-Za-z_$][\w$]*)\.map\(\(\s*([A-Za-z_$][\w$]*)\s*\)\s*=>"
)
FIELD = re.compile(r"\b([A-Za-z_$][\w$]*)\.([a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)?)")
ENUM_USE = re.compile(
    r"\b([A-Z][A-Z0-9_]*_TEXT)\[([A-Za-z_$][\w$]*)\.([a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)?)\]"
)
ENUM_MAP_BLOCK = re.compile(r"export const ([A-Z][A-Z0-9_]*_TEXT)[^=]*=\s*\{(.*?)\n\};", re.S)
ENUM_MAP_KEY = re.compile(r"^\s*([a-z][a-z0-9_]*)\s*:", re.M)


@dataclass
class Usage:
    path: str
    file: Path
    line: int


@dataclass
class ScanResult:
    uses: dict[str, Usage] = field(default_factory=dict)
    enum_maps: dict[tuple[str, str], Usage] = field(default_factory=dict)


@dataclass
class PageReport:
    page: Page
    declared: list[str]
    uses: dict[str, Usage]
    enum_maps: dict[tuple[str, str], Usage]
    missing_in_code: list[str]
    undeclared_in_contract: list[str]
    unknown_paths: list[str]
    enum_problems: list[str]

    @property
    def ok(self) -> bool:
        return not (self.missing_in_code or self.undeclared_in_contract or self.unknown_paths or self.enum_problems)


def _join(base: str, field_name: str) -> str:
    return f"{base}.{field_name}" if base else field_name


def _resolve(receiver: str, aliases: dict[str, str]) -> str | None:
    head, *rest = receiver.split(".")
    if head not in aliases:
        return None
    path = aliases[head]
    for segment in rest:
        path = _join(path, segment)
    return path


def _match_paren(text: str, open_index: int) -> int:
    depth = 0
    for index in range(open_index, len(text)):
        char = text[index]
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index
    raise ValueError("括号不配对，无法解析 map 回调")


def _record(target: dict[str, Usage], path: str, file: Path, line: int) -> None:
    if path and path not in target:
        target[path] = Usage(path=path, file=file, line=line)


def _with_ancestors(path: str) -> list[str]:
    parts = path.split(".")
    paths = []
    for index in range(1, len(parts) + 1):
        candidate = ".".join(parts[:index])
        if candidate.endswith("[]"):
            continue
        paths.append(candidate)
    return paths


def _scan_text(
    text: str,
    file: Path,
    aliases: dict[str, str],
    result: ScanResult,
    line_offset: int = 0,
) -> None:
    spans: list[tuple[int, int]] = []
    for match in MAP_CALL.finditer(text):
        receiver, alias = match.group(1), match.group(2)
        resolved = _resolve(receiver, aliases)
        if resolved is None:
            continue
        open_index = text.index("(", match.start())
        close_index = _match_paren(text, open_index)
        line = line_offset + text.count("\n", 0, match.start()) + 1
        for path in _with_ancestors(resolved):
            _record(result.uses, path, file, line)
        child_aliases = dict(aliases)
        child_aliases[alias] = resolved + "[]"
        _scan_text(
            text[match.end() : close_index],
            file,
            child_aliases,
            result,
            line_offset + text.count("\n", 0, match.end()),
        )
        spans.append((match.start(), close_index + 1))

    chars = list(text)
    for start, end in spans:
        for index in range(start, end):
            if chars[index] != "\n":
                chars[index] = " "
    stripped = "".join(chars)

    for match in FIELD.finditer(stripped):
        alias, field_name = match.group(1), match.group(2)
        if alias not in aliases:
            continue
        path = _join(aliases[alias], field_name)
        line = line_offset + stripped.count("\n", 0, match.start()) + 1
        for item in _with_ancestors(path):
            _record(result.uses, item, file, line)

    for match in ENUM_USE.finditer(stripped):
        map_name, alias, field_name = match.group(1), match.group(2), match.group(3)
        if alias not in aliases:
            continue
        path = _join(aliases[alias], field_name)
        line = line_offset + stripped.count("\n", 0, match.start()) + 1
        _record(result.enum_maps, (map_name, path), file, line)


def scan_page(page: Page) -> ScanResult:
    text = page.miniapp_path.read_text(encoding="utf-8")
    result = ScanResult()
    _scan_text(text, page.miniapp_path, {"d": ""}, result)
    return result


def parse_enum_maps() -> dict[str, list[str]]:
    """从 miniapp/src/constants/enums.ts 读出每个展示映射表覆盖的枚举键。"""
    text = ENUMS_PATH.read_text(encoding="utf-8")
    maps: dict[str, list[str]] = {}
    for block in ENUM_MAP_BLOCK.finditer(text):
        maps[block.group(1)] = ENUM_MAP_KEY.findall(block.group(2))
    return maps


def build_page_report(page: Page, enum_maps: dict[str, list[str]]) -> PageReport:
    scan = scan_page(page)
    declared = required_paths(page.contract)
    declared_set = set(declared)
    used_set = set(scan.uses)

    unknown = []
    for path in sorted(used_set):
        if node_at(page.contract, path) is None:
            unknown.append(path)

    enum_problems = []
    for (map_name, path), usage in sorted(scan.enum_maps.items()):
        node = node_at(page.contract, path)
        if not isinstance(node, dict) or "enum" not in node:
            enum_problems.append(
                f"{usage.file.name}:{usage.line} 用 {map_name} 映射字段 {path}，但契约未给该字段 enum"
            )
            continue
        contract_values = [value for value in node["enum"] if isinstance(value, str)]
        client_values = enum_maps.get(map_name)
        if client_values is None:
            enum_problems.append(f"{usage.file.name}:{usage.line} 引用了未定义的枚举表 {map_name}")
            continue
        if sorted(contract_values) != sorted(client_values):
            only_contract = sorted(set(contract_values) - set(client_values))
            only_client = sorted(set(client_values) - set(contract_values))
            enum_problems.append(
                f"字段 {path} 的枚举不一致：契约独有 {only_contract}，小程序 {map_name} 独有 {only_client}"
            )

    return PageReport(
        page=page,
        declared=declared,
        uses=scan.uses,
        enum_maps=scan.enum_maps,
        missing_in_code=sorted(declared_set - used_set),
        undeclared_in_contract=sorted(used_set - declared_set),
        unknown_paths=unknown,
        enum_problems=enum_problems,
    )


def build_report() -> list[PageReport]:
    pages = load_pages()
    enum_maps = parse_enum_maps()
    return [build_page_report(page, enum_maps) for page in pages]


def _relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def render_matrix(reports: list[PageReport]) -> str:
    lines = [
        "# 页面 × 字段对照表（自动生成）",
        "",
        "由 `python -m tools.usage_matrix` 生成；不要手改。左边是契约 `required` 展开后的路径，",
        "右边是小程序页面里真正读取该字段的位置（文件:行）。两边必须完全相等：",
        "",
        "- 契约声明为必需、小程序却没读 → 契约过度约束；",
        "- 小程序读了、契约却没声明必需 → 契约漏声明。",
        "",
        "| 页面 | 契约文件 | 接口 | 必需字段数 | 用例数 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for report in reports:
        page = report.page
        lines.append(
            f"| {page.name}（{page.key}） | contracts/mini/{page.contract_path.name} | "
            f"`{page.endpoint}` | {len(report.declared)} | {len(page.cases)} |"
        )
    lines.append("")

    for report in reports:
        page = report.page
        lines.extend(
            [
                f"## {page.name}（{page.key}）",
                "",
                f"- 契约：`contracts/mini/{page.contract_path.name}`",
                f"- 接口：`{page.endpoint}`",
                f"- 小程序页面：`{_relative(page.miniapp_path)}`",
                "",
                "| 必需字段路径 | 小程序使用点 | 枚举 |",
                "| --- | --- | --- |",
            ]
        )
        for path in report.declared:
            usage = report.uses.get(path)
            location = f"`{_relative(usage.file)}:{usage.line}`" if usage else "**缺失**"
            node = node_at(page.contract, path) or {}
            enum = ", ".join(str(value) for value in node.get("enum", [])) if node.get("enum") else "—"
            lines.append(f"| `{path}` | {location} | {enum} |")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="校验契约必需字段与小程序使用点是否一一对应")
    parser.add_argument("--check", action="store_true", help="只检查不写文件；不一致时退出码 1")
    parser.add_argument("--write", action="store_true", help="重新生成 docs/field-usage-matrix.md")
    args = parser.parse_args(argv)

    reports = build_report()
    problems = []
    for report in reports:
        if report.missing_in_code:
            problems.append(f"页面「{report.page.name}」契约必需但小程序未使用: {report.missing_in_code}")
        if report.undeclared_in_contract:
            problems.append(f"页面「{report.page.name}」小程序使用了但契约未声明必需: {report.undeclared_in_contract}")
        if report.unknown_paths:
            problems.append(f"页面「{report.page.name}」使用了契约里不存在的字段: {report.unknown_paths}")
        problems.extend(f"页面「{report.page.name}」{message}" for message in report.enum_problems)

    total_fields = sum(len(report.declared) for report in reports)
    print(f"页面数: {len(reports)}，契约必需字段路径: {total_fields}，不一致项: {len(problems)}")
    for problem in problems:
        print(f"  - {problem}")

    if args.write or not args.check:
        MATRIX_PATH.parent.mkdir(parents=True, exist_ok=True)
        MATRIX_PATH.write_text(render_matrix(reports), encoding="utf-8")
        print(f"已写入 {_relative(MATRIX_PATH)}")

    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
