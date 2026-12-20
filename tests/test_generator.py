from pathlib import Path
import subprocess
import tempfile
import unittest

import cv2
import numpy as np

from cmdpxl.generator import generate


class TestGenerator(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.script = Path(folder.name) / 'test source.py'
        self.result = self.script.with_name('new image.png')

    def test_generate(self):
        cv2.imwrite(str(self.result), np.full((100, 200, 3), (3, 2, 1), np.uint8))
        self.script.write_text('print(%r)' % str(self.result))
        image = generate(self.script)
        self.assertEqual(image.shape, (16, 32, 3))
        self.assertEqual(image[0, 0].tolist(), [1, 2, 3])

    def test_cancel(self):
        self.script.write_text('')
        self.assertIsNone(generate(self.script))

    def test_failure(self):
        self.script.write_text('raise SystemExit(1)')
        with self.assertRaises(subprocess.CalledProcessError):
            generate(self.script)

    def test_invalid_result(self):
        self.result.write_bytes(b'broken')
        for name in ['relative.png', str(self.result),
                     str(self.result.parent.parent / 'outside.png')]:
            self.script.write_text('print(%r)' % name)
            with self.assertRaises((OSError, ValueError)):
                generate(self.script)
