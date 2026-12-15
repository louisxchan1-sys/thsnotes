#!/usr/bin/env python3
"""由原有筆記（docs/）生成「概念分頁版」：保留全部原文，每個概念開新頁。

規則：
- 每個大節（h2）開新頁，但每章第一個 h2 與章名同頁
- 小節（h3）內容 >= H3_MIN_LINES 行才開新頁，否則跟隨上一概念
用法：python3 detailed/build.py
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

H3_MIN_LINES = 8
H2_INTRO_MIN = 5
ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "detailed"
SRC = HERE / "_src"


def section_lines(lines, start):
    """計算由 start（標題行）之後至下一個 h2／h3 之前的內容行數。"""
    n, in_fence = 0, False
    for line in lines[start + 1:]:
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            n += 1 if in_fence else 0
            if in_fence:
                n += 9  # 流程圖等區塊佔較多高度
            continue
        if in_fence:
            continue
        if re.match(r"^#{1,3} ", line):
            break
        if s and s != "---" and not s.startswith("|---") and not re.fullmatch(r"\|?(\s*:?-+:?\s*\|)+\s*", s):
            n += 1
    return n


def mark(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    out, h2_seen, report, in_fence = [], 0, [], False
    since_break = 0  # 自上一個開新頁的位置起累積的內容行數
    for i, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_fence = not in_fence
        s = line.strip()
        if not in_fence and line.startswith("## "):
            h2_seen += 1
            since_break = 0
            if h2_seen > 1:
                line += " { .newpage }"
                report.append("  ## " + line[3:].replace(" { .newpage }", ""))
        elif not in_fence and line.startswith("### "):
            n = section_lines(lines, i)
            # 大節標題後只有少量引言時，第一個小節不另開新頁，避免標題孤零零一頁
            if n >= H3_MIN_LINES and since_break >= H2_INTRO_MIN:
                since_break = 0
                line += " { .newpage }"
                report.append(f"  ### {line[4:].replace(' { .newpage }', '')}（{n} 行）")
        elif s and s != "---" and not in_fence:
            since_break += 1
        out.append(line)
    path.write_text("\n".join(out), encoding="utf-8")
    return report


def main():
    if SRC.exists():
        shutil.rmtree(SRC)
    shutil.copytree(ROOT / "docs", SRC)
    shutil.copy(HERE / "detailed.css", SRC / "detailed.css")
    shutil.copy(HERE / "detailed.js", SRC / "detailed.js")
    for md in sorted(SRC.glob("topic*/*.md")):
        rep = mark(md)
        print(f"{md.relative_to(SRC)}：另開新頁 {len(rep)} 處")
        for r in rep:
            print(r)
    r = subprocess.run(["mkdocs", "build", "-q", "--strict", "-f", str(HERE / "mkdocs-detailed.yml")],
                       capture_output=True, text=True)
    errs = [l for l in (r.stdout + r.stderr).splitlines()
            if l.strip() and not any(k in l for k in ("Material for MkDocs", "Zensical", "│", "NO_MKDOCS", "zensical", "Critical fixes"))]
    if r.returncode != 0:
        print("\n".join(errs))
        sys.exit(r.returncode)
    print("建置完成：detailed/_site/print_page/")


if __name__ == "__main__":
    main()
