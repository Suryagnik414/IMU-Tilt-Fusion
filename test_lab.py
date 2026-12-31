import unittest

import numpy as np

import lab


class TestLab(unittest.TestCase):
    def test_stationary(self):
        x, _ = lab.fuse(np.ones(2000), np.zeros(2000))
        self.assertAlmostEqual(x[-1, 1], 1, places=2)

    def test_rejection(self):
        _t, y, g, z = lab.simulate()
        a, ok = lab.fuse(g, z)
        b, _ = lab.fuse(g, z, gate=np.inf)
        self.assertLess(np.mean((a[:, 0] - y) ** 2), np.mean((b[:, 0] - y) ** 2))
        self.assertFalse(ok[850])

    def test_input_lengths(self):
        with self.assertRaises(ValueError):
            lab.fuse([1], [1, 2])


if __name__ == "__main__":
    unittest.main()
