"""Multiple reward prerequisites: eligibility, evidence, replay and exact refunds."""
import unittest
from copy import deepcopy
from test_engine import Engine, RuleError, at

class MultipleRewardTasks(unittest.TestCase):
    def setUp(self):
        self.e=Engine();self.now=at();e=self.e
        for name in ['A','B']:e.save_person({'name':name},self.now,'parent')
        self.a,self.b=e.s['people']
        for name in ['Pyžamo','Zuby']:e.save_task({'name':name,'points':3,'late_points':1},self.now,'parent')
        self.tids=list(e.s['tasks']);self.oids=list(e.s['occurrences'])
        e.adjust({'person':self.a,'delta':10,'reason':'Test'},self.now,'parent')
        self.args={'name':'Rozprávka','kind':'task_points','cost':4,'tasks':self.tids,'task_logic':'all'}
        e.save_reward(self.args,self.now,'parent');self.rid=next(iter(e.s['rewards']))

    def complete(self,i,pid=None,now=None):
        self.e.complete({'occurrence':self.oids[i],'person':pid or self.a},now or self.now,'child')
    def request(self):
        self.e.request_reward({'person':self.a,'reward':self.rid},self.now,'child')
        return list(self.e.s['requests'].values())[-1]
    def state(self):return self.e.reward_state(self.e.s['rewards'][self.rid],self.a,self.now)

    def test_all_requires_same_person_and_all_awards(self):
        self.complete(0);self.complete(1,self.b)
        self.assertFalse(self.state()['ready'])
        with self.assertRaises(RuleError):self.request()
        self.complete(1);self.assertTrue(self.state()['ready'])
        req=self.request();self.assertEqual(set(req['occurrences']),set(self.oids));self.assertEqual(self.e.balance(self.a),12)
        with self.assertRaises(RuleError):self.request()

    def test_any_does_not_allow_second_reward_for_second_task(self):
        self.e.save_reward({**self.args,'id':self.rid,'task_logic':'any'},self.now,'parent')
        self.complete(0);req=self.request();self.assertEqual(req['occurrences'],[self.oids[0]])
        self.e.decide_reward({'request':req['id'],'decision':'approve'},self.now,'parent')
        self.complete(1);self.assertTrue(self.state()['used'])
        with self.assertRaises(RuleError):self.request()

    def test_all_undo_either_task_cancels_and_refunds_once(self):
        for i in [0,1]:self.complete(i)
        req=self.request();self.e.decide_reward({'request':req['id'],'decision':'approve'},self.now,'parent')
        self.e.undo({'person':self.a,'occurrence':self.oids[1]},self.now,'parent')
        self.assertEqual(req['status'],'cancelled');self.assertEqual(self.e.balance(self.a),13)
        self.e.undo({'person':self.a,'occurrence':self.oids[1]},self.now,'parent');self.assertEqual(self.e.balance(self.a),13)
        self.assertFalse(self.state()['ready']);self.complete(1);self.request();self.assertEqual(self.e.balance(self.a),12)

    def test_any_undo_unrelated_does_not_cancel_but_evidence_does(self):
        self.e.save_reward({**self.args,'id':self.rid,'task_logic':'any'},self.now,'parent')
        for i in [0,1]:self.complete(i)
        req=self.request();self.e.undo({'person':self.a,'occurrence':self.oids[1]},self.now,'parent')
        self.assertEqual(req['status'],'pending')
        self.e.undo({'person':self.a,'occurrence':self.oids[0]},self.now,'parent');self.assertEqual(req['status'],'cancelled')
        self.assertEqual(self.e.balance(self.a),10)

    def test_legacy_reward_and_request_survive_restart(self):
        e=self.e;e.save_reward({'id':self.rid,'name':'Old','kind':'task','task':self.tids[0]},self.now,'parent')
        e.s['rewards'][self.rid].pop('tasks');e.s['rewards'][self.rid].pop('task_logic')
        self.complete(0);req=self.request()
        req.pop('occurrences');req.pop('claim_key');e=Engine(deepcopy(e.s))
        e.undo({'person':self.a,'occurrence':self.oids[0]},self.now,'parent')
        self.assertEqual(e.s['requests'][req['id']]['status'],'cancelled')

    def test_late_exempt_unapproved_and_previous_day_do_not_qualify(self):
        e=self.e;e.save_reward({**self.args,'id':self.rid,'on_time':True},self.now,'parent')
        self.complete(0);self.complete(1,now=at('21:00'))
        self.assertFalse(self.state()['ready'])
        e.undo({'person':self.a,'occurrence':self.oids[1]},self.now,'parent')
        e.exempt({'person':self.a,'occurrence':self.oids[1]},self.now,'parent');self.assertFalse(self.state()['ready'])
        e.unexempt({'person':self.a,'occurrence':self.oids[1]},self.now,'parent')
        e.s['occurrences'][self.oids[1]]['task']['approval']=True;self.complete(1)
        self.assertFalse(self.state()['ready']);e.approve({'person':self.a,'occurrence':self.oids[1]},self.now,'parent')
        self.assertTrue(self.state()['ready'])
        from datetime import timedelta
        self.now+=timedelta(days=1);e.tick(self.now);self.assertFalse(self.state()['ready'])

    def test_validation(self):
        for changes in [{'tasks':[]},{'tasks':['missing']},{'tasks':'bad'},{'task_logic':'xor'}]:
            with self.assertRaises(RuleError):self.e.save_reward({**self.args,'id':self.rid,**changes},self.now,'parent')
        self.e.save_reward({**self.args,'id':self.rid,'tasks':self.tids*2},self.now,'parent')
        self.assertEqual(self.e.s['rewards'][self.rid]['tasks'],self.tids)

    def test_paid_reward_only_does_not_require_tasks(self):
        self.e.save_reward({'id':self.rid,'name':'Kniha','kind':'points','cost':4},self.now,'parent')
        self.request();self.assertEqual(self.e.balance(self.a),6)
