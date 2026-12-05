
import pygame

class Combate:

    def __init__(self):
        self.dano_jogador = 25
        self.alcance_ataque = 60
        self.cooldown = 500  #ms
        self.ultimo_ataque = 0

    def atacar(self, player, inimigo):

        tempo_atual = pygame.time.get_ticks()

        #verificar cooldown
        if tempo_atual - self.ultimo_ataque < self.cooldown:
            return

        #verificar distância
        distancia = pygame.math.Vector2(
            player.rect.center
        ).distance(inimigo.rect.center)

        if distancia <= self.alcance_ataque:

            inimigo.vida -= self.dano_jogador
            self.ultimo_ataque = tempo_atual

            if inimigo.vida <= 0:
                inimigo.vida = 0
                inimigo.vivo = False
