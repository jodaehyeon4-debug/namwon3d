import time,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/opt/pw-browsers/chromium",args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={"width":683,"height":384}); er=[]
    pg.on("console",lambda m:er.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text else None); pg.on("pageerror",lambda e:er.append('PE '+str(e)[:300]))
    t=time.time(); pg.goto("http://localhost:8102/index.html?q=low"); pg.wait_for_selector("#load",state="detached",timeout=60000); print('ready',time.time()-t)
    time.sleep(14); f=lambda:pg.evaluate("[NW.S.ft|0,NW.C.d|0,NW.C.t.x|0,NW.A.gl.domElement.width]"); print(f())
    for i in range(9): pg.locator('.rail button').nth(i).click(); time.sleep(.4); print(i,pg.locator('.pan h2').inner_text(),end=' | ')
    pg.keyboard.press('Escape'); print(pg.locator('.pan').is_visible()); pg.mouse.move(400,200); pg.mouse.down(); pg.mouse.move(300,250,steps=4); pg.mouse.up(); print(f()); pg.mouse.wheel(0,-600); time.sleep(3); print(f())
    pg.keyboard.press('2'); time.sleep(1); print(pg.evaluate("NW.S.mode")); pg.keyboard.press('3'); pg.keyboard.down('w'); time.sleep(2); pg.keyboard.up('w'); print(pg.evaluate("[NW.S.mode,NW.S.up]")); pg.keyboard.press('1'); time.sleep(1); print(f())
    pg.locator('button[title="도움말과 출처"]').click(); time.sleep(.3); pg.screenshot(path='/home/user/w/live1.jpg',type='jpeg'); pg.keyboard.press('Escape'); pg.locator('.rail button').nth(0).click(); pg.get_by_text('남원 한 바퀴 구경하기').click(); time.sleep(12); pg.screenshot(path='/home/user/w/live2.jpg',type='jpeg'); print(f()); print(er[:12]); b.close()
