"""src.review_workbook: export of filled review workbooks (temporary copies only)."""

from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

from src import review_workbook as workbook
from src.analysis_v2 import read_decisions, sample_review


ORIGINAL = workbook.path(2, "xlsx")


def filled(directory, annotator, decide):
    """A filled temporary copy of the annotator-2 workbook; decide(index) -> (decision, reason, confidence)."""
    from openpyxl import load_workbook
    copy = Path(directory) / f"filled{annotator}.xlsx"
    shutil.copy(ORIGINAL, copy)
    book = load_workbook(copy)
    sheet = book["Review"]
    header = [c.value for c in sheet[1]]
    columns = {h: header.index(h) + 1 for h in workbook.INPUT_HEADERS}
    for index, row in enumerate(range(2, sheet.max_row + 1)):
        for header_name, value in zip(workbook.INPUT_HEADERS, decide(index)):
            sheet.cell(row=row, column=columns[header_name], value=value)
    book.save(copy)
    return copy


@unittest.skipUnless(ORIGINAL.is_file(), "review workbook not built")
class ExportTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        target = lambda annotator, suffix: Path(self.directory.name) / f"out{annotator}.{suffix}"
        self.patch = mock.patch.object(workbook, "path", target)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.directory.cleanup()

    def test_valid_workbooks_export_to_the_report_format(self):
        first = filled(self.directory.name, 1, lambda i: ("reject", "2: wrong gold", "sure") if i in (3, 7) else ("accept", None, "sure"))
        second = filled(self.directory.name, 2, lambda i: ("reject", "3: residual", "unsure") if i in (7, 9) else ("accept", "", "sure"))
        out1, out2 = workbook.export(1, first, log=lambda t: None), workbook.export(2, second, log=lambda t: None)
        decisions = read_decisions(out1)
        self.assertEqual(len(decisions), 95)
        self.assertEqual(sum(d == "rejected" for d in decisions.values()), 2)
        result = sample_review(out1, out2)
        self.assertEqual((result["items"], len(result["post_hoc_exclusions"])), (95, 3))

    def test_invalid_workbooks_are_refused(self):
        undecided = filled(self.directory.name, 1, lambda i: ("", None, "sure") if i == 0 else ("accept", None, "sure"))
        with self.assertRaisesRegex(ValueError, "decision"):
            workbook.export(1, undecided, log=lambda t: None)
        unreasoned = filled(self.directory.name, 1, lambda i: ("reject", None, "sure"))
        with self.assertRaisesRegex(ValueError, "needs a reason"):
            workbook.export(1, unreasoned, log=lambda t: None)
        bad_value = filled(self.directory.name, 1, lambda i: ("accept", None, "maybe"))
        with self.assertRaisesRegex(ValueError, "confidence"):
            workbook.export(1, bad_value, log=lambda t: None)

    def test_changed_ids_are_refused(self):
        from openpyxl import load_workbook
        copy = filled(self.directory.name, 1, lambda i: ("accept", None, "sure"))
        book = load_workbook(copy)
        book["Review"]["A2"] = "q-000000000000"
        book.save(copy)
        with self.assertRaisesRegex(ValueError, "ids differ"):
            workbook.export(1, copy, log=lambda t: None)

    def test_the_original_is_untouched(self):
        before = ORIGINAL.read_bytes()
        filled(self.directory.name, 2, lambda i: ("accept", None, "sure"))
        self.assertEqual(ORIGINAL.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
