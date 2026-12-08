#!/usr/bin/env python3
"""Build Arcade v2 public bundle from licence-preserving upstream source."""
import io, json, re, shutil, urllib.request, zipfile, os, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
DIST=Path("dist")
APP=DIST/"Arcade"
GAMES=APP/"games"
SOURCES=[
 ("arcade100","NnopponS/100-games"),
 ("html100","shendds/100htmlgameshub"),
 ("arcadia","JeffreyHamilton6399/arcadia"),
 ("retro","prateek121/90s-games"),
 ("hexgl","BKcore/HexGL"),
 ("pacman","platzhersh/pacman-canvas"),
 ("hextris","Hextris/hextris"),
 ("clumsy","ellisonleao/clumsy-bird"),
 ("darkroom","doublespeakgames/adarkroom"),
 ("tetris","jakesgordon/javascript-tetris"),
 ("asteroids","dmcinnes/HTML5-Asteroids")
]
ONLINE=[
 ("Smash Karts","https://smashkarts.io/","Racing"),
 ("Bloxd.io","https://bloxd.io/","Action"),
 ("Narrow One","https://narrow.one/","Action"),
 ("Sandspiel","https://sandspiel.club/","Puzzle"),
 ("Arras.io","https://arras.io/","Action"),
 ("Skribbl.io","https://skribbl.io/","Puzzle"),
 ("Territorial.io","https://territorial.io/","Strategy")
]
def get(url):
    headers={"User-Agent":"Arcade-v2-release-builder","Accept":"application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"):headers["Authorization"]="Bearer "+os.environ["GH_TOKEN"]
    request=urllib.request.Request(url,headers=headers)
    with urllib.request.urlopen(request,timeout=90) as response:return response.read()
def upstream(label,repo):
    info=json.loads(get("https://api.github.com/repos/"+repo))
    branch=info["default_branch"]
    data=get("https://codeload.github.com/"+repo+"/zip/refs/heads/"+branch)
    folder=GAMES/label
    folder.mkdir(parents=True,exist_ok=True)
    count=0
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for f in archive.infolist():
            fields=f.filename.split("/",1)
            if len(fields)!=2 or not fields[1]:continue
            path=Path(fields[1])
            if path.is_absolute() or ".." in path.parts:raise ValueError("Unsafe ZIP path: "+f.filename)
            dst=folder/path
            if f.is_dir():dst.mkdir(parents=True,exist_ok=True);continue
            dst.parent.mkdir(parents=True,exist_ok=True)
            with archive.open(f) as source,dst.open("wb") as out:shutil.copyfileobj(source,out)
            count+=1
    print("[SOURCE]",repo,count,"files")
    return folder
def label(slug):
    return re.sub(r"^\d{2,3}-","",slug).replace("-"," ").replace("_"," ").title().replace("Pacman","Pac-Man")
def genre(title):
    txt=title.lower()
    words={"Puzzle":"2048 puzzle sudoku chess checkers solitaire memory match quiz word maze tetris slide hangman minesweeper connect reversi battleship","Racing":"car road race drift track slope runner helicopter","Sports":"ball archery basket bowling darts golf pool tennis fishing","Action":"shoot fighter invader asteroid sniper battle defence missile survivor","Platformer":"platform jump geometry parkour gravity doodle"}
    for kind,keywords in words.items():
        if any(x in txt for x in keywords.split()):return kind
    return "Arcade"
manifest=[]
def add(page,collection,name=None):
    title=name or label(page.parent.name if page.name=="index.html" else page.stem)
    manifest.append({"id":"local-"+str(len(manifest)),"name":title,"path":page.relative_to(APP).as_posix(),"category":genre(title),"source":collection,"external":False})
