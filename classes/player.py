import pygame
from interface.scream import tela
from classes.animation import AnimationGroup
from classes.DynamicSolid import DynamicSolid


class Player(pygame.sprite.Sprite):
    def __init__(self, tamanho_na_tela=(90, 90)):
        super().__init__()
        self.health = 100
        self.velocidade = 300

        self.animation_handler = AnimationGroup(254, 254)
        self.animation_handler.add_folder("sprites/protagonist", frame_beats=6)
        self.image = self.animation_handler.roll("idle")
        self.tamanho = tamanho_na_tela
        self.rect = DynamicSolid(self.image.get_rect(topleft=(100, 100)))

    def update(self):
        teclas = pygame.key.get_pressed()
        novo_estado = "idle"
        self.rect.velocity = pygame.Vector2(0,0)

        if teclas[pygame.K_s]:
            self.rect.velocity.y += self.velocidade
            novo_estado = "down"

        elif teclas[pygame.K_w]:
            self.rect.velocity.y -= self.velocidade
            novo_estado = "up"

        if teclas[pygame.K_d]:
            self.rect.velocity.x += self.velocidade
            novo_estado = "right"

        elif teclas[pygame.K_a]:
            self.rect.velocity.x -= self.velocidade
            novo_estado = "left"

        self.rect.update_pos(1/60)  # to-do: passar a dt do relogio
        self.rect.unclip_list([])  # to-do: passar a lista que representa paredes (Rects)
        self.image = self.animation_handler.roll(novo_estado)