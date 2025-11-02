import unittest
from zones.rank import Rank


class TestRank(unittest.TestCase):
    def test_valid_ranks(self):
        for v in ["1", "2", "3", "1*", 2, 3]:
            r = Rank(v)
            self.assertIn(r.primacy, ["1", "2", "3"])

    def test_invalid_rank_raises(self):
        with self.assertRaises(AssertionError):
            Rank("4")


if __name__ == '__main__':
    unittest.main()
