import pygame
from pygame import *
from sys import exit
from interface.scream import *
from classes.player import Player
from classes.camera import Camera
from classes.npcs import Casaveis

pygame.init()

todas_sprites = Camera()

player = Player()
todas_sprites.add(player)

imagem_npc = pygame.image.load(
    'sprites/rich_npc down.png'
).convert_alpha()
imagem_npc = pygame.transform.scale(
    imagem_npc,
    player.image.get_size()
)

rich_npc = Casaveis(
    "Filha do comerciante",
    (player.rect.x + 100, player.rect.y),
    todas_sprites,
    imagem_npc
)

while True:
    for event in pygame.event.get():
        if event.type==QUIT:
            pygame.quit()
            exit()
        
            
    tela.fill((0,0,0))
    todas_sprites.update()
    todas_sprites.custom_draw(player)

    pygame.display.update()
    tempo.tick(FPS)