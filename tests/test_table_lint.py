from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from table_lint import check_html, check_markdown  # noqa: E402


GOOD = """## 一、示例

| 名称 | 收入 | 毛利率 |
|---|---|---:|
| 甲公司 | 10 亿元 | 12.5% |
| 乙公司 | 8 亿元 | 9.0% |
"""

BROKEN_SEP = """## 一、示例

| 名称 | 收入 | 毛利率 |
|---|---|
| 甲公司 | 10 亿元 | 12.5% |
"""

class TableLintTest(unittest.TestCase):
    def test_clean_table_has_no_issues(self) -> None:
        _, issues, blocks = check_markdown(GOOD, 160, 9, False)
        self.assertEqual(blocks, 1)
        self.assertEqual([i for i in issues if i.level == "E"], [])

    def test_column_mismatch_is_an_error(self) -> None:
        _, issues, _ = check_markdown(BROKEN_SEP, 160, 9, False)
        codes = [i.code for i in issues if i.level == "E"]
        self.assertIn("E1", codes)

    def test_fix_repairs_separator_and_keeps_alignment(self) -> None:
        fixed, issues, _ = check_markdown(BROKEN_SEP, 160, 9, True)
        sep = [line for line in fixed if line.startswith("|---")][0]
        self.assertEqual(sep.count("---"), 3)
        self.assertTrue(sep.rstrip("|").endswith("---:") or "---:" in sep)
        # 修复后不再报错
        _, again, _ = check_markdown("\n".join(fixed), 160, 9, False)
        self.assertEqual([i for i in again if i.level == "E"], [])

    def test_short_row_is_padded(self) -> None:
        text = GOOD.replace("| 乙公司 | 8 亿元 | 9.0% |", "| 乙公司 | 8 亿元 |")
        fixed, _, _ = check_markdown(text, 160, 9, True)
        row = [line for line in fixed if "乙公司" in line][0]
        self.assertEqual(row.count("|"), 4)
        _, again, _ = check_markdown("\n".join(fixed), 160, 9, False)
        self.assertEqual([i for i in again if i.level == "E"], [])

    def test_leaked_pipe_paragraph_in_html_is_flagged(self) -> None:
        html = "<p>| 名称 | 收入 | 毛利率 |</p><p>|---|---|---:|</p>"
        codes = [i.code for i in check_html(html) if i.level == "E"]
        self.assertIn("E4", codes)

    def test_rendered_table_is_not_flagged(self) -> None:
        html = (
            "<table><thead><tr><th>名称</th><th>收入</th></tr></thead>"
            "<tbody><tr><th scope=\"row\">甲公司</th><td>10 亿元</td></tr></tbody></table>"
        )
        self.assertEqual([i for i in check_html(html) if i.level == "E"], [])

    def test_cli_exit_code_and_fix_writeback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.md"
            path.write_text(BROKEN_SEP, encoding="utf-8")
            before = subprocess.run(
                [sys.executable, str(ROOT / "scripts/table_lint.py"), "check", "--report", str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(before.returncode, 1)
            after = subprocess.run(
                [sys.executable, str(ROOT / "scripts/table_lint.py"), "check", "--report", str(path), "--fix"],
                capture_output=True,
                text=True,
            )
            self.assertIn("已按安全规则改写", after.stdout)
            self.assertEqual(path.read_text(encoding="utf-8").count("---"), 3)


if __name__ == "__main__":
    unittest.main()
