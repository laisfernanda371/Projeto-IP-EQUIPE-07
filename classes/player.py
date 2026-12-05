
import pygame

from classes.animation import AnimationGroup
from classes.DynamicSolid import DynamicSolid


class Player(pygame.sprite.Sprite):

    def __init__(self, tamanho_na_tela=(45, 45)):
        super().__init__()

        # Atributos do jogador
        self.health = 100
        self.velocidade = 300
        self.tamanho = tamanho_na_tela

        # Sistema de animações
        self.animation_handler = AnimationGroup(254, 254)
        self.animation_handler.add_folder("assets/sprites/protagonist",frame_beats=6)

        # Carrega a animação inicial
        frame = self.animation_handler.roll("idle")

        # Redimensiona a imagem
        self.image = pygame.transform.scale(frame,self.tamanho)

        # Cria o retângulo de colisão
        self.rect = DynamicSolid(self.image.get_rect(topleft=(100, 100)))

    def update(self):

        teclas = pygame.key.get_pressed()

        novo_estado = "idle"

        self.rect.velocity = pygame.Vector2(0, 0)

        # Movimentação vertical
        if teclas[pygame.K_s]:
            self.rect.velocity.y += self.velocidade
            novo_estado = "down"

        elif teclas[pygame.K_w]:
            self.rect.velocity.y -= self.velocidade
            novo_estado = "up"

        # Movimentação horizontal
        if teclas[pygame.K_d]:
            self.rect.velocity.x += self.velocidade
            novo_estado = "right"

        elif teclas[pygame.K_a]:
            self.rect.velocity.x -= self.velocidade
            novo_estado = "left"

        # Atualiza a posição
        self.rect.update_pos(1 / 60)
        self.rect.unclip_list([])

        # Atualiza a animação
        frame = self.animation_handler.roll(novo_estado)

        # Redimensiona cada novo frame
        self.image = pygame.transform.scale(frame,self.tamanho)
