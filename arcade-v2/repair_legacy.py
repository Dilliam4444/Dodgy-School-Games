#!/usr/bin/env python3
"""Targeted browser startup fixes for 17 affected game files; source licences retained."""
from pathlib import Path
import re,sys
GAMES=(Path(sys.argv[1]) if len(sys.argv)>1 else Path("dist/Arcade/games")).resolve()
changed=[]
def patch(sub,old,new):
    path=GAMES/sub
    data=path.read_text(encoding="utf-8")
    if data.count(old)!=1:raise AssertionError("Patch target differs: "+str(path)+" (matches "+str(data.count(old))+")")
    path.write_text(data.replace(old,new),encoding="utf-8")
    changed.append(str(sub))
def final(sub,from_line,to_line):
    patch(sub,"        "+from_line+"\n    </script>","        "+to_line+"\n    </script>")
for slug in ("01-snake","03-breakout","05-space-invaders","06-pac-man","07-frogger","08-asteroids","09-flappy-bird","10-dino-runner"):
    final("html100/games/"+slug+"/index.html","draw();","init(); draw();")
final("html100/games/04-tetris/index.html","drawBoard(); drawPreview();",
      "board = newBoard(); score = 0; lines = 0; level = 1; piece = randPiece(); next = randPiece(); drawBoard(); drawPreview();")
final("html100/games/81-platformer/index.html","draw();",
      "score = 0; lives = 3; level = 1; mkLevel(level); draw();")
for slug in ("73-crazy-eights","74-uno"):
    path=GAMES/"html100/games"/slug/"index.html"
    data=path.read_text(encoding="utf-8")
    m=re.search(r"(<script>)([\s\S]*?)(</script>)",data)
    if not m:raise AssertionError("No inline script: "+slug)
    source=m.group(2)
    if "let deck, you, cpu, top," not in source:raise AssertionError("Card variable not found: "+slug)
    updated=re.sub(r"(?<![\w.\-])top(?![\w\-])","pileTop",source)
    path.write_text(data[:m.start(2)]+updated+data[m.end(2):],encoding="utf-8")
    changed.append(slug)
for slug in ("geometrydash","run3","slope"):
    patch("arcadia/games/"+slug+"/index.html","loop();\n})();",
          "reset(); running = false; stEl.classList.remove('hide'); loop();\n})();")
patch("arcadia/games/doodlejump/index.html","  resize();\n  // Show idle frame",
      "  resize();\n  initWorld(); // Populate first frame without starting play.\n  // Show idle frame")
patch("arcadia/games/pacman/index.html","if(dist>bd){bd=dist;best=d;}});",
      "if(dist>bd){bd=dist;best=d;}}});")
assert len(changed)==17,len(changed)
print("[PATCH] Corrected 17 previously failing browser game scripts")
