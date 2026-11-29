
import pygame
from interface.scream import tela


class Player(pygame.sprite.Sprite):
    def __init__(self, tamanho_na_tela=(90, 90)):
        super().__init__()

        self.sprites = {
            "baixo": self.carregar_sprite(
                'sprites/protagonist down.png', tamanho_na_tela
            ),
            "cima": self.carregar_sprite(
                'sprites/protagonist up.png', tamanho_na_tela
            ),
            "parado": self.carregar_sprite(
                'sprites/protagonist down.png', tamanho_na_tela
            ),
            "direita": self.carregar_sprite(
                'sprites/protagonist right.png', tamanho_na_tela
            ),
            "esquerda": self.carregar_sprite(
                'sprites/protagonist left.png', tamanho_na_tela
            )
        }

        self.estado = "parado"
        self.image = self.sprites[self.estado]

        self.rect = self.image.get_rect(topleft=(100, 100))
        self.velocidade = 5

    def carregar_sprite(self, caminho, tamanho):
        imagem = pygame.image.load(caminho).convert_alpha()
        imagem = pygame.transform.scale(imagem, tamanho)
        return imagem

    def update(self):
        teclas = pygame.key.get_pressed()
        novo_estado = "parado"

        if teclas[pygame.K_s]:
            self.rect.y += self.velocidade
            novo_estado = "baixo"

        elif teclas[pygame.K_w]:
            self.rect.y -= self.velocidade
            novo_estado = "cima"

        if teclas[pygame.K_d]:
            self.rect.x += self.velocidade
            novo_estado = "direita"

        elif teclas[pygame.K_a]:
            self.rect.x -= self.velocidade
            novo_estado = "esquerda"

        if novo_estado != self.estado:
            self.estado = novo_estado
            self.image = self.sprites[self.estado]
