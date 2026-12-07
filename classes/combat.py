
import pygame

class Combate:

    def __init__(self):
        self.dano = 25
        self.alcance = 60
        self.cooldown = 500
        self.ultimo_ataque = 0

    def atacar(self, inimigo):

        tempo_atual = pygame.time.get_ticks()

        if tempo_atual - self.ultimo_ataque < self.cooldown:
            return

        distancia = pygame.Vector2(inimigo.player.rect.center).distance_to(inimigo.rect.center)

        if distancia <= self.alcance:
            item = inimigo.receber_dano(self.dano)
            self.ultimo_ataque = tempo_atual
            return item
        else:
            return None
