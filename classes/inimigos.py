
import random
import pygame
from classes.DynamicSolid import DynamicSolid


class Inimigo(pygame.sprite.Sprite):

    def __init__(
        self,
        player,
        item_drop=None,
        drop_aleatorio="petalalunar",
        chance_drop=0.30,
        drop_garantido_aleatorio=False
    ):
        super().__init__()

        self.health = 100
        self.health_maxima = 100
        self.morto = False

        self.velocidade = 35
        self.velocidade_patrulha = 30

        self.player = player

        self.alcance = 35
        self.dano = 10
        self.cooldown_ataque = 1.8
        self.timer_cooldown = 0

        # DROP GARANTIDO ESPECÍFICO
        self.item = None

        if item_drop is not None:
            self.item = {
                "nome": item_drop,
                "x": 0,
                "y": 0,
                "imagem": f"assets/sprites/itensjogo/{item_drop}.png"
            }

        # DROP DE PÉTALA
        self.drop_aleatorio = drop_aleatorio
        self.chance_drop = chance_drop
        self.drop_garantido_aleatorio = drop_garantido_aleatorio

        # SPRITE
        caminho_sprite = "assets/sprites/Inimigos/Skeleton.png"
        imagem_original = pygame.image.load(
            caminho_sprite
        ).convert_alpha()

        area = imagem_original.get_bounding_rect()
        imagem_original = imagem_original.subsurface(area).copy()

        altura = int(player.image.get_height() * 0.9)
        proporcao = imagem_original.get_width() / imagem_original.get_height()
        largura = int(altura * proporcao)

        self.tamanho = (largura, altura)

        self.imagem_original = pygame.transform.scale(
            imagem_original,
            self.tamanho
        )

        self.image = self.imagem_original.copy()

        self.rect = DynamicSolid(
            self.image.get_rect(topleft=(0, 0))
        )

        self.pos = pygame.Vector2(self.rect.topleft)

        # EFEITOS DE DANO
        self.tempo_flash = 0
        self.tempo_tremor = 0
        self.duracao_flash = 0.25
        self.duracao_tremor = 0.20
        self.intensidade_tremor = 2

        # DETECÇÃO DO JOGADOR
        self.multiplicador_visao = 2
        self.range_visao = player.rect.width * self.multiplicador_visao
        self.detectando_player = False

        # ÁREA CIRCULAR DE PATRULHA
        self.centro_patrulha = pygame.Vector2(self.rect.center)
        self.raio_patrulha = player.rect.width * 3

        # PATRULHA
        self.estado_patrulha = "parado"
        self.direcao_patrulha = pygame.Vector2(0, 0)
        self.timer_patrulha = 0

        # INVESTIDA
        self.estado = "normal"
        self.posicao_retorno = pygame.Vector2(0, 0)
        self.direcao_investida = pygame.Vector2(0, 0)

        self.distancia_investida = 55
        self.distancia_restante = 0
        self.velocidade_investida = 300
        self.velocidade_retorno = 300

    def nova_direcao_patrulha(self):
        angulo = random.uniform(0, 360)

        self.direcao_patrulha = pygame.Vector2(
            1, 0
        ).rotate(angulo)

        self.estado_patrulha = "andando"
        self.timer_patrulha = random.uniform(1.5, 3.0)

    def atualizar_patrulha(self, dt):
        self.timer_patrulha -= dt

        if self.timer_patrulha <= 0:

            if self.estado_patrulha == "andando":
                self.estado_patrulha = "parado"
                self.timer_patrulha = random.uniform(0.8, 1.8)

            else:
                self.nova_direcao_patrulha()

        if self.estado_patrulha == "andando":

            centro_atual = (
                self.pos + pygame.Vector2(self.rect.size) / 2
            )

            proximo_centro = (
                centro_atual
                + self.direcao_patrulha
                * self.velocidade_patrulha
                * dt
            )

            distancia_centro = proximo_centro.distance_to(
                self.centro_patrulha
            )

            if distancia_centro >= self.raio_patrulha:

                direcao_centro = (
                    self.centro_patrulha - centro_atual
                )

                if direcao_centro.length_squared() > 0:
                    self.direcao_patrulha = (
                        direcao_centro.normalize()
                    )

            self.pos += (
                self.direcao_patrulha
                * self.velocidade_patrulha
                * dt
            )

    def iniciar_investida(self, direcao):
        self.estado = "investindo"
        self.posicao_retorno = self.pos.copy()
        self.direcao_investida = direcao.normalize()
        self.distancia_restante = self.distancia_investida
        self.timer_cooldown = self.cooldown_ataque

    def atualizar_investida(self, dt):
        movimento = min(
            self.velocidade_investida * dt,
            self.distancia_restante
        )

        self.pos += self.direcao_investida * movimento
        self.distancia_restante -= movimento

        if self.distancia_restante <= 0:

            hitbox = self.rect.inflate(20, 20)

            if hitbox.colliderect(self.player.rect):
                self.player.receber_dano(self.dano)

            self.estado = "voltando"

    def atualizar_retorno(self, dt):
        diferenca = self.posicao_retorno - self.pos
        distancia = diferenca.length()
        movimento = self.velocidade_retorno * dt

        if distancia <= movimento:
            self.pos = self.posicao_retorno.copy()
            self.estado = "normal"

        elif distancia > 0:
            self.pos += diferenca.normalize() * movimento

    def aplicar_efeitos_dano(self, dt):
        self.tempo_flash = max(
            0,
            self.tempo_flash - dt
        )

        self.tempo_tremor = max(
            0,
            self.tempo_tremor - dt
        )

        imagem = self.imagem_original.copy()

        if self.tempo_flash > 0:
            imagem.fill(
                (255, 100, 100, 255),
                special_flags=pygame.BLEND_RGBA_MULT
            )

        if self.tempo_tremor > 0:

            superficie = pygame.Surface(
                self.tamanho,
                pygame.SRCALPHA
            )

            deslocamento_x = random.randint(
                -self.intensidade_tremor,
                self.intensidade_tremor
            )

            deslocamento_y = random.randint(
                -self.intensidade_tremor,
                self.intensidade_tremor
            )

            superficie.blit(
                imagem,
                (deslocamento_x, deslocamento_y)
            )

            imagem = superficie

        self.image = imagem

    def update(self, dt):
        self.timer_cooldown = max(
            0,
            self.timer_cooldown - dt
        )

        direcao_player = (
            pygame.Vector2(self.player.rect.center)
            - pygame.Vector2(self.rect.center)
        )

        distancia = direcao_player.length()

        if self.estado == "investindo":
            self.atualizar_investida(dt)

        elif self.estado == "voltando":
            self.atualizar_retorno(dt)

        else:

            if distancia <= self.range_visao:
                self.detectando_player = True
                self.estado_patrulha = "parado"

                if distancia <= self.alcance and self.timer_cooldown <= 0:

                    if distancia > 0:
                        self.iniciar_investida(direcao_player)

                elif distancia > self.alcance:

                    if distancia > 0:
                        self.pos += (
                            direcao_player.normalize()
                            * self.velocidade
                            * dt
                        )

            else:

                if self.detectando_player:
                    self.detectando_player = False
                    self.nova_direcao_patrulha()

                self.atualizar_patrulha(dt)

        self.rect.topleft = (
            round(self.pos.x),
            round(self.pos.y)
        )

        self.aplicar_efeitos_dano(dt)

    def receber_dano(self, dano):
        if self.morto:
            return None

        self.health = max(
            0,
            self.health - dano
        )

        self.tempo_flash = self.duracao_flash
        self.tempo_tremor = self.duracao_tremor

        print(f"Vida do inimigo: {self.health}")

        if self.health <= 0:

            self.morto = True
            self.kill()

            print("Inimigo derrotado!")

            # DROP GARANTIDO ESPECÍFICO
            if self.item is not None:
                self.item["x"] = self.rect.centerx
                self.item["y"] = self.rect.centery
                return self.item

            # PÉTALA GARANTIDA OU ALEATÓRIA
            if self.drop_aleatorio is not None:

                if (
                    self.drop_garantido_aleatorio
                    or random.random() < self.chance_drop
                ):
                    return {
                        "nome": self.drop_aleatorio,
                        "x": self.rect.centerx,
                        "y": self.rect.centery,
                        "imagem": (
                            f"assets/sprites/itensjogo/"
                            f"{self.drop_aleatorio}.png"
                        )
                    }

        return None
