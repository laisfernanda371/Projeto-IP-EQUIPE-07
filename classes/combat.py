
import pygame


class Combate:

    def __init__(self):
        self.dano = 25
        self.alcance = 60
        self.cooldown = 350
        self.ultimo_ataque = 0

    def atacar(self, inimigos):

        tempo_atual = pygame.time.get_ticks()

        if tempo_atual - self.ultimo_ataque < self.cooldown:
            return None

        inimigo_proximo = None
        menor_distancia = float("inf")

        for inimigo in list(inimigos):

            if inimigo.morto or not inimigo.alive():
                continue

            distancia = pygame.Vector2(
                inimigo.player.rect.center
            ).distance_to(inimigo.rect.center)

            if distancia <= self.alcance and distancia < menor_distancia:
                menor_distancia = distancia
                inimigo_proximo = inimigo

        if inimigo_proximo is None:
            return None

        self.ultimo_ataque = tempo_atual

        return inimigo_proximo.receber_dano(self.dano)
