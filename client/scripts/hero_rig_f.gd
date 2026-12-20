extends RefCounted

# Encaixes da heroína (hero_heroina.png, Spritesheet Aventureira): mão da arma e mão do escudo
# por direção (frente, costas, esquerda, direita) na célula de 96×112. Medidos a olho na arte
# com tests/equip_gallery.gd; a mão não muda por quadro (as luvas ficam coladas ao corpo).
const MAO_DIR := [Vector2(29, 70), Vector2(66, 64), Vector2(40, 66), Vector2(58, 66)]
const MAO_ESQ := [Vector2(66, 70), Vector2(30, 64), Vector2(46, 64), Vector2(52, 64)]
# Aljava presa às costas, por direção.
const ALJAVA := [Vector2(62, 50), Vector2(50, 52), Vector2(58, 52), Vector2(38, 52)]
# Marcha de 8 quadros e quadro de repouso por direção (de lado, o quadro 5 tem os pés juntos).
const MARCHA := [1, 2, 3, 4, 5, 6, 7, 0]
const REPOUSO := [0, 0, 5, 5]
