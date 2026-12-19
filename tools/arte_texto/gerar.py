"""Gera, numa pasta de revisão, os heróis e os ícones desenhados em texto.

python gerar.py <pasta_de_saida>   (requer Pillow)

Não escreve no cliente: comparados no tamanho real do jogo (62×74 e 64×64), os
originais pintados têm mais detalhe e ficaram em uso. Esta pasta serve para
esboçar itens novos e comparar antes de substituir qualquer arte.
Os encaixes das mãos do cliente vêm de tools/encaixes/medir_maos.py.
"""
import sys
from pathlib import Path
import herois
import itens

saida = Path(sys.argv[1])
(saida / 'herois').mkdir(parents=True, exist_ok=True)
for nome, partes in {
    'hero_unarmed_detailed.png': herois.PARTES_BASE,
    'hero_warrior.png': herois.GUERREIRO_PLACAS,
    'hero_archer.png': herois.ARQUEIRO_SINO,
}.items():
    img, _ = herois.atlas(partes)
    img.save(saida / 'herois' / nome)
for caminho, (modelo, paleta) in itens.ITENS.items():
    destino = saida / 'itens' / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    itens.desenhar(modelo, paleta).save(destino)
print('esboços gravados em', saida)