def main():
    if DIST.exists():shutil.rmtree(DIST)
    GAMES.mkdir(parents=True)
    sources={label:upstream(label,repo) for label,repo in SOURCES}
    subprocess.run([sys.executable,str(HERE/"repair_legacy.py"),str(GAMES)],check=True)
    for p in sorted(sources["arcade100"].glob("[0-9]*-*/index.html")):add(p,"Arcade 100")
    assert len(manifest)==100,("Arcade 100",len(manifest))
    for p in sorted(sources["html100"].glob("games/[0-9]*-*/index.html")):add(p,"HTML 100")
    assert len(manifest)==200,("HTML 100",len(manifest))
    for p in sorted(sources["arcadia"].glob("games/*/index.html")):add(p,"Arcadia")
    assert len(manifest)==228,("Arcadia",len(manifest))
    for p in sorted(sources["retro"].glob("games/*.html")):add(p,"Retro Collection")
    assert len(manifest)==342,("Retro Collection",len(manifest))
    singles=[("hexgl","HexGL","index.html"),("pacman","Pac-Man Canvas","index.htm"),("hextris","Hextris","index.html"),("clumsy","Clumsy Bird","index.html"),("darkroom","A Dark Room","index.html"),("tetris","Tetris Classic","index.html"),("asteroids","Asteroids Classic","index.html")]
    for key,title,index in singles:
        path=sources[key]/index
        if not path.exists():raise FileNotFoundError(path)
        add(path,"Standalone",title)
    assert len(manifest)==349,("Local total",len(manifest))
    for title,url,cat in ONLINE:
        manifest.append({"id":"online-"+str(len(manifest)),"name":title,"path":url,"category":cat,"source":"Online","external":True})
    assert len(manifest)==356
    optional_games=[
      ("undertale","UNDERTALE","PLAY_UNDERTALE_MODES.html","https://undertale.com/"),
      ("deltarune","DELTARUNE","LAUNCH_DELTARUNE.html","https://deltarune.com/")
    ]
    for key,name,entry,official in optional_games:
        folder=GAMES/key
        folder.mkdir(parents=True,exist_ok=True)
        page=folder/entry
        page.write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+name+''' | Arcade setup</title><style>body{margin:10vh auto;max-width:700px;padding:28px;background:#111b18;color:#f2f8f2;font-family:system-ui;line-height:1.65}section{border:1px solid #4a6b57;background:#21332a;padding:24px;border-radius:14px}h1{font-size:34px;margin:8px 0}code{background:#101b15;padding:4px;border-radius:4px}a{color:#b6e5c5}small{color:#acc1b1}</style></head><body><section><small>ARCADE / OPTIONAL LOCAL GAME</small><h1>'''+name+''' isn't installed yet</h1><p>This public release cannot include commercial '''+name+''' assets. You can add your own legally obtained, browser-compatible version to Arcade.</p><ol><li>Obtain a permitted HTML5/browser build.</li><li>In the Arcade folder, run <code>SETUP_'''+name+'''.bat</code>.</li><li>Choose the game's extracted folder or ZIP. Reopen Arcade and select '''+name+'''.</li></ol><p><small>Native Windows executables and GameMaker .win data cannot run directly as HTML pages.</small></p><a href="'''+official+'''" target="_blank" rel="noopener">Official '''+name+''' website</a></section></body></html>''',encoding="utf-8")
        manifest.append({"id":"optional-"+key,"name":name,"path":page.relative_to(APP).as_posix(),"category":"RPG","source":"Bring Your Own","external":False,"optional":True})
    assert len(manifest)==358
    manifest_json=json.dumps(manifest,ensure_ascii=False,separators=(",",":"))
    (APP/"manifest.json").write_text(manifest_json,encoding="utf-8")
    (APP/"manifest.js").write_text("window.ARCADE_MANIFEST="+manifest_json+";\n",encoding="utf-8")
    for source,dest in [("site.html","index.html"),("site.css","site.css"),("site.js","site.js"),("password-gate.js","password-gate.js")]:
        shutil.copy2(HERE/source,APP/dest)
    assert (APP/"manifest.js").stat().st_size>10000
    assert 'src="manifest.js"' in (APP/"index.html").read_text(encoding="utf-8"), "Manifest script missing from HTML"
    assert len(json.loads((APP/"manifest.json").read_text(encoding="utf-8")))==358
    print("[CHECK] 358 entries available (349 self-hosted, 7 online, 2 optional user-installed)")
    shutil.copy2(HERE/"INSTALL_BROWSER_GAME.py",APP/"INSTALL_BROWSER_GAME.py")
    for name in ("UNDERTALE","DELTARUNE"):
        (APP/("SETUP_"+name+".bat")).write_text('@echo off\r\ncd /d "%~dp0"\r\nwhere py >nul 2>nul && (py -3 INSTALL_BROWSER_GAME.py '+name.lower()+' & pause & exit /b)\r\npython INSTALL_BROWSER_GAME.py '+name.lower()+'\r\npause\r\n')
    (APP/"START_ARCADE.bat").write_text('@echo off\r\ncd /d "%~dp0"\r\nstart "" "http://localhost:8000/"\r\npy -3 -m http.server 8000\r\npause\r\n')
    (APP/"README.md").write_text("Arcade v2.2 public edition - 358 entries: 349 bundled games, 7 external links, 2 optional install cards (UNDERTALE & DELTARUNE). The original game packs and their licences are preserved. No UNDERTALE or DELTARUNE commercial game assets are distributed. To supply a browser-compatible game build that you are entitled to use, run SETUP_UNDERTALE.bat or SETUP_DELTARUNE.bat. Start Arcade with START_ARCADE.bat or python -m http.server 8000.\n")
    zipname=DIST/"Arcade_v2_2_Public.zip"
    with zipfile.ZipFile(zipname,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as archive:
        for p in APP.rglob("*"):
            if p.is_file():archive.write(p,Path("Arcade")/p.relative_to(APP))
    print("[DONE] 358 entries; release zip:",zipname,"bytes",zipname.stat().st_size)
if __name__=="__main__":main()
