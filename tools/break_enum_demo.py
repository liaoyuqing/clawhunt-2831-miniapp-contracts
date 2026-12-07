"""AC2 演示：后端删掉 signup_state 的一个枚举值，契约用例必须变红并指出受影响页面。

做法是复制一份仓库到临时目录（不污染工作区），在副本的 backend/enums.py 里删掉指定枚举，
先跑基线再跑删值后的用例，对比两次结果。
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENUMS_FILE = Path("backend") / "enums.py"
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "*.pyc", "reports")

CORE_AFFECTED = ("活动详情", "报名结果", "我的报名")


def _run_pytest(cwd: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    env["PYTHONWARNINGS"] = "ignore"
    return subprocess.run(
        [
            sys.executable, "-m", "pytest", "-q", "--tb=short",
            "-p", "no:cacheprovider", "-p", "no:warnings",
        ],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=300,
    )


def _counts(output: str) -> tuple[int, int]:
    failed = re.search(r"(\d+) failed", output)
    passed = re.search(r"(\d+) passed", output)
    return (int(failed.group(1)) if failed else 0, int(passed.group(1)) if passed else 0)


def _affected_pages(output: str) -> list[str]:
    pages: list[str] = []
    for name in re.findall(r"页面「([^」]+)」", output):
        if name not in pages:
            pages.append(name)
    return pages


def _drop_enum(enum_file: Path, value: str) -> str:
    lines = enum_file.read_text(encoding="utf-8").splitlines()
    kept, removed = [], []
    pattern = re.compile(r'^\s*\d+:\s*\("' + re.escape(value) + r'",')
    for line in lines:
        if pattern.match(line):
            removed.append(line.strip())
        else:
            kept.append(line)
    if not removed:
        raise SystemExit(f"未在 {enum_file} 找到枚举值 {value}")
    enum_file.write_text("\n".join(kept) + "\n", encoding="utf-8")
    return removed[0]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="演示删除后端 signup_state 枚举值后哪些页面变红")
    parser.add_argument("--value", default="waitlisted", help="要删除的枚举值，默认 waitlisted")
    parser.add_argument("--out", default=None, help="把演示过程写成 Markdown 证据文件")
    parser.add_argument("--keep", action="store_true", help="保留临时副本便于排查")
    args = parser.parse_args(argv)

    workdir = Path(tempfile.mkdtemp(prefix="mini-contract-break-"))
    copy = workdir / "repo"
    shutil.copytree(ROOT, copy, ignore=IGNORE, dirs_exist_ok=True)

    print(f"临时副本: <临时目录>/{copy.name}（演示结束自动删除）")
    print(f"== 步骤 1/3 基线（未改动）==")
    baseline = _run_pytest(copy)
    base_failed, base_passed = _counts(baseline.stdout + baseline.stderr)
    print(f"基线结果: {base_passed} passed, {base_failed} failed, 退出码 {baseline.returncode}")
    if baseline.returncode != 0:
        print(baseline.stdout[-4000:])
        print("基线就不绿，先修基线再演示", file=sys.stderr)
        return 2

    removed = _drop_enum(copy / ENUMS_FILE, args.value)
    print()
    print(f"== 步骤 2/3 从副本的 {ENUMS_FILE.as_posix()} 删除枚举值 ==")
    print(f"移除: {removed}")

    print()
    print(f"== 步骤 3/3 复跑（删除 {args.value} 之后）==")
    broken = _run_pytest(copy)
    output = broken.stdout + broken.stderr
    failed, passed = _counts(output)
    pages = _affected_pages(output)
    print(f"复跑结果: {passed} passed, {failed} failed, 退出码 {broken.returncode}")
    print(f"受影响页面（{len(pages)}）: {'、'.join(pages) if pages else '<未识别>'}")
    print()
    print(output.strip())

    missing = [name for name in CORE_AFFECTED if name not in pages]
    ok = broken.returncode != 0 and failed > 0 and not missing

    if args.out:
        report = [
            "# 枚举删除演示（AC2 证据）",
            "",
            f"- 演示命令：`python -m tools.break_enum_demo --value {args.value} --out {args.out}`",
            f"- 基线：{base_passed} passed / {base_failed} failed（退出码 {baseline.returncode}）",
            f"- 删除的枚举：`{removed}`（backend/enums.py，在临时副本中删除，工作区不受影响）",
            f"- 删值后：{passed} passed / {failed} failed（退出码 {broken.returncode}）",
            f"- 受影响页面：{'、'.join(pages) if pages else '<未识别>'}",
            "",
            "## 断言",
            "",
            f"- 删除 `{args.value}` 后用例必须变红：{'是' if broken.returncode != 0 else '否'}",
            f"- 失败信息必须点名页面：{'是' if pages else '否'}",
            f"- 核心页面（{'、'.join(CORE_AFFECTED)}）全部被点名：{'是' if not missing else '否，缺 ' + '、'.join(missing)}",
            "",
            "## 复跑原始输出（节选）",
            "",
            "```",
            output.strip()[-6000:],
            "```",
            "",
        ]
        Path(args.out).write_text("\n".join(report) + "\n", encoding="utf-8")
        print(f"\n演示证据: {args.out}")

    if not args.keep:
        shutil.rmtree(workdir, ignore_errors=True)

    if not ok:
        print("演示未达到预期：删值后没有点名全部核心页面", file=sys.stderr)
        return 1
    print("演示通过：删枚举 → 用例变红 → 失败信息点名受影响页面")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())