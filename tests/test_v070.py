"""Notification decisions cannot overwrite a resolved or replaced submission."""
import unittest
from copy import deepcopy
from datetime import timedelta
from test_engine import Engine, RuleError, at
import test_v061
import test_controller

class NotificationDecisions(unittest.TestCase):
    setUp=test_v061.PendingApprovalTests.setUp

    def decide(self,decision,now=None):
        self.e.apply('approve_pending',{**self.args,'decision':decision},now or self.now,'parent',True)

    def test_late_full_awards_once(self):
        self.e.undo(self.args,self.now,'parent');self.now=at('21:00')
        self.e.complete(self.args,self.now,'child');self.args['submitted_at']=self.now.isoformat()
        self.decide('full');self.decide('full');self.assertEqual(self.e.balance(self.p),3)
        self.assertTrue(self.e.s['occurrences'][self.o]['members'][self.p]['full_points'])

    def test_return_pending_then_resubmit_blocks_old_notification(self):
        self.decide('reject');self.assertFalse(self.e.s['occurrences'][self.o]['members'][self.p]['submitted'])
        self.assertEqual(self.e.balance(self.p),0)
        self.e.complete(self.args,self.now+timedelta(seconds=5),'child')
        for decision in ['approve','full','reject']:
            with self.assertRaises(RuleError):self.decide(decision)
        self.assertEqual(self.e.balance(self.p),0)

    def test_approved_on_another_device_cannot_be_returned_or_upgraded(self):
        self.e.approve(self.args,self.now,'other-device')
        for decision in ['reject','full']:
            with self.assertRaises(RuleError):self.decide(decision)
        self.assertEqual(self.e.balance(self.p),3)

    def test_exempt_and_child_requests_denied(self):
        with self.assertRaises(RuleError):self.e.apply('approve_pending',{**self.args,'decision':'full'},self.now,'child',False)
        self.e.undo(self.args,self.now,'parent');self.e.exempt(self.args,self.now,'parent')
        with self.assertRaises(RuleError):self.decide('full')

    def test_invalid_decision_and_reward_full_rejected(self):
        with self.assertRaises(RuleError):self.decide('unknown')
        self.e.adjust({'person':self.p,'delta':10,'reason':'Test'},self.now,'parent')
        self.e.save_reward({'name':'Kniha','cost':3},self.now,'parent');rid=next(iter(self.e.s['rewards']))
        self.e.request_reward({'person':self.p,'reward':rid},self.now,'child');req=next(iter(self.e.s['requests']))
        args={'kind':'reward','request':req,'decision':'full'}
        with self.assertRaises(RuleError):self.e.approve_pending(args,self.now,'parent')
        args['decision']='reject';self.e.approve_pending(args,self.now,'parent');self.e.approve_pending(args,self.now,'parent')
        self.assertEqual(self.e.balance(self.p),10)
        args['decision']='approve'
        with self.assertRaises(RuleError):self.e.approve_pending(args,self.now,'parent')

    def test_repeated_full_and_return_target_exact_attempt(self):
        e=self.e;e.s['tasks'].clear();e.s['occurrences'].clear()
        e.save_task({'name':'Stôl','frequency':'repeat','approval':True,'points':2,'repeat_gap':0},self.now,'parent')
        oid=next(iter(e.s['occurrences']));args={'person':self.p,'occurrence':oid}
        e.complete(args,self.now,'child');e.complete(args,self.now+timedelta(seconds=5),'child')
        first,second=e.s['occurrences'][oid]['members'][self.p]['attempts']
        for rec,decision in [(first,'full'),(second,'reject')]:
            e.approve_pending({**args,'kind':'task','attempt':rec['id'],'submitted_at':rec['submitted'],'decision':decision},self.now,'parent')
        self.assertEqual(e.balance(self.p),2);self.assertTrue(second['voided']);self.assertTrue(first['award'])

class ClockSettings(unittest.TestCase):
    def test_defaults_roundtrip_and_preserved_on_partial_update(self):
        e=Engine();now=at();e.save_person({'name':'Maty'},now,'parent');pid=next(iter(e.s['people']))
        self.assertEqual(e.person(pid)['clock_mode'],'auto')
        e.save_person({'id':pid,'name':'Maty','clock_mode':'manual','clock_size':92},now,'parent')
        e=Engine(deepcopy(e.s));e.save_person({'id':pid,'name':'Maty'},now,'parent')
        self.assertEqual(e.person(pid)['clock_size'],92);self.assertEqual(e.person(pid)['clock_mode'],'manual')
        e.save_person({'id':pid,'name':'Maty','clock_mode':'off'},now,'parent');self.assertEqual(e.person(pid)['clock_mode'],'off')

    def test_invalid_settings_rejected(self):
        e=Engine()
        for args in [{'clock_mode':'invalid'},{'clock_size':0},{'clock_size':161},{'clock_size':True}]:
            with self.assertRaises(RuleError):e.save_person({'name':'A',**args},at(),'parent')
        self.assertFalse(e.s['people'])

class NotificationDecisionTransactions(unittest.IsolatedAsyncioTestCase):
    asyncSetUp=test_controller.TransactionTests.asyncSetUp
    send=test_controller.TransactionTests.send

    async def test_full_save_failure_rolls_back_then_clears_after_retry(self):
        self.c.engine.s['occurrences'][self.oid]['task']['approval']=True
        await self.send();payload=self.c.hass.bus.async_fire.call_args.args[1]
        state=deepcopy(self.c.engine.s);self.c.store.fail=True;self.c.hass.bus.async_fire.reset_mock()
        data={'kind':'task','decision':'full','submitted_at':payload['submitted_at']}
        with self.assertRaises(OSError):await self.send('approve_pending',admin=True,rid='full0001',**data)
        self.assertEqual(self.c.engine.s,state);self.c.hass.bus.async_fire.assert_not_called()
        self.c.store.fail=False;await self.send('approve_pending',admin=True,rid='full0001',**data)
        self.assertEqual(self.c.hass.bus.async_fire.call_args.args[0],'family_quests_notification_cleared')
