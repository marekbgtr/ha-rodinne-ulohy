"""Multi-day periods and persisted notification cancellation."""
import unittest
from copy import deepcopy
from test_v06 import date
from test_engine import Engine, RuleError
import test_controller

class MultiDayTests(unittest.TestCase):
    def make(self,start=2,end=4,stamp='2026-11-25T10:00:00'):
        self.e=Engine();self.now=date(stamp)
        self.e.save_person({'name':'A'},self.now,'admin');self.p=next(iter(self.e.s['people']))
        self.e.save_task({'name':'Projekt','frequency':'weekend','interval_start':start,'interval_end':end,'points':3,'late_points':1,'penalty':2,'due':'19:00','cutoff':'22:00'},self.now,'admin')
        self.t=next(iter(self.e.s['tasks']));self.o=next(iter(self.e.s['occurrences']))

    def test_midweek_once_and_next_period(self):
        self.make();occ=self.e.s['occurrences'][self.o]
        self.assertEqual(occ['due'],'2026-11-27T19:00:00+01:00')
        self.e.complete({'occurrence':self.o,'person':self.p},self.now,'child')
        self.e.tick(date('2026-11-27T21:00:00'));self.assertEqual(len(self.e.s['occurrences']),1)
        self.assertEqual(self.e.balance(self.p),3)
        self.e.tick(date('2026-11-28T10:00:00'));self.assertFalse(self.e.current(occ,date('2026-11-28T10:00:00')))
        self.e.tick(date('2026-12-02T10:00:00'));self.assertEqual(len(self.e.s['occurrences']),2)

    def test_wrapping_sunday_and_midperiod_creation(self):
        self.make(5,1,'2026-11-30T10:00:00');occ=self.e.s['occurrences'][self.o]
        self.assertEqual(occ['day'],'2026-11-28');self.assertEqual(occ['due'],'2026-12-01T19:00:00+01:00')
        self.assertEqual(self.e.balance(self.p),0)
        self.e.tick(date('2026-12-01T22:00:00'));self.e.tick(date('2026-12-02T10:00:00'))
        self.assertEqual(self.e.balance(self.p),-2);self.assertEqual(len(self.e.s['occurrences']),1)

    def test_single_day_interval(self):
        self.make(2,2);self.assertEqual(self.e.s['occurrences'][self.o]['due'],'2026-11-25T19:00:00+01:00')
        self.e.tick(date('2026-11-26T10:00:00'));self.assertEqual(len(self.e.s['occurrences']),1)

    def test_legacy_weekend_preserves_id_and_award(self):
        self.make(4,6,'2026-11-27T10:00:00')
        self.e.complete({'person':self.p,'occurrence':self.o},self.now,'child')
        state=deepcopy(self.e.s)
        for task in [state['tasks'][self.t],state['occurrences'][self.o]['task']]:
            task.pop('interval_start');task.pop('interval_end')
        restored=Engine(state);restored.tick(date('2026-11-29T10:00:00'))
        self.assertEqual(list(restored.s['occurrences']),[self.o]);self.assertEqual(restored.balance(self.p),3)

    def test_cannot_change_active_completed_interval(self):
        self.make();self.e.complete({'person':self.p,'occurrence':self.o},self.now,'child')
        task=deepcopy(self.e.s['tasks'][self.t]);task['interval_start']=1
        with self.assertRaises(RuleError):self.e.save_task(task,self.now,'admin')
        self.assertEqual(self.e.balance(self.p),3)

    def test_unused_interval_can_be_edited_and_validated(self):
        self.make();task=deepcopy(self.e.s['tasks'][self.t]);task['interval_end']=3
        self.e.save_task(task,self.now,'admin');self.assertEqual(self.e.s['occurrences'][self.o]['due'],'2026-11-26T19:00:00+01:00')
        for value in [-1,7,True,2.5]:
            task['interval_end']=value
            with self.assertRaises(RuleError):self.e.save_task(task,self.now,'admin')

    def test_interval_across_dst(self):
        self.make(4,0,'2026-10-23T10:00:00')
        self.assertEqual(self.e.s['occurrences'][self.o]['due'],'2026-10-26T19:00:00+01:00')

class ClearNotifications(unittest.IsolatedAsyncioTestCase):
    asyncSetUp=test_controller.TransactionTests.asyncSetUp
    send=test_controller.TransactionTests.send

    def events(self,name):
        return [c.args[1] for c in self.c.hass.bus.async_fire.call_args_list if c.args[0]==name]

    async def test_clear_after_approval_once_and_saved(self):
        self.c.engine.s['occurrences'][self.oid]['task']['approval']=True
        await self.send();tag=self.events('family_quests_task_approval_requested')[0]['notification_tag']
        def event(name,payload):
            if name=='family_quests_notification_cleared':
                self.assertTrue(self.c.store.saved['occurrences'][self.oid]['members'][self.a]['confirmed'])
        self.c.hass.bus.async_fire.side_effect=event
        await self.send('approve',admin=True,rid='approve01');await self.send('approve',admin=True,rid='approve01')
        self.assertEqual([x['notification_tag'] for x in self.events('family_quests_notification_cleared')],[tag])

    async def test_failed_approval_save_never_clears(self):
        self.c.engine.s['occurrences'][self.oid]['task']['approval']=True
        await self.send();self.c.store.fail=True
        with self.assertRaises(OSError):await self.send('approve',admin=True,rid='approve01')
        self.assertEqual(self.events('family_quests_notification_cleared'),[])

    async def test_undo_then_resubmit_gets_distinct_tag(self):
        from datetime import timedelta
        self.c.engine.s['occurrences'][self.oid]['task']['approval']=True
        await self.send();old=self.events('family_quests_task_approval_requested')[0]['notification_tag']
        await self.send('undo',admin=True,rid='undo0001')
        await self.c.transact('complete',{'person':self.a,'occurrence':self.oid},actor='user',request_id='complete02',expected_version=self.c.engine.s['version'],now=test_controller.NOW+timedelta(seconds=5))
        tags=[x['notification_tag'] for x in self.events('family_quests_task_approval_requested')]
        self.assertNotEqual(*tags);self.assertEqual(self.events('family_quests_notification_cleared')[0]['notification_tag'],old)

    async def test_reward_clear_on_rejection(self):
        e=self.c.engine;now=test_controller.NOW
        e.adjust({'person':self.a,'delta':10,'reason':'Test'},now,'admin')
        e.save_reward({'name':'Kniha','cost':3},now,'admin');rid=next(iter(e.s['rewards']))
        await self.send('request_reward',reward=rid)
        event=self.events('family_quests_reward_requested')[0]
        await self.send('decide_reward',request=event['request_id'],decision='reject',admin=True,rid='reject01')
        self.assertEqual(self.events('family_quests_notification_cleared')[0]['notification_tag'],event['notification_tag'])
