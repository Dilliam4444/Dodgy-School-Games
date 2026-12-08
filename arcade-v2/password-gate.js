/* A browser-only convenience lock. Not secure authentication. */
(()=>{
"use strict";
const hash="b2e727cae050507beace705e54e4ef97d5757068cb8ae48edd3ae127823ae7e9";
const style=document.createElement("style");
style.textContent=".rpg-gate[hidden]{display:none!important}.rpg-gate{position:fixed;inset:0;z-index:10000;background:#05100edb;backdrop-filter:blur(8px);display:flex;justify-content:center;align-items:center;padding:18px}.rpg-box{background:#1d2a25;color:#f4f8f4;border:1px solid #537562;border-radius:15px;padding:25px;width:min(430px,100%);box-shadow:0 20px 65px #0009;font-family:system-ui,sans-serif}.rpg-top{display:flex;justify-content:space-between;align-items:center;color:#a5ceae;font-size:11px;font-weight:700;letter-spacing:1px}.rpg-top button{background:#304439;color:white;border:1px solid #5a755f;border-radius:6px;font-size:23px;cursor:pointer}.rpg-box h2{font-size:25px;margin:22px 0 8px;letter-spacing:-.5px}.rpg-box p{color:#b5cab8;font-size:12px;line-height:1.65}.rpg-box label{font-size:10px;font-weight:800;letter-spacing:1.1px;color:#c2ddc9;display:block;margin:20px 0 8px}.rpg-box input{box-sizing:border-box;width:100%;padding:13px 12px;background:#0d1813;color:white;border:1px solid #627766;border-radius:8px;font-size:14px}.rpg-buttons{display:flex;gap:10px;margin-top:20px}.rpg-buttons button{flex:1;border-radius:7px;border:1px solid #63796a;padding:12px 8px;background:#32493a;color:white;font-weight:700;cursor:pointer}.rpg-buttons button[type=submit]{background:#c8e8d2;color:#213b29}.rpg-error{color:#ffb7a9!important}.rpg-note{border-top:1px solid #45604d;padding-top:12px;margin-top:20px!important;color:#91ac98!important}";
document.head.appendChild(style);
const box=document.createElement("div");
box.id="rpgGate";box.className="rpg-gate";box.hidden=true;
box.innerHTML='<section class="rpg-box" role="dialog" aria-modal="true" aria-labelledby="rpgTitle"><div class="rpg-top"><span>ARCADE / PRIVATE GAME</span><button type="button" id="rpgClose" aria-label="Close">×</button></div><h2 id="rpgTitle">Unlock game</h2><p>Enter the password to open this game.</p><form id="rpgForm"><label for="rpgPassword">ACCESS PASSWORD</label><input id="rpgPassword" type="password" required autocomplete="off" autocapitalize="none" spellcheck="false" placeholder="Enter password"><p class="rpg-error" id="rpgError" role="alert" hidden>Incorrect password.</p><div class="rpg-buttons"><button type="button" id="rpgCancel">Cancel</button><button type="submit" id="rpgSubmit">Unlock &amp; play</button></div></form><p class="rpg-note">These commercial game files are not included in the public download. Unlocking opens the local installation page until your own browser-compatible game files have been installed.</p></section>';
const get=id=>box.querySelector("#"+id);
let result=null,previous=null,busy=false;
function close(ok){const fn=result;result=null;box.hidden=true;get("rpgPassword").value="";get("rpgError").hidden=true;if(!ok&&previous&&previous.isConnected)previous.focus();if(fn)fn(ok);}
window.ARCADE_PASSWORD_GATE={open(name){
 if(!box.isConnected)document.body.appendChild(box);
 if(result)close(false);
 previous=document.activeElement;get("rpgTitle").textContent="Unlock "+name;box.hidden=false;
 get("rpgError").hidden=true;get("rpgPassword").value="";
 requestAnimationFrame(()=>get("rpgPassword").focus());
 return new Promise(resolve=>result=resolve);
}};
get("rpgClose").onclick=()=>close(false);
get("rpgCancel").onclick=()=>close(false);
box.onclick=e=>{if(e.target===box)close(false)};
get("rpgPassword").oninput=()=>get("rpgError").hidden=true;
get("rpgForm").onsubmit=async e=>{
 e.preventDefault();if(busy)return;busy=true;get("rpgSubmit").disabled=true;
 try{
  if(!crypto.subtle)throw Error("Please run START_ARCADE.bat.");
  const digest=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(get("rpgPassword").value));
  const actual=Array.from(new Uint8Array(digest),c=>c.toString(16).padStart(2,"0")).join("");
  if(actual===hash)close(true);else{get("rpgError").hidden=false;get("rpgPassword").select()}
 }catch(error){get("rpgError").textContent=String(error.message);get("rpgError").hidden=false}
 finally{busy=false;get("rpgSubmit").disabled=false}
};
document.addEventListener("keydown",e=>{if(!box.hidden&&e.key==="Escape"){e.preventDefault();e.stopImmediatePropagation();close(false)}},true);
})();
