import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch


MODULE_PATH = Path(__file__).parents[1] / "upload_org_chart.py"
SPEC = importlib.util.spec_from_file_location("upload_org_chart", MODULE_PATH)
upload = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(upload)


class FolderResolutionTests(unittest.TestCase):
    def test_blank_company_cannot_choose_a_folder(self):
        with self.assertRaisesRegex(SystemExit, "Company name is required"):
            upload.resolve_company_folder(object(), "  ")

    def test_unrelated_deal_notes_parent_fails_closed(self):
        deal_notes = [{"id": "doc-1", "name": "Apple Deal Notes", "parents": ["folder-1"]}]
        with patch.object(upload, "list_files", side_effect=[[], deal_notes, []]):
            with patch.object(upload, "get_file_metadata", return_value={"id": "folder-1", "name": "Shared Deals"}):
                with self.assertRaisesRegex(SystemExit, "verified company-specific"):
                    upload.resolve_company_folder(object(), "Apple")

    def test_fuzzy_folder_must_contain_full_company_name(self):
        fuzzy = [{"id": "wrong", "name": "Pineapple Research"}]
        with patch.object(upload, "list_files", side_effect=[[], [], fuzzy]):
            with self.assertRaisesRegex(SystemExit, "verified company-specific"):
                upload.resolve_company_folder(object(), "Apple")

    def test_company_specific_fuzzy_folder_still_resolves(self):
        fuzzy = [{"id": "right", "name": "Apple Research", "modifiedTime": "2026-01-01"}]
        with patch.object(upload, "list_files", side_effect=[[], [], fuzzy]):
            folder = upload.resolve_company_folder(object(), "Apple")
        self.assertEqual(folder["id"], "right")
        self.assertEqual(folder["resolution"]["strategy"], "contains_folder_name")


if __name__ == "__main__":
    unittest.main()
