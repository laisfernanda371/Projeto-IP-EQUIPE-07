
import pygame
from classes.coleta import Coletaveis


class GerenciadorColeta:

    def __init__(self, player, inventario, grupo_sprites):

        self.player = player
        self.inventario = inventario
        self.grupo_sprites = grupo_sprites

        self.grupo_coletaveis = pygame.sprite.Group()

        ingredientes = [
            {
                "nome": "colheitasol",
                "x": player.rect.x + 250,
                "y": player.rect.y + 100,
                "imagem": "assets/sprites/itensjogo/colheitasol.png"
            },
            {
                "nome": "ligoteanao",
                "x": player.rect.x + 450,
                "y": player.rect.y + 150,
                "imagem": "assets/sprites/itensjogo/ligoteanao.png"
            },
            {
                "nome": "lagrimaconceito",
                "x": player.rect.x + 650,
                "y": player.rect.y + 100,
                "imagem": "assets/sprites/itensjogo/lagrimaconceito.png"
            }
        ]

        for ingrediente in ingredientes:

            item = Coletaveis(
                nome=ingrediente["nome"],
                x=ingrediente["x"],
                y=ingrediente["y"],
                image_path=ingrediente["imagem"],
                tilesize=36
            )

            self.grupo_coletaveis.add(item)
            self.grupo_sprites.add(item)

    def atualizar(self):

        # VERIFICA SE O PLAYER PASSOU POR CIMA DE ALGUM ITEM
        itens_coletados = pygame.sprite.spritecollide(
            self.player,
            self.grupo_coletaveis,
            False
        )

        for item in itens_coletados:

            self.inventario.adicionar_item(
                item.nome,
                item.image
            )

            print(f"Você coletou: {item.nome}")

            item.kill()
