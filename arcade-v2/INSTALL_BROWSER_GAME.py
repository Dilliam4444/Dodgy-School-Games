#!/usr/bin/env python3
"""Install a user-owned browser-compatible HTML game build into local Arcade."""
from pathlib import Path
from html import escape
import argparse, shutil, sys, zipfile

ROOT=Path(__file__).resolve().parent
def install(game, input_path):
    source=Path(str(input_path).strip().strip('"'))
    dest=ROOT/"games"/game/"installed"
    if not source.exists():raise ValueError("File or folder not found: "+str(source))
    if dest.exists():shutil.rmtree(dest)
    dest.mkdir(parents=True,exist_ok=True)
    if source.is_dir():
        for item in source.rglob("*"):
            if item.is_symlink():raise ValueError("Symlinks cannot be imported")
            relative=item.relative_to(source);target=dest/relative
            if item.is_dir():target.mkdir(parents=True,exist_ok=True)
            elif item.is_file():target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(item,target)
    else:
        with zipfile.ZipFile(source) as archive:
            members=[m for m in archive.infolist() if not m.is_dir()]
            if len(members)>10000 or sum(m.file_size for m in members)>2_500_000_000:raise ValueError("Archive too large")
            for member in members:
                relative=Path(member.filename.replace("\\","/"))
                if relative.is_absolute() or ".." in relative.parts or ":" in str(relative):raise ValueError("Unsafe archive path")
                if ((member.external_attr >> 16)&0o170000)==0o120000:raise ValueError("Symlinks cannot be imported")
                target=dest/relative;target.parent.mkdir(parents=True,exist_ok=True)
                with archive.open(member) as src,target.open("wb") as out:shutil.copyfileobj(src,out)
    entries=list(dest.rglob("*.html"))+list(dest.rglob("*.htm"))
    if not entries:raise ValueError("No HTML page found. Native .exe / .win files cannot run directly in a browser.")
    priorities={"index.html":0,"onefile.html":1,"index.htm":2,"play.html":3}
    entry=min(entries,key=lambda p:(priorities.get(p.name.lower(),4),len(p.relative_to(dest).parts)))
    href="./installed/"+entry.relative_to(dest).as_posix()
    target=ROOT/"games"/game/("PLAY_UNDERTALE_MODES.html" if game=="undertale" else "LAUNCH_DELTARUNE.html")
    name=game.upper()
    target.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url='+escape(href,quote=True)+'"></head><body><p>Opening your '+name+' browser build. <a href="'+escape(href,quote=True)+'">Play</a></p></body></html>',encoding="utf-8")
    print("[DONE]",name,"installed at",href)
    print("[NOTE] Only HTML5 browser-compatible builds are supported.")
if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("game",choices=["undertale","deltarune"])
    a.add_argument("source",nargs="?")
    x=a.parse_args()
    try:install(x.game,x.source or input("Path to your browser game ZIP / folder: "))
    except Exception as exc:print("[ERROR]",exc);sys.exit(1)
