import pygame
from pygame import *
from sys import exit
from interface.scream import *
from interface.telas import *
from classes.player import Player
from classes.camera import Camera
from classes.npcs import Casaveis, NPC
from classes.inventary import Inventario
from classes.inimigos import Inimigo
from classes.combat import Combate

pygame.init()

menu = Menu()
estado = "menu"

while True:
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            exit()

        if estado == "menu":
            if event.type == KEYDOWN and event.key == K_SPACE:
                todas_sprites = Camera()
                grupo_npcs = pygame.sprite.Group()

                player = Player()
                todas_sprites.add(player)
                combate = Combate()
                inventario = Inventario()

                imagem_npc = pygame.image.load(
                    'sprites/rich_npc down.png'
                ).convert_alpha()

                imagem_npc = pygame.transform.scale(
                    imagem_npc,
                    player.image.get_size()
                )

                falas_rica = [
                    "Olá! Meu pai é o maior comerciante da cidade.",
                    "Adoro joias que brilham como o sol...",
                    "Um anel de ouro com rubi seria perfeito para mim."
                ]

                rich_npc = Casaveis(
                    nome="Filha do comerciante",
                    posicao=(player.rect.x + 100, player.rect.y),
                    grupo=[todas_sprites, grupo_npcs],
                    imagem=imagem_npc,
                    dialogos_dicas=falas_rica,
                    anel_correto="Anel de Ouro com Rubi",
                    fala_casamento="É perfeito! Eu aceito me casar com você!",
                    fala_rejeicao="Oh... esse não é o anel certo para mim."
                )

                estado = "jogo"

        elif estado == "jogo":
            inventario.eventos(event)

            if event.type == KEYDOWN and event.key == K_SPACE:
                combate.atacar(Inimigo)

            if event.type == KEYDOWN and event.key == K_e:
                for npc in grupo_npcs:
                    if npc.esta_perto(player.rect):
                        fala = npc.conversar()
                        print(fala)
                        break

    if estado == "menu":
        menu.desenhar(tela)

    elif estado == "jogo":
        tela.fill((0, 0, 0))

        todas_sprites.update()
        todas_sprites.custom_draw(player)

        inventario.desenhar(tela)

    pygame.display.update()
    tempo.tick(FPS)
