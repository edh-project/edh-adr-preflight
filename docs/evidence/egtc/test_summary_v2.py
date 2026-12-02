import unittest
import summary_v2 as s

class SummaryControls(unittest.TestCase):
    def test_pinned_visual_links(self):
        sha="a"*40
        body=s.compose(sha,"# EGTC Public Dashboard v2\n\nReference inventory: PASS.\n")
        for _,name,_ in s.PANELS:
            self.assertIn(f"https://raw.githubusercontent.com/{s.REPO}/{sha}/{s.DIR}/{name}",body)
            self.assertIn(f"https://github.com/{s.REPO}/blob/{sha}/{s.DIR}/{name}",body)
        self.assertIn("Reference inventory: PASS.",body)
        self.assertIn("identical for all readers",body)
        self.assertIn("corpus-comparison.md",body)
    def test_invalid_revision(self):
        with self.assertRaises(ValueError):
            s.compose("main","")
if __name__=="__main__": unittest.main()
