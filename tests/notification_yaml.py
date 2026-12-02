"""Validate notification templates with native Jinja values (run in browser CI)."""
from pathlib import Path
import yaml
from jinja2.nativetypes import NativeEnvironment
root=Path(__file__).resolve().parents[1]
d=yaml.safe_load((root/'examples/parent-notifications.yaml').read_text())
env=NativeEnvironment()
notify=d['actions'][2]['data']['data']
for kind,titles in [('task',['Schváliť','Plné body','Vrátiť']),('reward',['Schváliť','Odmietnuť'])]:
    actions=env.from_string(notify['actions']).render(request_kind=kind,approval_action='approve1',full_action='full1',reject_action='reject1')
    assert isinstance(actions,list)
    assert [a['title'] for a in actions]==titles
    assert all(a['authenticationRequired'] is True for a in actions)
assert notify['clickAction']==notify['url']=='{{ parent_path }}'
wait=d['actions'][3]['wait_for_trigger']
assert {t['id'] for t in wait}=={'approve','full','reject','cleared'}
assert d['actions'][5]['choose'][0]['sequence'][0]['data']['decision']=='{{ wait.trigger.id }}'
assert d['actions'][5]['default'][0]['data']['decision']=='{{ wait.trigger.id }}'
print('PASS: notification action lists, routing, authentication and tap URL')
