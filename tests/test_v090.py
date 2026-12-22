import unittest
from test_engine import Engine, RuleError, at

class HolidayTests(unittest.TestCase):
    def setUp(self):
        e=self.e=Engine()
        e.save_person({"name":"A"},at(),"parent")
        self.pid=next(iter(e.s["people"]))
        e.save_task(dict(name="A",points=3,late_points=1,penalty=2,during_holidays=False),at(),"parent")
        self.args=dict(person=self.pid,occurrence=next(iter(e.s["occurrences"])))

    def toggle(self, enabled, now):
        self.e.tick(now)
        self.e.apply("set_holidays",dict(enabled=enabled),now,"parent",True)

    def test_return(self):
        self.toggle(True,at())
        self.assertFalse(self.e.snapshot(at(),True)["occurrences"])
        self.toggle(False,at("19:00"))
        self.assertTrue(self.e.snapshot(at())["occurrences"])

    def test_closed(self):
        self.toggle(True,at())
        self.toggle(False,at("23:00","2026-11-19"))
        self.assertEqual(self.e.balance(self.pid),0)
        self.e.tick(at("23:00","2026-11-20"))
        self.assertEqual(self.e.balance(self.pid),-2)

    def test_late(self):
        e=self.e
        now=at("23:00")
        e.tick(now)
        self.assertEqual(e.balance(self.pid),-2)
        e.apply("approve_late",self.args,now,"parent",True)
        self.assertEqual(e.balance(self.pid),1)
        with self.assertRaises(RuleError):
            e.apply("approve_late",self.args,now,"parent",True)
        e.apply("approve_full",self.args,now,"parent",True)
        self.assertEqual(e.balance(self.pid),3)

    def test_permissions(self):
        for action in ["set_holidays","approve_late"]:
            with self.assertRaises(RuleError):
                self.e.apply(action,self.args,at("20:00"),"child",False)
        with self.assertRaises(RuleError):
            self.e.apply("approve_late",self.args,at(),"parent",True)
        self.e.apply("approve_late",self.args,at("20:00"),"parent",True)
        self.assertEqual(self.e.balance(self.pid),1)
