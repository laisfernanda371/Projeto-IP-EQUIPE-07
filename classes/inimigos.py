from itertools import count

import pygame
from classes.DynamicSolid import DynamicSolid


class Inimigo(pygame.sprite.Sprite):

    def __init__(self, player):
        super().__init__()

        self.health = 100
        self.health_maxima = 100
        self.velocidade = 60

        self.alcance = 100
        self.cooldown = 0.5
        self.count = 0
        self.dano = 10

        self.player = player
        self.item = {
                "nome": "pedraambar",
                "x": 0,
                "y": 0,
                "imagem": "assets/sprites/itensjogo/pedraambar.png"
            }

        # Aparência do inimigo
        self.tamanho = (50, 50)
        self.cor = (255, 0, 0)

        self.image = pygame.Surface(self.tamanho)
        self.image.fill(self.cor)

        # Posição inicial à direita do jogador
        distancia_spawn = 60 * 3

        spawn_x = player.rect.right + distancia_spawn
        spawn_y = player.rect.y

        self.rect = DynamicSolid(
            self.image.get_rect(topleft=(spawn_x, spawn_y))
        )

    def update(self, dt):

        direcao = (
            pygame.Vector2(self.player.rect.center)
            - pygame.Vector2(self.rect.center)
        )

        self.rect.velocity = pygame.Vector2(0, 0)

        if direcao.length() > 0:
            direcao = direcao.normalize()
            self.rect.velocity = direcao * self.velocidade

        self.rect.update_pos(dt)
        self.rect.unclip_list([])

        if pygame.Vector2(self.rect.center).distance_to(self.player.rect.center) <= self.alcance:
            self.count += dt
            if self.count >= self.cooldown:
                self.player.receber_dano(self.dano)
                self.count %= self.cooldown
        else:
            self.count = 0


    def atualizar_cor(self):

        porcentagem_perdida = (
            1 - self.health / self.health_maxima
        )

        verde = int(255 * porcentagem_perdida)
        azul = int(255 * porcentagem_perdida)

        self.cor = (255, verde, azul)
        self.image.fill(self.cor)

    def receber_dano(self, dano):

        self.health = max(0, self.health - dano)

        self.atualizar_cor()

        print(f"Vida do inimigo: {self.health}")
        print(f"Cor atual: {self.cor}")

        if self.health <= 0:
            self.kill()
            print("Inimigo derrotado!")
            self.item["x"] = self.rect.centerx
            self.item["y"] = self.rect.centery
            return self.item
        else:
            return None
