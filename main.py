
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

    clock = pygame.time.Clock()

    for event in pygame.event.get():

        if event.type == QUIT:
            pygame.quit()
            exit()

        # MENU
        if estado == "menu":

            if event.type == KEYDOWN and event.key == K_SPACE:

                todas_sprites = Camera()
                grupo_npcs = pygame.sprite.Group()

                # PLAYER
                player = Player(tamanho_na_tela=(90, 90))
                todas_sprites.add(player)

                # COMBATE
                combate = Combate()
                print("COMBATE:", combate)
                print("TIPO:", type(combate))
                print("MÉTODO:", combate.atacar)

                # INIMIGO
                inimigo = Inimigo(player)
                todas_sprites.add(inimigo)

                # INVENTARIO
                inventario = Inventario()

                # IMAGEM DO NPC
                imagem_npc = pygame.image.load(
                    'assets/sprites/rich_npc down.png'
                ).convert_alpha()

                falas_rica = [
                    "Olá! Meu pai é o maior comerciante da cidade.",
                    "Adoro joias que brilham como o sol...",
                    "Um anel de ouro com rubi seria perfeito para mim."
                ]

                # POSIÇÃO DO NPC
                posicao_npc = (
                    player.rect.x + 100,
                    player.rect.y
                )

                # CRIAÇÃO DO NPC
                rich_npc = Casaveis(
                    nome="Filha do comerciante",
                    posicao=posicao_npc,
                    grupo=[todas_sprites, grupo_npcs],
                    imagem=imagem_npc,
                    dialogos_dicas=falas_rica,
                    anel_correto="Anel de Ouro com Rubi",
                    fala_casamento="É perfeito! Eu aceito me casar com você!",
                    fala_rejeicao="Oh... esse não é o anel certo para mim."
                )

                # AJUSTA O TAMANHO DO NPC
                rich_npc.image = pygame.transform.scale(
                    imagem_npc,
                    player.tamanho
                )

                rich_npc.rect = rich_npc.image.get_rect(
                    topleft=posicao_npc
                )

                estado = "jogo"

        # JOGO
        elif estado == "jogo":

            inventario.eventos(event)

            # ATAQUE COM BOTÃO ESQUERDO DO MOUSE
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                combate.atacar(inimigo)

            # CONVERSAR COM NPC
            if event.type == KEYDOWN and event.key == K_e:

                for npc in grupo_npcs:

                    if npc.esta_perto(player.rect):
                        fala = npc.conversar()
                        print(fala)
                        break

    # DESENHO
    if estado == "menu":

        menu.desenhar(tela)

    elif estado == "jogo":

        tela.fill((0, 0, 0))

        todas_sprites.update(dt)

        todas_sprites.custom_draw(player)

        inventario.desenhar(tela)

    pygame.display.update()
    dt = clock.tick(FPS) / 1000
