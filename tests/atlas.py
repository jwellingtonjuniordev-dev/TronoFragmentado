"""Package the two Godot overviews from expedition_gallery.gd as an offline atlas."""
import base64
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'server'))
from chronicle import TRAILS

directory = Path(sys.argv[1])
images = ['data:image/png;base64,'+base64.b64encode((directory/(name+'.png')).read_bytes()).decode() for name in ('vale','serra')]
html = '''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Atlas de Valedouro · Crónicas do Trono Fragmentado</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#101d20;color:#ebe6d4;font:16px/1.5 system-ui}main{width:min(1480px,96%);margin:0 auto}
header,nav,.tools{display:flex;align-items:center;gap:8px;flex-wrap:wrap}header{justify-content:space-between;padding:18px 0;border-bottom:1px solid #3e4d4a}
b,small{font-size:12px;letter-spacing:.14em;color:#edce8f}button{background:#1c3133;color:#dce7dc;border:1px solid #44605c;padding:9px 14px;font:inherit;border-radius:6px;cursor:pointer}button:hover,button:focus-visible{border-color:#f6cb80}button[aria-pressed=true]{color:#102025;background:#e8c580}
article{display:grid;grid-template-columns: minmax(0,1fr) 295px;gap:24px;margin:22px 0}
h1{font:normal 40px/1.1 Georgia;margin:12px 0}p{color:#bfd1ca}
#view{position:relative;overflow:auto;align-self:start;max-height:80vh;outline:1px solid #8e815c;border-radius:6px}
#scene{position:relative;width:100%;aspect-ratio:1800/1160;cursor:crosshair}img,svg{width:100%;height:100%;position:absolute;inset:0;display:block}
#scene.zoom{width:1800px}hr{border:0;border-bottom:1px solid #405352;margin:18px 0}
output{display:block;color:#ffdc95;margin-top:12px}aside{min-width:0}footer{color:#a7b9b2;font-size:13px;padding:0 0 25px}
@media(max-width:850px){article{grid-template-columns:1fr;gap:14px}h1{font-size:32px}button{font-size:14px}header{padding:10px 0}main{width:93%}#view{max-height:65vh}}
</style>
<main><header><b>CRÓNICAS DO TRONO FRAGMENTADO　 /　 ATLAS</b>
<nav><button onclick="selectMap(0)">Vale das Brumas</button><button onclick="selectMap(1)">Serra do Eco</button></nav></header>
<article><div id="view"><div id="scene"><img alt="Mapa panorâmico da expedição" id="land"><svg viewBox="0 0 1800 1160" aria-hidden="true">
<polyline id="shade" stroke="#1b3532" fill="none" stroke-width="16" stroke-linejoin="round"/>
<polyline id="line" stroke="#ffe199" fill="none" stroke-width="8" stroke-linejoin="round" stroke-dasharray="14 9"/>
<circle cx="240" cy="918" r="20" stroke="#173b3b" fill="#80ffdd" stroke-width="7"/>
<path d="M1560 204l26 26-26 26-26-26Z" fill="#ffc352" stroke="#513421" stroke-width="7"/>
<circle id="pin" r="13" fill="white" stroke="#173b3b" stroke-width="6"/></svg></div></div>
<aside><small id="rep"></small><h1></h1><p id="story"></p><b id="reward"></b><hr>
<div class="tools"><button id="go" onclick="route(6,0)">Traçar rota</button><button id="zoom">Ampliar</button></div>
<output aria-live="polite"></output><p>O círculo verde marca a chegada de Valedouro. Clique numa estrada para traçar o caminho até ela. O losango dourado marca o destino.</p>
</aside></article><footer>Prévia local · 1.1.0.8.11　 /　 Cenários renderizados pelo Godot. O atlas não altera o progresso do jogo.</footer></main>
<script>
const maps=MAPDATA, images=IMAGEDATA, $=s=>document.querySelector(s);
let rows;
function selectMap(i){
 const [title,grid,item]=maps[i];rows=grid;
 document.querySelectorAll('nav button').forEach((el,k)=>el.setAttribute('aria-pressed',k===i));
 $('#land').src=images[i];$('h1').textContent=title;
 $('#rep').textContent='EXPEDIÇÃO 0'+(i+1)+'　 /　 REPUTAÇÃO '+(i?15:10);
 $('#story').textContent=i?'Elira ouviu um sino sob a serra. Siga a estrada entre o campanário e os chalés até encontrar o cristal. Os Vigias do Sino usam a gema lapidada em O último toque.':'Halen precisa selar a ponte antes da chuva. Atravesse o rio e procure o salgueiro que produz a resina lunar. A Liga dos Artesãos usa o elixir em A ponte de âmbar.';
 $('#reward').textContent=item+' · +5 reputação';
 $('#view').scrollTo(0,0);route(0,4)
}
function route(x,y){
 let q=[[[0,4]]],seen=new Set();
 while(q.length){
 let p=q.shift(),[a,b]=p.at(-1),k=a+','+b;
 if(seen.has(k)||!rows[b]?.[a]||rows[b][a]==='#')continue;
 seen.add(k);
 if(a===x&&b===y){
 const coords=p.map(([u,v])=>[240+220*u,230+172*v]);
 for(const el of ['#line','#shade'])$(el).setAttribute('points',coords.join(' '));
 $('#pin').setAttribute('cx',coords.at(-1)[0]);$('#pin').setAttribute('cy',coords.at(-1)[1]);
 $('output').textContent=p.length===1?'Partida · sudoeste':(p.length-1)+' passos desde a partida';return}
 for(let [u,v] of [[1,0],[0,-1],[-1,0],[0,1]])q.push([...p,[a+u,b+v]])
 }
 $('output').textContent='Ponto fora da estrada. Escolha outro local.'
}
$('#scene').onclick=e=>{let r=$('#scene').getBoundingClientRect();route(Math.round(((e.clientX-r.left)*1800/r.width-240)/220),Math.round(((e.clientY-r.top)*1160/r.height-230)/172))};
$('#zoom').onclick=()=>{$('#zoom').textContent=$('#scene').classList.toggle('zoom')?'Ajustar':'Ampliar'};
selectMap(0)
</script></html>'''
(directory/'index.html').write_text(html.replace('MAPDATA',json.dumps([TRAILS[k] for k in ('vale','serra')])).replace('IMAGEDATA',json.dumps(images)),encoding='utf-8')
