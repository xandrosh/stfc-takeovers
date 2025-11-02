import unittest
from alliances.alliances import Alliance, AllyMgr


class TestAllyMgr(unittest.TestCase):
    def test_add_and_lookup(self):
        mgr = AllyMgr()
        a = Alliance('FOO', 'ally')
        b = Alliance('BAR', 'neutral')
        c = Alliance('BAZ', 'enemy')

        mgr.addAlly(a)
        mgr.addAlly(b)
        mgr.addAlly(c)

        self.assertTrue(mgr.getAllyDefend('FOO'))
        self.assertFalse(mgr.getAllyDefend('BAR'))
        self.assertFalse(mgr.getAllyDefend('BAZ'))
        # unknown ally should be False and not raise
        self.assertFalse(mgr.getAllyDefend('UNKNOWN'))


if __name__ == '__main__':
    unittest.main()
