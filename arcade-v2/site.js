"use strict";
var games=[],filter="all",category="All",query="",sort="default",active=null,paused=false;
function readSaved(key){try{var value=JSON.parse(localStorage.getItem(key)||"[]");return Array.isArray(value)?value:[]}catch(e){return []}}
var fav=new Set(readSaved("arcade-v2-favorites"));
var recent=readSaved("arcade-v2-recent");
var $=function(id){return document.getElementById(id)};
function save(){try{localStorage.setItem("arcade-v2-favorites",JSON.stringify(Array.from(fav)));localStorage.setItem("arcade-v2-recent",JSON.stringify(recent))}catch(e){console.warn("[Arcade] Favourites cannot be saved in this browser mode.")}}
function escapeText(s){return String(s).replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
var palette=[["#607a8c","#233a54"],["#b88c67","#554231"],["#769a88","#2d554c"],["#9976a8","#543b6a"],["#ae717a","#693c4d"],["#8caa71","#49623d"]];
function cards(){
 var q=query.trim().toLowerCase();
 var list=games.filter(function(g){
  if(filter==="favorites"&&!fav.has(g.id))return false;
  if(filter==="recent"&&recent.indexOf(g.id)<0)return false;
  if(filter!=="all"&&filter!=="favorites"&&filter!=="recent"&&filter!==g.source)return false;
  if(category!=="All"&&category!==g.category)return false;
  return !q||(g.name+" "+g.category+" "+g.source).toLowerCase().includes(q);
 });
 if(sort==="az")list.sort(function(a,b){return a.name.localeCompare(b.name)});
 else if(sort==="za")list.sort(function(a,b){return b.name.localeCompare(a.name)});
 else if(filter==="recent")list.sort(function(a,b){return recent.indexOf(a.id)-recent.indexOf(b.id)});
 var grid=$("gameGrid");grid.innerHTML="";
 list.forEach(function(g,i){
  var node=document.createElement("article");node.className="game-card";
  var color=palette[(games.indexOf(g)+8)%palette.length];
  var poster=document.createElement("button");poster.type="button";poster.className="poster";poster.style.setProperty("--first",color[0]);poster.style.setProperty("--second",color[1]);poster.setAttribute("aria-label","Play "+g.name);
  poster.innerHTML="<span>"+escapeText(g.optional?"INSTALL YOUR COPY":g.external?"ONLINE ↗":g.source.toUpperCase())+"</span><strong>"+escapeText(g.name)+"</strong>";
  poster.onclick=function(){play(g)};
  var star=document.createElement("button");star.className="fav"+(fav.has(g.id)?" saved":"");star.textContent=fav.has(g.id)?"♥":"♡";star.title=fav.has(g.id)?"Remove from favourites":"Add to favourites";
  star.onclick=function(){fav.has(g.id)?fav.delete(g.id):fav.add(g.id);save();cards()};poster.appendChild(star);
  var info=document.createElement("div");info.className="card-info";
  info.innerHTML="<div><strong title='"+escapeText(g.name)+"'>"+escapeText(g.name)+"</strong><small>"+escapeText(g.category)+" · "+escapeText(g.source)+"</small></div>";
  node.appendChild(poster);node.appendChild(info);grid.appendChild(node);
 });
 $("sectionCount").textContent=list.length+" game entries";$("empty").hidden=list.length!==0;
}
function showFilter(value){
 filter=value;category="All";
 document.querySelectorAll("[data-filter]").forEach(function(b){b.classList.toggle("active",b.dataset.filter===value)});
 var map={"all":"All games","favorites":"Favourites","recent":"Recently played"};
 var label=map[value]||value;
 $("sectionName").textContent=label;$("breadcrumbs").textContent="ARCADE / "+label.toUpperCase();
 $("sidebar").classList.remove("open");
 document.querySelectorAll("[data-category]").forEach(function(b){b.classList.toggle("active",b.dataset.category==="All")});
 cards();
}
function play(g,unlocked=false){
 if(g && (g.id==="optional-undertale"||g.id==="optional-deltarune") && !unlocked){
   window.ARCADE_PASSWORD_GATE.open(g.name).then(ok=>{if(ok)play(g,true)});return;
 }
 if(g.external){window.open(g.path,"_blank","noopener,noreferrer");return}
 active=g;paused=false;$("pauseCover").hidden=true;$("pauseText").textContent="Pause";
 $("player").hidden=false;$("frame").src=g.path;$("playingTitle").textContent=g.name;menu(false);
 recent=[g.id].concat(recent.filter(function(id){return id!==g.id})).slice(0,40);save();
 document.body.style.overflow="hidden";
}
function menu(open){$("gameMenu").hidden=!open;$("player").classList.toggle("menu-open",open)}
function exit(){
 menu(false);$("frame").src="about:blank";$("player").hidden=true;active=null;paused=false;$("pauseCover").hidden=true;document.body.style.overflow="";
 if(document.fullscreenElement)document.exitFullscreen().catch(function(){});
 if(filter==="recent")cards();
}
function togglePause(value){paused=value;$("pauseCover").hidden=!value;$("pauseText").textContent=value?"Resume":"Pause";menu(false)}
function init(){
 if(location.protocol==="file:"){
  var banner=document.createElement("p");
  banner.textContent="You're opening Arcade directly from a file. The game list works, but some games need the local server. Launch START_ARCADE.bat for full compatibility.";
  banner.style.cssText="margin:12px 0;padding:12px 16px;border:1px solid #536b59;border-radius:9px;background:#283a32;color:#d5f0dc;font-size:12px;line-height:1.5";
  var main=document.querySelector("main");if(main)main.insertBefore(banner,main.firstChild);
 }
 var catalogue=Array.isArray(window.ARCADE_MANIFEST)?Promise.resolve(window.ARCADE_MANIFEST):fetch("manifest.json").then(function(r){if(!r.ok)throw Error("Cannot load game manifest");return r.json()});
 catalogue.then(function(result){
  games=result;$("totalStat").textContent=games.length;$("allCount").textContent=games.length;
  var cats=["All"].concat(Array.from(new Set(games.map(function(g){return g.category}))));
  cats.forEach(function(cat){var b=document.createElement("button");b.textContent=cat;b.dataset.category=cat;b.classList.toggle("active",cat==="All");b.onclick=function(){category=cat;document.querySelectorAll("[data-category]").forEach(function(x){x.classList.toggle("active",x.dataset.category===cat)});cards()};$("chips").appendChild(b)});
  showFilter("all");console.info("[Arcade v2] Loaded",games.length,"entries");
 }).catch(function(e){$("sectionCount").textContent="Unable to load game list. Extract the ZIP fully and launch with START_ARCADE.bat.";console.error("[Arcade] Game catalogue failed:",e)});
 document.querySelectorAll("[data-filter]").forEach(function(b){b.onclick=function(){showFilter(b.dataset.filter)}});
 $("search").addEventListener("input",function(e){query=e.target.value;cards()});
 $("sort").addEventListener("change",function(e){sort=e.target.value;cards()});
 $("browseBtn").onclick=function(){$("gameGrid").scrollIntoView({behavior:"smooth",block:"start"})};
 $("navToggle").onclick=function(){$("sidebar").classList.toggle("open")};
 $("menuButton").onclick=function(){menu($("gameMenu").hidden)};
 $("closeMenu").onclick=function(){menu(false)};
 $("homeGame").onclick=exit;
 $("pauseGame").onclick=function(){togglePause(!paused)};
 $("resumeGame").onclick=function(){togglePause(false)};
 $("restartGame").onclick=function(){if(!active)return;if(confirm("Restart "+active.name+"? Unsaved progress may be lost.")){$("frame").src=active.path;togglePause(false)}};
 $("fullGame").onclick=function(){var p=$("player");if(document.fullscreenElement)document.exitFullscreen().catch(function(){});else p.requestFullscreen().catch(function(){alert("Fullscreen is unavailable in this browser")})};
 $("openTab").onclick=function(){if(active)window.open(active.path,"_blank","noopener,noreferrer")};
 $("hoverZone").onmouseenter=function(){$("menuButton").style.opacity="1";$("menuButton").style.pointerEvents="auto"};
 $("player").onmousemove=function(e){if(e.clientY<90){$("menuButton").style.opacity="1";$("menuButton").style.pointerEvents="auto"}else if($("gameMenu").hidden){$("menuButton").style.opacity="";$("menuButton").style.pointerEvents=""}};
 document.addEventListener("keydown",function(e){
  if(e.key==="/"&&$("player").hidden&&document.activeElement.tagName!=="INPUT"){e.preventDefault();$("search").focus()}
  if(e.key==="Escape"&&!$("gameMenu").hidden)menu(false);
 });
}
document.addEventListener("DOMContentLoaded",init);
