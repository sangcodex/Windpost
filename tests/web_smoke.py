"""Play the exported Unity player through its public controls in a fresh browser."""
from pathlib import Path
import argparse
import re
import time
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
output=root/".local"/"web-atlas"
output.mkdir(exist_ok=True,parents=True)


def smoke(url,channel,delay):
    errors=[]
    log=[]
    def report(line):
        s=line.text
        log.append(line.type+" "+s)
        if line.type=="error" or any(key in s for key in ("Exception:", "C# exception", "Shader error", "WORLD new=", "WINDPOST Unity")):
            print(s[:420],flush=True)
        if line.type=="error" or "Exception:" in s or "Shader error" in s:
            errors.append(s)
    with sync_playwright() as pw:
        launch={"headless":True}
        if channel:
            launch["channel"]=channel
        browser=pw.chromium.launch(**launch)
        page=browser.new_page(viewport={"width":1152,"height":720},device_scale_factor=1)
        page.on("console",report)
        page.on("pageerror",lambda err:errors.append(str(err)))
        def wait(ms):
            page.wait_for_timeout(ms*delay)
        def shot(key):
            page.screenshot(path=output/(key+".png"),timeout=125000)
            print("SCREEN",key,flush=True)
        def click(x,y,ms=940):
            page.mouse.click(x,y,delay=int(240*delay))
            wait(ms)
        def key(code,ms=830):
            page.keyboard.press(code,delay=int(235*delay))
            wait(ms)
        def counts():
            hits=[re.search(r"WORLD new=(\d+) items=(\d+)",s) for s in log]
            return [(int(m[1]),int(m[2])) for m in hits if m]
        def expect_world(n,items):
            start=time.monotonic()
            while time.monotonic()-start<33:
                if counts().count((1,items))>=n:return
                page.wait_for_timeout(320)
            raise RuntimeError(f"Expected slot 1 with {items} lots, visit {n}. Observed {counts()}")
        def load():
            before=len(log)
            start=time.monotonic()
            page.goto(url,wait_until="domcontentloaded",timeout=155000)
            page.locator("#cover").wait_for(state="detached",timeout=185000)
            while not any("WORLD new=0" in s for s in log[before:]) and time.monotonic()-start<92:
                page.wait_for_timeout(250)
            wait(2400)
            print("Loaded in %.2f s"%(time.monotonic()-start),flush=True)
        try:
            load()
            shot("01-title")
            click(241,494,1100)
            shot("02-cabinet")
            click(638,627,1305)
            shot("03-creatures")
            key("Escape")
            click(243,402,1150)
            shot("04-slot")
            click(554,277)
            shot("05-choose")
            click(574,489,3560)
            expect_world(1,168)
            shot("06-creative")
            click(958,660,2830)
            key("e")
            page.mouse.move(370,328);page.mouse.down()
            page.mouse.move(434,351,steps=9);page.mouse.up()
            wait(640)
            shot("07-walk")
            click(1043,676,2490)
            click(116,39)
            shot("08-time")
            click(732,289)
            click(913,41,1560)
            shot("09-first-save")
            load()
            shot("10-continue")
            click(242,403,3420)
            expect_world(2,168)
            shot("11-first-return")
            key("Escape")
            click(571,489,2820)
            shot("12-title")
            click(241,357)
            shot("13-adventure-slots")
            click(538,294,3770)
            expect_world(1,152)
            shot("14-morning")
            key("e",2680)
            key("b",1190)
            shot("15-outfit")
            key("Escape")
            key("t")
            shot("16-route")
            key("2",2840)
            shot("17-rain")
            key("m")
            shot("18-chart")
            key("m")
            page.keyboard.down("ArrowLeft");wait(471);page.keyboard.up("ArrowLeft")
            key("p")
            key("Enter",2510)
            shot("19-picture")
            key("p")
            key("Escape")
            click(574,311,1930)
            shot("20-second-save")
            load()
            click(241,357)
            shot("21-adventure-continue")
            click(551,294,3430)
            expect_world(2,152)
            shot("22-second-return")
            key("j")
            key("d")
            key("1",1600)
            shot("23-stored-print")
            print("WEB_WORLDS",counts(),"errors",len(errors),flush=True)
            if errors:raise RuntimeError(errors[0][:320])
        finally:
            (output/"console.log").write_text("\n".join(log))
            shot("last")
            browser.close()

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--url",default="http://127.0.0.1:18472/")
    parser.add_argument("--channel",default="chrome")
    parser.add_argument("--delay",type=float,default=1.0)
    args=parser.parse_args()
    smoke(args.url,args.channel,args.delay)
