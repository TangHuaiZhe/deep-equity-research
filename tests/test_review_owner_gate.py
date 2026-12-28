from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReviewOwnerGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.index = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
        self.archive_js = (ROOT / "site" / "assets" / "review-archive.js").read_text(encoding="utf-8")
        self.auth_js = (ROOT / "site" / "assets" / "review-auth.js").read_text(encoding="utf-8")
        self.css = (ROOT / "site" / "styles.css").read_text(encoding="utf-8")

    def test_personal_filter_rows_start_hidden(self) -> None:
        self.assertIn('<div class="filter-bar__row" id="review-filter-row" hidden>', self.index)
        self.assertIn('<div class="filter-bar__row" id="verdict-filter-row" hidden>', self.index)
        self.assertIn('<form class="filter-bar__row review-auth-row" id="review-auth-row" hidden>', self.index)
        self.assertIn(".filter-bar__row[hidden] { display: none; }", self.css)

    def test_auth_module_loads_before_archive_script(self) -> None:
        auth_pos = self.index.index('<script src="assets/review-auth.js')
        archive_pos = self.index.index('<script src="assets/review-archive.js')
        self.assertLess(auth_pos, archive_pos)
        self.assertIn("DERReviewAuth", self.auth_js)
        self.assertIn("https://api.github.com/user", self.auth_js)
        self.assertIn("TangHuaiZhe", self.auth_js)

    def test_reviews_fetch_happens_only_after_owner_verification(self) -> None:
        # 数据请求函数本身只允许出现一次；启动路径必须先 verifyToken，再 fetchReviews。
        self.assertEqual(self.archive_js.count("fetch(DATA_URL"), 1)
        verify_pos = self.archive_js.index("auth.verifyToken(token)")
        fetch_pos = self.archive_js.index("return fetchReviews()", verify_pos)
        self.assertLess(verify_pos, fetch_pos)

        # 无 token 且没有显式 owner 入口时，不显示解锁框，也不发起复盘请求。
        boot_pos = self.archive_js.index("function boot") if "function boot" in self.archive_js else self.archive_js.index("var savedToken")
        boot = self.archive_js[boot_pos:]
        self.assertIn("var savedToken = auth.getToken();", boot)
        self.assertIn("else if (ownerEntryRequested())", boot)
        self.assertIn("if (reviewRow) reviewRow.hidden = true;", boot)

    def test_node_auth_unit_tests(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("当前环境未安装 Node，跳过 review-auth.js 单元测试")

        result = subprocess.run(
            [node, "--test", str(ROOT / "tests" / "js" / "review-auth.test.js")],
            text=True,
            capture_output=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
