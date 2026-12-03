"""Exercise the real card against the real engine using a mock HA transport.
Requires optional playwright and Chromium; no live Home Assistant required.
"""
import asyncio
import os
import shutil
from datetime import datetime
import importlib.util
from pathlib import Path
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('engine',ROOT/'custom_components/family_quests/engine.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
NOW=datetime.fromisoformat('2026-11-17T18:00:00+01:00')


async def main():
    e=m.Engine()
    for name in ['Maty','Momo']:e.save_person({'name':name},NOW,'setup')
    a,b=e.s['people']
    e.save_task({'name':'Prezliecť do pyžama','icon':'👕','points':2,'group':'Večer'},NOW,'setup')
    tid=next(iter(e.s['tasks']))
    e.save_task({'name':'Umytie zubov','icon':'🦷','points':2,'group':'Večer'},NOW,'setup')
    e.save_reward({'name':'Spoločný výlet','cost':20,'icon':'🌳'},NOW,'setup')
    e.save_reward({'name':'Čítanie rozprávky','kind':'task','task':tid,'icon':'📖'},NOW,'setup')
    e.tick(NOW)
    is_admin=True
    calls=[]
    async def transport(msg):
        calls.append(msg)
        if msg['type']=='family_quests/action':
            assert msg['expected_version']==e.s['version']
            e.apply(msg['action'],msg['data'],NOW,'browser',is_admin)
            e.s['version']+=1
        return e.snapshot(NOW,is_admin)
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(headless=True, executable_path=os.environ.get("CHROMIUM_PATH"))
        page=await browser.new_page(viewport={'width':1024,'height':1365})
        errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
        await page.expose_function('transport',transport)
        await page.set_content('<html><body style="margin:0;background:#0b1014;padding:24px"><div style="max-width:800px;margin:auto" id="host"></div></body></html>')
        await page.add_script_tag(content=(ROOT/'custom_components/family_quests/frontend/family-quests-card.js').read_text())
        await page.evaluate('''(timestamp)=>{Date.now=()=>timestamp; window.mockHass={states:{},callWS:window.transport}; window.mount=(mode)=>{document.querySelector('#host').innerHTML='';window.card=document.createElement('family-quests-card');card.setConfig({mode});document.querySelector('#host').appendChild(card);card.hass=mockHass;};mount('child');}''',int(NOW.timestamp()*1000))
        await page.get_by_role('heading',name='Maty',exact=True).wait_for()
        assert await page.locator('.task-deadline').count()==2
        assert await page.locator('.point-current.on').count()==2
        assert await page.get_by_role('button',name='Ospravedlniť',exact=True).count()==2
        assert await page.locator('[data-clock]').inner_text()=='18:00'
        await page.get_by_role('button',name='Splniť: Prezliecť do pyžama').click()
        await page.wait_for_function("card._data.people[0].balance===2")
        assert e.balance(a)==2
        await page.get_by_role('button',name='Odmeny',exact=True).click()
        await page.get_by_role('button',name='Chcem odmenu',exact=True).click()
        await page.wait_for_function("card._data.requests.length===1")
        await page.get_by_role('button',name='Môj symbol',exact=True).click()
        await page.locator('input[name=symbol]').fill('🐴')
        await page.locator('input[name=unit]').fill('Koníky')
        await page.get_by_role('button',name='Uložiť',exact=True).click()
        await page.wait_for_function("card._data.people[0].symbol==='🐴'")
        assert e.balance(a)==2
        await page.get_by_role('button',name='Úlohy',exact=True).click()
        await page.screenshot(path='/tmp/family-child.png',full_page=True)
        await page.evaluate("mount('admin')")
        await page.get_by_role('button',name='Všetci',exact=True).click()
        assert await page.locator('details.day-group[open]').count()==1
        assert await page.locator('button[data-pid="'+b+'"]').count()>0
        await page.get_by_role('button',name='Maty',exact=True).click()
        await page.get_by_role('button',name='+2',exact=True).click()
        await page.wait_for_function("card._data.people[0].balance===4")
        await page.get_by_role('button',name='História',exact=True).click()
        await page.locator('button[data-action=reverse-adjustment]').click()
        await page.wait_for_function("card._data.people[0].balance===2")
        await page.get_by_role('button',name='Dnes',exact=True).click()
        page.on('dialog',lambda dialog:dialog.accept())
        await page.get_by_role('button',name='↶ Vrátiť',exact=True).click()
        await page.wait_for_function("card._data.people[0].balance===0")
        assert next(iter(e.s['requests'].values()))['status']=='cancelled'
        await page.get_by_role('button',name='Úlohy',exact=True).click()
        await page.get_by_role('button',name='+ Nová úloha',exact=True).click()
        await page.locator('input[name=name]').fill('Vyniesť smeti')
        await page.locator('select[name=mode]').select_option('first')
        await page.get_by_role('button',name='Uložiť',exact=True).click()
        await page.get_by_role('heading',name='Vyniesť smeti',exact=True).wait_for()
        assert len(e.s['tasks'])==3
        await page.get_by_role('button',name='Účastníci',exact=True).click()
        await page.get_by_role('button',name='+ Pridať účastníka',exact=True).click()
        await page.locator('input[name=name]').fill('Marek')
        await page.get_by_role('button',name='Uložiť',exact=True).click()
        await page.wait_for_function("card._data.people.length===3")
        await page.get_by_role('button',name='Odmeny',exact=True).click()
        await page.get_by_role('button',name='+ Nová odmena',exact=True).click()
        await page.locator('input[name=name]').fill('Kino')
        await page.locator('input[name=cost]').fill('30')
        await page.get_by_role('button',name='Uložiť',exact=True).click()
        await page.get_by_role('heading',name='Kino',exact=True).wait_for()
        await page.get_by_role('button',name='Dnes',exact=True).click()
        await page.screenshot(path='/tmp/family-admin.png',full_page=True)
        await page.set_viewport_size({'width':390,'height':844})
        await page.evaluate("mount('child')")
        await page.get_by_role('heading',name='Maty',exact=True).wait_for()
        assert await page.evaluate('document.documentElement.scrollWidth<=390')
        await page.screenshot(path='/tmp/family-mobile.png',full_page=True)
        # Header never overflows even with a large manual setting on a narrow phone.
        assert await page.locator('.header-clock').evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
        await page.evaluate("card.setConfig({mode:'countdown',person:'Maty',orientation:'horizontal',tasks:['Umytie zubov']})")
        assert await page.locator('[data-countdown]').count()==1
        assert await page.locator('[data-countdown]').inner_text()=='01:45:00'
        assert await page.locator('.countdown-label').inner_text()=='Do termínu plných bodov'
        assert await page.evaluate('document.documentElement.scrollWidth<=390')
        await page.evaluate("card.setConfig({mode:'countdown',person:'all',orientation:'vertical',tasks:[]})")
        assert await page.locator('[data-countdown]').count()==0
        # Actual form changes keep the draft and show only fields for the selected schedule.
        await page.evaluate("mount('admin')")
        await page.get_by_role('button',name='Úlohy',exact=True).click()
        await page.get_by_role('button',name='+ Nová úloha',exact=True).click()
        await page.locator('input[name=name]').fill('Rozpísaná úloha')
        await page.locator('select[name=frequency]').select_option('weekend')
        assert await page.locator('input[name=name]').input_value()=='Rozpísaná úloha'
        assert await page.locator('input[name=days]').count()==0
        assert await page.locator('select[name=interval_start]').input_value()=='4'
        await page.locator('select[name=frequency]').select_option('ongoing')
        assert await page.locator('input[name=due]').count()==0
        await page.evaluate("document.querySelector('#host').innerHTML='';window.editor=document.createElement('family-quests-card-editor');editor.setConfig({type:'custom:family-quests-card',mode:'countdown',tasks:[]});editor.hass=mockHass;document.querySelector('#host').appendChild(editor);editor.addEventListener('config-changed',ev=>window.editedConfig=ev.detail.config)")
        await page.locator('input[name=task-filter]').first.wait_for()
        await page.locator('input[name=task-filter]').first.check()
        await page.locator('select[name=orientation]').select_option('horizontal')
        edited=await page.evaluate('window.editedConfig')
        assert len(edited['tasks'])==1 and edited['orientation']=='horizontal'
        # Countdown controls use the real engine; parent-only controls are not shown to children.
        e.save_task({'name':'Odpočet schválenie','points':3,'approval':True,'due':'17:00','cutoff':'22:00','late_points':1},NOW,'setup')
        countdown_task=list(e.s['tasks'])[-1]
        e.save_task({'name':'Odpočet ospravedlnenie','points':2},NOW,'setup')
        excuse_task=list(e.s['tasks'])[-1]
        is_admin=False
        await page.evaluate("mount('countdown')")
        await page.wait_for_function('card._data && !card._loading')
        await page.evaluate("card.setConfig({mode:'countdown',person:'Maty',tasks:['Odpočet schválenie']})")
        assert await page.get_by_role('button',name='Uznať za plné body',exact=True).count()==0
        assert await page.get_by_role('button',name='Ospravedlniť',exact=True).count()==0
        await page.get_by_role('button',name='Splniť: Odpočet schválenie',exact=True).click()
        await page.wait_for_function("!card._busy && card.shadowRoot.textContent.includes('Žiadne nesplnené')")
        is_admin=True
        await page.evaluate('card.refresh()')
        assert await page.get_by_text('Čaká na rodiča',exact=True).count()==1
        assert await page.get_by_role('button',name='Schváliť',exact=True).count()==1
        previous_balance=e.balance(a)
        await page.get_by_role('button',name='Uznať za plné body',exact=True).click()
        await page.wait_for_function('!card._busy')
        assert e.balance(a)==previous_balance+3
        await page.evaluate("card.setConfig({mode:'countdown',person:'Maty',tasks:['Odpočet ospravedlnenie']})")
        await page.get_by_role('button',name='Ospravedlniť',exact=True).click()
        await page.get_by_role('button',name='Uložiť',exact=True).click()
        await page.wait_for_function('!card._busy && !card._editor')
        assert any(o['task']['id']==excuse_task and o['members'][a]['exempt'] for o in e.s['occurrences'].values())
        # Multi-task reward editor saves AND/OR and shows requirement names to the child.
        await page.evaluate("mount('admin')")
        await page.wait_for_function('card._data && !card._loading')
        await page.get_by_role('button',name='Odmeny',exact=True).click()
        await page.get_by_role('button',name='+ Nová odmena',exact=True).click()
        await page.locator('input[name=name]').fill('Odmena AND')
        await page.locator('select[name=kind]').select_option('task')
        await page.locator('input[name=reward_tasks]').nth(0).check()
        await page.locator('input[name=reward_tasks]').nth(1).check()
        await page.locator('select[name=task_logic]').select_option('all')
        await page.get_by_role('button',name='Uložiť',exact=True).click()
        await page.wait_for_function('!card._busy && !card._editor')
        saved=list(e.s['rewards'].values())[-1]
        assert len(saved['tasks'])==2 and saved['task_logic']=='all'
        await page.locator('button[data-action="edit-reward"][data-id="'+saved['id']+'"]').click()
        assert await page.locator('input[name=reward_tasks]:checked').count()==2
        await page.locator('select[name=task_logic]').select_option('any')
        await page.get_by_role('button',name='Uložiť',exact=True).click()
        await page.wait_for_function('!card._busy && !card._editor')
        assert e.s['rewards'][saved['id']]['task_logic']=='any'
        is_admin=False
        await page.evaluate("mount('child')")
        await page.wait_for_function('card._data && !card._loading')
        await page.get_by_role('button',name='Odmeny',exact=True).click()
        assert await page.get_by_text('stačí jedna:',exact=False).count()==1
        is_admin=True
        # Polling regression: keep card/clock identity, expanded groups and scroll position.
        for i in range(24):
            e.save_task({'name':f'Úloha {i:02d}','points':2,'group':'Test posunu'},NOW,'setup')
        for mode in ['child','admin','stats','countdown']:
            await page.evaluate('(mode)=>mount(mode)',mode)
            await page.wait_for_function('card._data && !card._loading')
            await page.evaluate('''()=>{
                window.savedCard=card.shadowRoot.querySelector('ha-card');
                window.savedClock=card.shadowRoot.querySelector('[data-clock]');
                window.savedSize=savedClock.style.fontSize;
                window.savedDetail=card.shadowRoot.querySelector('details');
                if(savedDetail)savedDetail.open=!savedDetail.open;
                window.savedOpen=savedDetail?savedDetail.open:null;
                window.scrollTo(0,400);
                window.savedScroll=window.scrollY;
            }''')
            # Three polling cycles are triggered directly; no 90-second wall-clock sleep.
            for _ in range(3):await page.evaluate('card.refresh()')
            await page.evaluate('''()=>{
                if(card.shadowRoot.querySelector('ha-card')!==savedCard)throw Error('card remounted');
                if(card.shadowRoot.querySelector('[data-clock]')!==savedClock)throw Error('clock remounted');
                if(savedClock.style.fontSize!==savedSize)throw Error('clock size reset');
                if(savedDetail&&savedDetail.open!==savedOpen)throw Error('expanded state reset');
                if(Math.abs(window.scrollY-savedScroll)>1)throw Error('document scroll reset');
            }''')
        # Also test an actual data change inside a nested dashboard scroll container.
        await page.evaluate("mount('child')")
        await page.wait_for_function('card._data && !card._loading')
        await page.evaluate('''()=>{
            var host=document.querySelector('#host');
            host.style.height='500px';host.style.overflowY='auto';host.scrollTop=500;
            window.nestedScroll=host.scrollTop;window.savedClock=card.shadowRoot.querySelector('[data-clock]');
        }''')
        e.adjust({'person':a,'delta':1,'reason':'Test obnovy'},NOW,'parent')
        await page.evaluate('card.refresh()')
        assert await page.evaluate("Math.abs(document.querySelector('#host').scrollTop-nestedScroll)<=1")
        assert await page.evaluate("card.shadowRoot.querySelector('[data-clock]')===savedClock")
        # A response arriving while typing must not recreate or overwrite the draft.
        await page.evaluate("document.querySelector('#host').style.height='';document.querySelector('#host').style.overflowY='';mount('admin')")
        await page.wait_for_function('card._data && !card._loading')
        await page.get_by_role('button',name='Úlohy',exact=True).click()
        await page.get_by_role('button',name='+ Nová úloha',exact=True).click()
        await page.locator('input[name=name]').fill('Nestratiť rozpísaný názov')
        await page.evaluate('card.refresh()')
        assert await page.locator('input[name=name]').input_value()=='Nestratiť rozpísaný názov'
        is_admin=False
        await page.evaluate("mount('admin')")
        await page.get_by_text('Rodičovský panel je dostupný iba správcovi',exact=False).wait_for()
        assert await page.locator('button[data-action=adjust]').count()==0
        assert not errors,errors
        print('PASS: child complete, reward request, symbols; parent exact undo, adjustments, create task/person/reward; mobile overflow; non-admin gate; no JS exceptions.')
        await browser.close()

if __name__=='__main__':asyncio.run(main())
