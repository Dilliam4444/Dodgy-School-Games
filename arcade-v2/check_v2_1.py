#!/usr/bin/env python3
"""Validate packaged Arcade pages, game paths, relative HTML assets and entry count."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json, sys
ROOT=Path("dist/Arcade").resolve()
class References(HTMLParser):
    def __init__(self):super().__init__();self.refs=[]
    def handle_starttag(self,tag,attrs):
        if tag not in ("script","link","img","audio","video","source"):return
        d=dict(attrs);url=d.get("src") or d.get("href")
        if url:self.refs.append((tag,url))
def main():
    entries=json.loads((ROOT/"manifest.json").read_text(encoding="utf-8"))
    assert len(entries)==358, len(entries)
    assert sum(not g.get("external") and not g.get("optional") for g in entries)==349
    assert sum(bool(g.get("optional")) for g in entries)==2
    assert sum(bool(g.get("external")) for g in entries)==7
    bad=[]
    refs=0
    for g in entries:
        if g.get("external"):continue
        path=(ROOT/g["path"])
        if not path.is_file():
            bad.append((g["name"],"MISSING ENTRY",g["path"]))
            continue
        parser=References()
        parser.feed(path.read_text(encoding="utf-8",errors="replace"))
        for tag,url in parser.refs:
            parts=urlsplit(url)
            if parts.scheme or parts.netloc or url.startswith(("#","//","data:","blob:","javascript:","mailto:")):continue
            if not parts.path:continue
            target=path.parent/unquote(parts.path)
            refs+=1
            if not target.exists():bad.append((g["name"],"MISSING DIRECT RESOURCE",url))
    print("[CHECK]",len(entries),"game entries;",349,"bundled;",
          7,"online;",2,"install-your-own;",refs,"local HTML resource references")
    for entry in bad[:30]:print("[MISSING]",entry)
    if bad:raise SystemExit("Failed validation: "+str(len(bad))+" missing references")
    print("[PASS] Every local game entry page and direct local HTML reference exists")
if __name__=="__main__":main()
