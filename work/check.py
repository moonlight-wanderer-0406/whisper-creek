from pathlib import Path
import time, json, statistics
from io import BytesIO
from PIL import Image,ImageChops,ImageStat,ImageDraw
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1];out=p/"review";work=p/"work";uri=(p/"dist/Whisper Creek.html").as_uri()
errors=[];requests=[];warnings=[];report={}
def setup(page):
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("console",lambda m: (errors if m.type=="error" else warnings).append(m.text[:550]) if m.type in ("error","warning") else None)
    page.on("request",lambda r:requests.append(r.url) if r.url.startswith(("http://","https://")) else None)
    page.goto(uri,wait_until="domcontentloaded");page.wait_for_function("document.documentElement.dataset.ready==='true'",timeout=100000)
def snapshot(page,dest):
    page.screenshot(path=str(dest),type="jpeg",quality=91,style=".interface,#hide{visibility:hidden!important}")
def check(v,msg):
    if not v:raise AssertionError(msg)
    print("PASS",msg,flush=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome",headless=True,args=["--disable-background-timer-throttling","--disable-renderer-backgrounding","--disable-gpu-watchdog"])
    ctx=b.new_context(viewport={"width":1366,"height":860},device_scale_factor=1,offline=True)
    page=ctx.new_page();setup(page)
    report["browser"]=b.version
    report["gpu"]=page.evaluate("""()=>{let g=document.querySelector('canvas').getContext('webgl2'),d=g.getExtension('WEBGL_debug_renderer_info');return d?g.getParameter(d.UNMASKED_RENDERER_WEBGL):'unavailable'}""")
    page.evaluate("creekStudio.seek(2.3)");snapshot(page,out/"Afternoon.jpg")
    a=Image.open(out/"Afternoon.jpg").crop((385,600,870,835))
    page.evaluate("creekStudio.seek(3.4)");snap=page.screenshot(type="jpeg",quality=91,style=".interface,#hide{visibility:hidden!important}")
    diff=ImageStat.Stat(ImageChops.difference(a,Image.open(BytesIO(snap)).crop((385,600,870,835)))).mean
    check(sum(diff)>3,"fixed-camera water changes across time");report["water_pixel_difference"]=diff
    page.evaluate("creekStudio.play()")
    for mode in ("golden","blue","night","afternoon"):
        page.locator("[data-time="+mode+"]").click()
        check(page.evaluate("creekStudio.inspect().time")==mode,"time "+mode)
        if mode=="night":snapshot(page,out/"Moonlight.jpg")
    page.locator("#view").select_option("stones");page.wait_for_timeout(1000)
    check(page.evaluate("creekStudio.inspect().time")=="golden","11 second reference preset")
    snapshot(page,out/"Shallows.jpg")
    for view in ("arch","cabin","above"):
        page.locator("#view").select_option(view);page.wait_for_timeout(900)
        snapshot(page,work/(view+"-verified.jpg"))
    page.locator("#dof").click();check(page.evaluate("creekStudio.inspect().focus"),"depth of field");page.locator("#dof").click()
    page.locator("#hide").click();check(page.locator("#stage").get_attribute("class")=="clean","hide controls")
    page.keyboard.press("h");page.keyboard.press("r");page.wait_for_timeout(1150)
    base=page.evaluate("creekStudio.inspect().position");page.mouse.move(635,421);page.mouse.down();page.mouse.move(712,443,steps=8);page.mouse.up();page.wait_for_timeout(500)
    moved=page.evaluate("creekStudio.inspect().position");check(sum(abs(a-b) for a,b in zip(base,moved))>.5,"mouse orbit")
    page.mouse.wheel(0,-280);page.wait_for_timeout(500)
    zoomed=page.evaluate("creekStudio.inspect().position");check(sum(abs(a-b) for a,b in zip(moved,zoomed))>.2,"wheel zoom")
    page.locator("canvas").focus();before=page.evaluate("creekStudio.inspect().target");page.keyboard.press("ArrowLeft");page.wait_for_timeout(250)
    check(page.evaluate("creekStudio.inspect().target")!=before,"keyboard pan")
    page.locator("#home").click();page.wait_for_timeout(1550);check(abs(page.evaluate("creekStudio.inspect().position[2]")-8.9)<.05,"home")
    page.locator('[data-time=afternoon]').click()
    for view in ("creek","arch"):
        page.evaluate("(k)=>creekStudio.setView(k)",view)
        fps=page.evaluate("""async()=>{const frames=[];let start=performance.now(),last=start;
        await new Promise(ok=>{function loop(now){frames.push(now-last);last=now;if(now-start>3500)ok();else requestAnimationFrame(loop)}requestAnimationFrame(loop)});return [frames.length,(last-start)/frames.length]}""")
        report[view+"_mean_frame_ms"]=round(fps[1],2)
    page.locator("#tour").click();check(page.evaluate("creekStudio.inspect().touring"),"tour starts")
    page.wait_for_timeout(500);page.keyboard.press("Escape");check(not page.evaluate("creekStudio.inspect().touring"),"tour cancellation")
    page.locator("#tour").click()
    shot=Image.new("RGB",(1200,456))
    for n in range(10):
        page.wait_for_timeout(4900)
        frame=Image.open(BytesIO(page.screenshot(type="jpeg",quality=77,style=".interface,#hide{visibility:hidden!important}")))
        frame.thumbnail((240,218));shot.paste(frame,(n%5*240,n//5*228))
    page.wait_for_function("!creekStudio.inspect().touring",timeout=20000)
    check(abs(page.evaluate("creekStudio.inspect().position[2]")-8.9)<.05,"complete 54 second tour returns home")
    shot.save(work/"tour-verified.jpg")
    ctx.close()
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=1,is_mobile=True,has_touch=True,offline=True)
    m=ctx.new_page();setup(m);m.locator("[data-time=night]").tap();check(m.evaluate("creekStudio.inspect().time")=="night","touch night switch")
    m.locator("[data-time=afternoon]").tap();snapshot(m,work/"mobile-verified.jpg")
    bounds=m.locator(".times").bounding_box();check(bounds["x"]>=0 and bounds["x"]+bounds["width"]<=390,"mobile toolbar fits")
    cd=ctx.new_cdp_session(m);before=m.evaluate("creekStudio.inspect().position")
    cd.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":165,"y":380}]})
    for i in range(1,8):cd.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":165+9*i,"y":380+2*i}]})
    cd.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]});m.wait_for_timeout(400)
    check(m.evaluate("creekStudio.inspect().position")!=before,"touch orbit")
    ctx.close();b.close()
report["errors"]=errors;report["remote_requests"]=requests;report["console_warnings"]=list(dict.fromkeys(warnings))
report["viewports"]=[[1366,860],[390,844]]
(work/"browser-qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
check(not errors,"console and page errors absent");check(not requests,"complete offline load")
print(json.dumps(report,ensure_ascii=True),flush=True)
