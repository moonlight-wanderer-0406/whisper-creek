from pathlib import Path
import sys,json,time
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome",headless=True,args=["--disable-background-timer-throttling","--disable-renderer-backgrounding","--disable-gpu-watchdog"])
    ctx=browser.new_context(viewport={"width":1080,"height":760},device_scale_factor=1,offline=True)
    page=ctx.new_page()
    page.on("pageerror",lambda e:print("ERROR",str(e)[:1800],flush=True))
    page.on("console",lambda m:print(m.type,m.text[:2200],flush=True) if m.type in ("warning","error") else None)
    page.set_default_timeout(120000)
    page.goto((root/"dist/Whisper Creek.html").as_uri(),wait_until="domcontentloaded")
    page.wait_for_function("document.documentElement.dataset.ready==='true'",timeout=150000)
    page.evaluate("creekStudio.seek(3)")
    print(page.evaluate("creekStudio.inspect()"),flush=True)
    for view,light in [("creek","afternoon"),("creek","night"),("above","golden"),("arch","afternoon"),("cabin","blue")]:
        page.evaluate("([v,l])=>{creekStudio.setView(v);creekStudio.timeMode(l);creekStudio.seek(3)}",[view,light])
        page.screenshot(path=str(root/"work"/f"{view}-{light}.jpg"),type="jpeg",quality=88,timeout=120000)
        print("capture",view,light,flush=True)
    browser.close()
