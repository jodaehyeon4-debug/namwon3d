# 실제로 돌아가는 화면: 도움말, 한 바퀴 구경, 로터리 목록에서 골라 가기, 걸어 보기
import time,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":683,"height":420}); er=[]; pg.set_default_timeout(40000)
    pg.on("console",lambda m:er.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text and '404' not in m.text else None); pg.on("pageerror",lambda e:er.append('PE '+str(e)[:300]))
    t=time.time(); pg.goto("http://localhost:8102/index.html?q=low"); pg.wait_for_selector("#load",state="detached",timeout=60000); print('ready',round(time.time()-t),flush=True)
    pg.locator('button[title="도움말과 출처"]').click(); time.sleep(.5); pg.screenshot(path='/home/user/w/lv_a.jpg',type='jpeg'); pg.evaluate("document.querySelector('dialog .in, dialog').scrollTop=1e5"); time.sleep(.3); pg.screenshot(path='/home/user/w/lv_b.jpg',type='jpeg'); pg.keyboard.press('Escape'); print('help',round(time.time()-t),flush=True)
    pg.locator('.rail button').nth(0).click(); pg.get_by_text('로터리 34곳 찾아가기').click(); time.sleep(.5); L=pg.evaluate("[...document.querySelectorAll('.pan .li, .pan li, .pan button')].map(e=>e.textContent)"); print(len(L),L[-6:],flush=True)
    pg.locator('.pan button', has_text='서문로터리').click(); time.sleep(9); pg.screenshot(path='/home/user/w/lv_c.jpg',type='jpeg'); print('ring',pg.evaluate("[NW.C.t.x|0,NW.C.t.z|0,NW.C.d|0,NW.C.a|0,document.querySelector('.cap')?.innerText.slice(0,60)]"),round(time.time()-t),flush=True)
    pg.locator('.cap button', has_text='걸어 보기').click(); time.sleep(8); pg.screenshot(path='/home/user/w/lv_d.jpg',type='jpeg'); print('walk',pg.evaluate("[NW.S.mode,NW.C.p.x|0,NW.C.p.z|0,NW.S.ft|0]"),round(time.time()-t),flush=True)
    pg.keyboard.press('1'); pg.locator('.rail button').nth(0).click(); pg.locator('.pan button', has_text='남원 한 바퀴').click(); time.sleep(10); pg.screenshot(path='/home/user/w/lv_e.jpg',type='jpeg'); print('tour',pg.evaluate("document.querySelector('.cap')?.innerText.slice(0,80)"),round(time.time()-t),flush=True)
    print(er); b.close()
