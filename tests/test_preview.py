from pathlib import Path
import unittest
from scripts import check_catalog as c
from scripts import render_demo

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "themes" / "harbor-glass"


class DemoPreviewTests(unittest.TestCase):
    def test_preview_is_reproducible_valid_and_committed(self):
        theme = c.validate_theme((DEMO / "theme.monettheme").read_bytes())
        image = render_demo.render(theme)
        self.assertEqual(c.validate_png(image, byte_limit=c.MAX_PREVIEW_BYTES,
                                       side_limit=c.MAX_PREVIEW_SIDE,
                                       pixel_limit=c.MAX_PREVIEW_PIXELS), (864, 480))
        self.assertEqual(image, (DEMO / "preview.png").read_bytes())
        self.assertEqual(image, render_demo.render(theme))
