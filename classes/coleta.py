import math
import random
import pygame


class Coletaveis(pygame.sprite.Sprite):

    def __init__(self, nome, x, y, image_path=None, imagem_pronta=None, tilesize=36, animar_drop=False, bloqueio_jogador=0.0):
        super().__init__()

        self.nome = nome
        self.tempo_parado = 0
        self.tempo_vida = 0
        self.bloqueio_jogador = bloqueio_jogador
        self.animar_drop = animar_drop
        self.tempo_animacao = 0
        self.altura = 0.0
        self.velocidade_vertical = random.uniform(150, 220) if animar_drop else 0.0
        self.gravidade = 620.0
        self.velocidade_horizontal = pygame.Vector2(random.uniform(-95, 95), random.uniform(-95, 95)) if animar_drop else pygame.Vector2()
        self.posicao_chao = pygame.Vector2(x, y)
        self.angulo = 0

        if imagem_pronta is not None:
            imagem_original = imagem_pronta
        else:
            imagem_original = pygame.image.load(image_path).convert_alpha()

        self.imagem_original = pygame.transform.scale(imagem_original, (tilesize, tilesize))
        self.image = self.imagem_original.copy()
        self.rect = self.image.get_rect(topleft=(x, y))
        self.posicao_chao = pygame.Vector2(self.rect.center)

    def update(self, dt):
        self.tempo_vida += dt
        self.bloqueio_jogador = max(0, self.bloqueio_jogador - dt)

        if not self.animar_drop:
            return

        self.tempo_animacao += dt

        if self.tempo_animacao < 0.65:
            self.posicao_chao += self.velocidade_horizontal * dt
            self.velocidade_horizontal *= max(0, 1 - 2.8 * dt)
            self.altura += self.velocidade_vertical * dt
            self.velocidade_vertical -= self.gravidade * dt

            if self.altura <= 0:
                self.altura = 0
                if abs(self.velocidade_vertical) > 35:
                    self.velocidade_vertical = abs(self.velocidade_vertical) * 0.32
                else:
                    self.velocidade_vertical = 0
                    self.tempo_animacao = 0.65
        else:
            self.altura = 2.5 + math.sin(self.tempo_vida * 4.0) * 2.5
            self.angulo = (self.angulo + 90 * dt) % 360

        self.rect.center = (round(self.posicao_chao.x), round(self.posicao_chao.y - self.altura))

        # Rotação em passos discretos para manter os pixels nítidos.
        if self.tempo_animacao >= 0.65:
            angulo_discreto = int(self.angulo // 90) * 90
            if angulo_discreto != getattr(self, "ultimo_angulo", None):
                centro = self.rect.center
                self.image = pygame.transform.rotate(self.imagem_original, angulo_discreto)
                self.rect = self.image.get_rect(center=centro)
                self.ultimo_angulo = angulo_discreto
