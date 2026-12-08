#!/usr/bin/env python3
"""Actual browser startup smoke tests for all 349 bundled HTML games, in CI."""
import asyncio, functools, http.server, json, threading, time
from pathlib import Path
from playwright.async_api import async_playwright

ROOT=Path("dist/Arcade").resolve()
GAME_LIST=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
GAMES=[g for g in GAME_LIST if not g.get("external") and not g.get("optional")]
assert len(GAMES)==349
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:asyncio.run(check_all(f"http://127.0.0.1:{server.server_port}"))
    finally:server.shutdown()
async def check_all(base):
    started=time.monotonic()
    failures=[];runtime_warnings=[];finished=0
    sem=asyncio.Semaphore(4)
    async with async_playwright() as playwright:
        browser=await playwright.chromium.launch(headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
        async def check(game):
            nonlocal finished
            async with sem:
                page=await browser.new_page(viewport={"width":1024,"height":768})
                pageerrors=[]
                page.on("pageerror",lambda e:pageerrors.append(str(e)[:250]))
                try:
                    response=await page.goto(base+"/"+game["path"],wait_until="domcontentloaded",timeout=12000)
                    status=response.status if response else 0
                    await page.wait_for_timeout(400)
                    body=await page.locator("body").count()
                    if status!=200 or body==0:failures.append((game["name"],game["path"],"status "+str(status)))
                    if pageerrors:runtime_warnings.append((game["name"],game["path"],pageerrors[:3]))
                except Exception as exc:failures.append((game["name"],game["path"],str(exc)[:160]))
                finally:
                    await page.close()
                    finished+=1
                    if finished%50==0:print("[SMOKE]",finished,"/",len(GAMES),"pages")
        await asyncio.gather(*(check(game) for game in GAMES))
        await browser.close()
    result={"game_count":len(GAMES),"startup_failures":failures,"uncaught_js_errors":runtime_warnings,"elapsed":round(time.monotonic()-started,1)}
    Path("dist/arcade_v2_1_browser_report.json").write_text(json.dumps(result,indent=2))
    print("[SUMMARY]",len(GAMES),"pages; startup failures",len(failures),"JS warning entries",len(runtime_warnings),"elapsed",result["elapsed"])
    for entry in failures[:25]:print("[FAIL]",entry)
    for entry in runtime_warnings[:25]:print("[JS WARN]",entry)
    expected_autoplay=lambda row: row[0]=="Asteroids Classic" and all("play() failed because the user didn't interact" in message for message in row[2])
    unexpected=[row for row in runtime_warnings if not expected_autoplay(row)]
    print("[CHECK] Uncaught JS failures (excluding Asteroids audio autoplay restriction):",len(unexpected))
    if failures or unexpected:
        for row in unexpected[:30]:print("[UNEXPECTED JS ERROR]",row)
        raise SystemExit("Browser startup validation failed: "+str(len(failures))+" page loads and "+str(len(unexpected))+" JS exceptions.")
    print("[PASS] All 349 bundled game pages load without unexpected uncaught JavaScript errors.")
if __name__=="__main__":main()
