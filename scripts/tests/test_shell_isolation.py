"""Keep ordinary-device UI identical to the explicitly pinned upstream release."""
import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
# Upstream jxxghp/MoviePilot-App 7e2577fd5d6498421c76197980e9ef8a47fcb4c3.
# Update these only when intentionally upgrading the original UI from upstream.
UPSTREAM_HASHES = {
    "ShellController.swift": "511141ab8eb73a3ed5a1caaa4a37e61537258e158d16b2aca2610895c6730307",
    "BottomNavigationView.swift": "b6b83613f6f09655f2a35152b6abadc682430cf5986a05751e5a275e867b3a76",
}


class OriginalShellIsolationTests(unittest.TestCase):
    def test_original_navigation_matches_upstream(self):
        for name, expected in UPSTREAM_HASHES.items():
            with self.subTest(file=name):
                actual = hashlib.sha256((ROOT / "ios" / "MoviePilot" / name).read_bytes()).hexdigest()
                self.assertEqual(actual, expected, "Make Duo-only changes in ios/MoviePilot/Duo instead.")
