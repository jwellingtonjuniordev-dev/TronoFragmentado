"""Bundle the output of gallery.gd for offline review. Run with the capture directory."""
from pathlib import Path
from base64 import b64encode
import sys

panels = [
    ('classes','Classes','O conjunto do Sino Partido','Guerreiro, Arqueiro e Mago em quatro direções. O estúdio chama o mesmo desenho usado no mapa e na Cripta, em escala dupla.'),
    ('city','Praça','Moradores de Valedouro','Tessa e o Ferreiro têm novos desenhos. Bento identifica o armazém. Mira recebe os pedidos de fundação de guildas junto à casa azul.'),
    ('npc','Campanha','Halen e Elira','Elira aparece junto à estrada e Halen junto ao mercado. Cada um dos seis moradores tem uma animação própria em repouso.'),
    ('forest','Baús','Dois estados, uma medida','Compare o baú aberto à esquerda com o fechado à direita. As duas imagens agora ocupam 52 × 39 pixels, com os pés na mesma altura relativa.'),
    ('forge','Ferreiro','O resultado de cada receita','A forja mostra a imagem do produto, a chance de sucesso e os materiais. As 30 receitas usam os ícones do inventário.'),
    ('stats','Atributos','Distribuição por classe','Em O, confirme para aplicar todos os pontos disponíveis ou continue usando +. Cada cinco pontos dão três ao atributo principal, um à vitalidade e um à agilidade.'),
    ('history','Missões','Um registo das entregas','Em F4, escolha Histórico de aventura. Este exemplo mostra sete conclusões. Entregas pendentes ficam fora da lista.'),
    ('bag','Mochila','Escolha o que deixar','Na mochila, use Shift + clique esquerdo sobre uma unidade e confirme. Para um item equipado, retire-o primeiro.'),
    ('drop','Chão','Coleta pública','Y recolhe o item mais próximo. Qualquer herói ao alcance pode ficar com o item e as suas melhorias. Os objetos permanecem no banco local até à coleta.'),
    ('chat','Chat','Conversas em quatro canais','F5 abre a janela. Mundial alcança todos os heróis online. NPC reúne diálogos e dicas locais. Grupo usa a dupla ativa. Amigo envia uma mensagem privada pelo nome. Conversa ilustrativa.'),
    ('guild','Guildas','O registo de Mira','Use F6 perto de Mira (780, 290) para fundar uma guilda. O registo é persistente. Convites e cargos ficam para outra etapa.')
]
page = """<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Valedouro · Antes e depois</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#e8e9df;background:#0d191b;font:16px/1.5 system-ui}main{max-width:1510px;margin:auto;padding:3vw}
header,footer,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header,footer{font-size:13px;letter-spacing:.08em;color:#9bb6af}header{border-bottom:1px solid #37504e;padding-bottom:15px}
b,em{color:#eac681;font-style:normal}h1{font:normal clamp(31px,4vw,55px)/1.08 Georgia;margin:25px 0 16px}
nav{display:flex;gap:7px;flex-wrap:wrap;margin:15px 0 22px}button{background:#1b3032;color:#deebe6;border:1px solid #365251;padding:9px 13px;border-radius:6px;cursor:pointer;font:inherit;font-size:14px}
button:hover,button:focus-visible{border-color:#f6cb80}button[aria-pressed=true]{background:#e5c181;color:#112225}
section{display:none}section.active{display:block}figure{margin:0;min-width:0}figcaption{padding:9px 14px;background:#1a3033;letter-spacing:.1em;font-size:12px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}img{width:100%;display:block;cursor:zoom-in;image-rendering:pixelated}p{color:#bbcdc8;max-width:86ch;margin:0 0 22px}
footer{padding-top:18px;letter-spacing:0}dialog{border:1px solid #b39460;background:#152729;color:white;padding:8px;width:min(96vw,1200px)}dialog img{max-height:82vh;object-fit:contain;cursor:zoom-out}dialog::backdrop{background:#041013ed}
@media(max-width:780px){.pair{grid-template-columns:1fr}main{padding:16px}nav{gap:4px}button{padding:7px 9px}}
</style><main><header><b>CRÓNICAS DO TRONO FRAGMENTADO</b><span>VALEDOURO　 /　ENSAIO LOCAL　 ·　 1.1.0.8.9</span></header>
<nav aria-label="Comparações">"""
root = Path(sys.argv[1])
for i,(_,label,*_) in enumerate(panels):
    page += f'<button onclick="show({i})" aria-pressed="{str(i==0).lower()}">{label}</button>'
page += '</nav>'
for i,(key,label,title,desc) in enumerate(panels):
    page += f'<section class="{"active" if i==0 else ""}"><h1>{title}</h1><p>{desc}</p><div class="pair">'
    for prefix,name in [('old','Antes　 /　1.1.0.8.8'),('new','Depois　 /　1.1.0.8.9')]:
        src = b64encode((root/f'{prefix}{key}.png').read_bytes()).decode()
        page += f'<figure><figcaption>{name}</figcaption><img tabindex="0" role="button" alt="Ampliar {label} · {name}" src="data:image/png;base64,{src}"></figure>'
    page += '</div></section>'
page += """<footer><span>Capturas do Godot 4.7.2 com dados de demonstração e cliente offline. Clique numa imagem para ampliar.</span>
<div class="row"><button onclick="show(pos-1)" aria-label="Anterior">←</button><em id="count"></em><button onclick="show(pos+1)" aria-label="Seguinte">→</button></div></footer>
<dialog id="zoom"><button onclick="zoom.close()">Fechar ×</button><img alt="Detalhe" onclick="zoom.close()"></dialog></main>
<script>
let pos=0;const slides=[...document.querySelectorAll('section')],tabs=[...document.querySelectorAll('nav button')],zoom=document.getElementById('zoom');
function show(n){pos=(n+slides.length)%slides.length;slides.forEach((s,i)=>{s.classList.toggle('active',i===pos);tabs[i].setAttribute('aria-pressed',i===pos)});document.getElementById('count').textContent=(pos+1)+' / '+slides.length}
for(const img of document.querySelectorAll('figure img')){img.onclick=()=>{zoom.querySelector('img').src=img.src;zoom.showModal()};img.onkeydown=e=>{if(e.key==='Enter')img.click()}}
document.onkeydown=e=>{if(!zoom.open && ['ArrowRight','ArrowLeft'].includes(e.key))show(pos+(e.key==='ArrowRight'?1:-1))};show(0)
</script></html>"""
(root/'index.html').write_text(page,encoding='utf-8')
