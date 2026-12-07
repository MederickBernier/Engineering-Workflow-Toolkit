"""Run the local CLI/core tests with a positive test-count requirement."""

from pathlib import Path
import sys
import unittest

suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent / "tests"))
if not suite.countTestCases():
    print("No core tests discovered", file=sys.stderr)
    raise SystemExit(2)
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
