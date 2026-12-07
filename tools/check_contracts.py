"""一条命令跑完 12 个页面 / 14 个用例的契约校验，并生成运行报告。

用法：
    python -m tools.check_contracts                      # 内嵌起接口桩，跑全部页面
    python -m tools.check_contracts --base-url http://<host>:<port>
    python -m tools.check_contracts --report reports/run-report.md
"""

from __future__ import annotations

import argparse
import contextlib
import sys
from datetime import datetime, timezone
from importlib import metadata

import httpx

from tools.contract_lib import check_page, load_pages, required_paths, serve


def _version(package: str) -> str:
    try:
        return metadata.version(package)
    except metadata.PackageNotFoundError:
        return "未安装"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="对测试环境跑小程序消费方契约校验")
    parser.add_argument("--base-url", default=None, help="已运行的 /api/mini 服务地址；不传则内嵌起接口桩")
    parser.add_argument("--report", default=None, help="把运行报告写到该 Markdown 路径")
    args = parser.parse_args(argv)

    pages = load_pages()
    rows: list[tuple[str, str, str, int, int, list[str]]] = []
    failures = 0

    context = contextlib.nullcontext(args.base_url) if args.base_url else serve()
    with context as base_url, httpx.Client(timeout=10.0) as client:
        base_url = base_url.rstrip("/")
        print(f"目标服务: {base_url}")
        if args.base_url:
            probe_error = _probe(client, base_url)
            if probe_error:
                print(f"目标服务不可用: {probe_error}", file=sys.stderr)
                return 2
        print(f"{'页面':<10}{'接口':<58}{'用例':>4}  {'必需字段':>6}  结果")
        for page in pages:
            problems = check_page(client, base_url, page)
            failures += 1 if problems else 0
            fields = len(required_paths(page.contract))
            rows.append((page.name, page.key, page.endpoint, len(page.cases), fields, problems))
            status = "PASS" if not problems else "FAIL"
            print(f"{page.name:<10}{page.endpoint:<58}{len(page.cases):>4}  {fields:>6}  {status}")
            for problem in problems:
                print(f"    ! {problem}")

    total_cases = sum(row[3] for row in rows)
    total_fields = sum(row[4] for row in rows)
    summary = f"页面 {len(rows)} 个 / 用例 {total_cases} 个 / 契约必需字段路径 {total_fields} 条 / 失败页面 {failures} 个"
    print()
    print(summary)
    print("结论: " + ("全部通过" if failures == 0 else "存在失败页面，契约与实现不一致"))

    if args.report:
        write_report(args.report, rows, summary, base_url, args.base_url)
        print(f"运行报告: {args.report}")

    return 0 if failures == 0 else 1


def _probe(client: httpx.Client, base_url: str) -> str | None:
    try:
        response = client.get(base_url + "/healthz")
        response.raise_for_status()
    except Exception as error:  # noqa: BLE001 - 探活失败原因原样展示
        return f"{type(error).__name__}: {error}"
    return None


def write_report(path: str, rows, summary: str, base_url: str, external: str | None) -> None:
    from pathlib import Path

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# 契约校验运行报告",
        "",
        f"- 生成时间：{now}",
        f"- 目标服务：`{base_url}`（未指定 --base-url 时为内嵌接口桩）",
        "- 运行命令：`python -m tools.check_contracts"
        + (" --base-url " + external if external else "")
        + " --report reports/run-report.md`",
        f"- 运行环境：Python {sys.version.split()[0]} / jsonschema {_version('jsonschema')} / "
        f"httpx {_version('httpx')} / fastapi {_version('fastapi')}",
        "",
        "| 页面 | 接口 | 用例数 | 契约必需字段路径 | 结果 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, key, endpoint, case_count, fields, problems in rows:
        status = "PASS" if not problems else "FAIL"
        lines.append(f"| {name}（{key}） | `{endpoint}` | {case_count} | {fields} | {status} |")
    lines.extend(["", f"**{summary}**", ""])
    if any(row[5] for row in rows):
        lines.append("## 失败详情")
        lines.append("")
        for name, key, endpoint, _, _, problems in rows:
            for problem in problems:
                lines.append(f"- 页面「{name}」（{key}）`{endpoint}`: {problem}")
        lines.append("")
    lines.append("说明：契约校验的是测试环境真实响应，不是对固定样例的断言；接口地址换成真实 S3-MINI 服务即可复用。")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())