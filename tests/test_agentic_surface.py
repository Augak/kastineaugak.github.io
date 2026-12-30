import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
class AgenticAndPerformanceSurfaceTests(unittest.TestCase):
    def test_search_is_a_labeled_webmcp_tool(self):
        page=(ROOT/"search"/"index.html").read_text(encoding="utf-8")
        self.assertIn('toolname="searchWebsite"',page)
        self.assertIn('tooldescription=',page)
        self.assertIn('toolautosubmit',page)
        self.assertIn('name="q"',page)
        self.assertIn('toolparamdescription=',page)
        self.assertNotIn('cse.google.com/cse.js',page)
    def test_media_hub_does_not_run_tailwind_cdn(self):
        page=(ROOT/"media-hub.html").read_text(encoding="utf-8")
        self.assertNotIn('cdn.tailwindcss.com',page)
        self.assertIn('media-hub.css',page)
        self.assertTrue((ROOT/"media-hub.css").is_file())
    def test_mixed_case_project_path_has_a_safe_canonical_redirect(self):
        page=(ROOT/"404.html").read_text(encoding="utf-8")
        self.assertIn("segment.toLowerCase() !== canonical",page)
        self.assertIn("kastineaugak.github.io",page)
        self.assertIn("location.search + location.hash",page)
if __name__ == "__main__": unittest.main()
