#!/usr/bin/env python3
"""Check that both optional RPGs are gated and wrong passwords do not open the player."""
import asyncio,functools,http.server,threading
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path("dist/Arcade").resolve()
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
async def test(base):
 async with async_playwright() as p:
  browser=await p.chromium.launch(headless=True,args=["--no-sandbox"])
  try:
   page=await browser.new_page()
   errors=[]
   page.on("pageerror",lambda e:errors.append(str(e)))
   await page.goto(base,wait_until="domcontentloaded")
   for name in ("UNDERTALE","DELTARUNE"):
    await page.get_by_role("button",name="Play "+name,exact=True).click(timeout=15000)
    assert await page.locator("#rpgGate").is_visible(),name+" did not request password"
    assert not await page.locator("#player").is_visible(),name+" launched without password"
    await page.locator("#rpgPassword").fill("not-the-password")
    await page.locator("#rpgSubmit").click()
    assert await page.locator("#rpgError").is_visible(),name+" accepted invalid password"
    assert not await page.locator("#player").is_visible()
    await page.locator("#rpgCancel").click()
   assert not errors,errors
   print("[PASS] Both RPGs require a password, reject incorrect values, and allow cancellation.")
  finally:await browser.close()
def main():
 server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 try:asyncio.run(test("http://127.0.0.1:"+str(server.server_port)+"/"))
 finally:server.shutdown()
if __name__=="__main__":main()
