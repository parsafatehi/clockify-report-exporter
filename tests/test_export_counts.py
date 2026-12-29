"""Run with python -m unittest discover -s tests -v after installing Playwright."""

import csv
import json
import os
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright


APP = Path(__file__).resolve().parents[1] / "Clockify_Exporter.html"


def report(rows, count):
    return {
        "totals": [{"entriesCount": count, "totalTime": rows * 60}],
        "timeentries": [
            {"_id": f"item-{n}", "timeInterval": {"duration": 60}}
            for n in range(rows)
        ],
    }


class ExportCounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = getattr(pw, os.getenv("TEST_BROWSER", "chromium")).launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page(offline=True)
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(3000)
        self.page.goto(APP.as_uri())
        self.notice = self.page.locator("#countNotice")
        self.accept = self.page.locator("#allowPartial")

    def apply(self, data):
        self.page.fill("#jsonInput", json.dumps(data))
        self.page.click("#convertBtn")
        self.assertEqual(self.page.inner_text("#rowCount"), str(len(data["timeentries"])))

    def check_buttons(self, enabled):
        for button in ("#downloadCsvBtn", "#downloadExcelBtn"):
            self.assertEqual(self.page.is_enabled(button), enabled, button)

    def check_downloads(self, size):
        ids = [f"item-{i}" for i in range(size)]
        for button in ("#downloadCsvBtn", "#downloadExcelBtn"):
            with self.page.expect_download() as download:
                self.page.click(button)
            path = download.value.path()
            if button == "#downloadCsvBtn":
                with path.open(encoding="utf-8-sig", newline="") as file:
                    rows = list(csv.reader(file))[1:]
                actual = [row[0] for row in rows]
            else:
                # The Excel export is an HTML table with an .xls extension.
                actual = self.page.evaluate("""html => Array.from(
                    new DOMParser().parseFromString(html, 'text/html')
                        .querySelectorAll('tr td:first-child'), cell => cell.textContent
                )""", path.read_text(encoding="utf-8-sig"))
            self.assertEqual(actual, ids, button)

    def test_sample_summary_matches_rows(self):
        sample = json.loads(self.page.input_value("#jsonInput"))
        totals, rows = sample["totals"][0], sample["timeentries"]
        self.assertEqual(totals["entriesCount"], len(rows))
        self.assertEqual(totals["totalTime"], sum(r["timeInterval"]["duration"] for r in rows))
        self.assertEqual(totals["totalBillableTime"], sum(
            r["timeInterval"]["duration"] for r in rows if r["billable"]))
        self.assertFalse(self.notice.is_visible())
        self.check_buttons(True)

    def test_original_sample_mismatch(self):
        self.apply(report(2, 64))
        self.check_buttons(False)
        self.assertIn("2 of 64", self.notice.inner_text())

    def test_partial_page_requires_consent_for_both_files(self):
        self.apply(report(500, 501))
        self.check_buttons(False)
        self.assertIn("500 of 501", self.notice.inner_text())
        self.accept.check()
        self.check_downloads(500)
        self.assertTrue(self.notice.is_visible())
        self.accept.uncheck()
        self.check_buttons(False)

    def test_preview_limit_does_not_truncate_complete_export(self):
        self.apply(report(500, 500))
        self.assertFalse(self.notice.is_visible())
        self.check_downloads(500)

    def test_consent_resets_on_reapply_clear_and_sample(self):
        partial = report(2, "64")
        self.apply(partial)
        self.check_buttons(False)
        self.accept.check()
        self.apply(partial)
        self.check_buttons(False)
        self.page.click("#clearBtn")
        self.assertFalse(self.notice.is_visible())
        self.check_buttons(False)
        self.apply(partial)
        self.page.click("#sampleBtn")
        self.assertFalse(self.notice.is_visible())
        self.check_buttons(True)

    def test_complete_report_after_partial(self):
        self.apply(report(2, 3))
        self.apply(report(3, 3))
        self.assertFalse(self.notice.is_visible())
        self.check_downloads(3)

    def test_more_rows_than_declared(self):
        self.apply(report(3, 2))
        self.check_buttons(False)
        self.assertIn("3", self.notice.inner_text())
        self.assertIn("2", self.notice.inner_text())

    def test_no_rows_cannot_be_exported(self):
        self.apply(report(0, 4))
        self.check_buttons(False)
        self.assertFalse(self.accept.is_visible())
        self.apply(report(0, 0))
        self.check_buttons(False)
        self.assertFalse(self.notice.is_visible())

    def test_no_reliable_count_keeps_exports_available(self):
        data = report(2, 2)
        for totals in ([], [{}], [{"entriesCount": None}], [{"entriesCount": "2x"}],
                       [{"entriesCount": 2}, {"entriesCount": 2}]):
            with self.subTest(totals=totals):
                data["totals"] = totals
                self.apply(data)
                self.assertTrue(self.notice.is_visible())
                self.assertFalse(self.accept.is_visible())
                self.check_buttons(True)
