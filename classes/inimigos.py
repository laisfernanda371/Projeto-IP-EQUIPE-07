
import random
import pygame
from classes.DynamicSolid import DynamicSolid


_IMAGEM_ESQUELETO = None


class Inimigo(pygame.sprite.Sprite):

    def __init__(
        self,
        player,
        item_drop=None,
        drop_aleatorio="petalalunar",
        chance_drop=0.30,
        drop_garantido_aleatorio=False,
        colisoes=None,
        item_drops=None
    ):
        super().__init__()

        self.health = 100
        self.health_maxima = 100
        self.morto = False

        self.velocidade = 35
        self.velocidade_patrulha = 30

        self.player = player
        self.colisoes = colisoes if colisoes is not None else []

        self.alcance = 35
        self.dano = 10
        self.cooldown_ataque = 1.8
        self.timer_cooldown = 0

        if item_drops is not None:
            nomes_drops = list(item_drops)
        elif item_drop is not None:
            nomes_drops = [item_drop]
        else:
            nomes_drops = []

        self.itens = [
            {
                "nome": nome,
                "x": 0,
                "y": 0,
                "imagem": f"assets/sprites/itensjogo/{nome}.png"
            }
            for nome in nomes_drops
        ]

        self.item = self.itens[0] if self.itens else None

        self.drop_aleatorio = drop_aleatorio
        self.chance_drop = chance_drop
        self.drop_garantido_aleatorio = drop_garantido_aleatorio

        global _IMAGEM_ESQUELETO
        if _IMAGEM_ESQUELETO is None:
            caminho_sprite = "assets/sprites/Inimigos/Skeleton.png"
            imagem_original = pygame.image.load(caminho_sprite).convert_alpha()
            area = imagem_original.get_bounding_rect()
            _IMAGEM_ESQUELETO = imagem_original.subsurface(area).copy()

        imagem_original = _IMAGEM_ESQUELETO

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

        self.tempo_flash = 0
        self.tempo_tremor = 0
        self.duracao_flash = 0.25
        self.duracao_tremor = 0.20
        self.intensidade_tremor = 2

        self.multiplicador_visao = 2
        self.range_visao = player.rect.width * self.multiplicador_visao
        self.detectando_player = False

        self.centro_patrulha = pygame.Vector2(self.rect.center)
        self.raio_patrulha = player.rect.width * 3

        self.estado_patrulha = "parado"
        self.direcao_patrulha = pygame.Vector2(0, 0)
        self.timer_patrulha = 0

        self.estado = "normal"
        self.posicao_retorno = pygame.Vector2(0, 0)
        self.direcao_investida = pygame.Vector2(0, 0)

        self.distancia_investida = 55
        self.distancia_restante = 0
        self.velocidade_investida = 300
        self.velocidade_retorno = 300

    def hitbox_colisao(self, rect=None):
        if rect is None:
            rect = self.rect

        return pygame.Rect(
            rect.x + int(rect.width * 0.25),
            rect.bottom - int(rect.height * 0.25),
            max(1, int(rect.width * 0.5)),
            max(1, int(rect.height * 0.25))
        )

    def mover_com_colisoes(self, movimento):
        movimento = pygame.Vector2(movimento)
        movimento_real = pygame.Vector2(0, 0)

        for eixo in ("x", "y"):

            deslocamento = movimento.x if eixo == "x" else movimento.y

            if deslocamento == 0:
                continue

            posicao_anterior = (
                self.pos.x if eixo == "x" else self.pos.y
            )

            if eixo == "x":
                self.pos.x += deslocamento
            else:
                self.pos.y += deslocamento

            self.rect.topleft = (
                round(self.pos.x),
                round(self.pos.y)
            )

            hitbox = self.hitbox_colisao()

            colidiu = any(
                hitbox.colliderect(obstaculo)
                for obstaculo in self.colisoes
            )

            if colidiu:

                if eixo == "x":
                    self.pos.x = posicao_anterior
                else:
                    self.pos.y = posicao_anterior

                self.rect.topleft = (
                    round(self.pos.x),
                    round(self.pos.y)
                )

            else:
                if eixo == "x":
                    movimento_real.x = self.pos.x - posicao_anterior
                else:
                    movimento_real.y = self.pos.y - posicao_anterior

        return movimento_real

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
                    self.direcao_patrulha = direcao_centro.normalize()

            movimento = (
                self.direcao_patrulha
                * self.velocidade_patrulha
                * dt
            )

            movimento_real = self.mover_com_colisoes(movimento)

            if movimento_real.length_squared() == 0:
                self.estado_patrulha = "parado"
                self.timer_patrulha = random.uniform(0.8, 1.8)

    def iniciar_investida(self, direcao):
        self.estado = "investindo"
        self.posicao_retorno = self.pos.copy()
        self.direcao_investida = direcao.normalize()
        self.distancia_restante = self.distancia_investida
        self.timer_cooldown = self.cooldown_ataque

    def atualizar_investida(self, dt):
        movimento = min(self.velocidade_investida * dt, self.distancia_restante)
        deslocamento = self.direcao_investida * movimento
        movimento_real = self.mover_com_colisoes(deslocamento)

        self.distancia_restante = max(0, self.distancia_restante - movimento_real.length())

        # Se a parede bloquear totalmente a investida, o inimigo encerra o movimento
        # em vez de ficar preso tentando atravessar o obstáculo.
        if movimento_real.length_squared() == 0:
            self.estado = "normal"
            self.timer_cooldown = max(self.timer_cooldown, 0.5)
            return

        if self.distancia_restante <= 0.01:
            hitbox = self.rect.inflate(20, 20)

            if hitbox.colliderect(self.player.rect):
                self.player.receber_dano(self.dano)

            self.estado = "voltando"

    def atualizar_retorno(self, dt):
        diferenca = self.posicao_retorno - self.pos
        distancia = diferenca.length()

        if distancia <= 0.01:
            self.estado = "normal"
            return

        movimento = min(self.velocidade_retorno * dt, distancia)
        deslocamento = diferenca.normalize() * movimento
        movimento_real = self.mover_com_colisoes(deslocamento)

        if movimento_real.length_squared() == 0:
            self.estado = "normal"
        elif self.pos.distance_to(self.posicao_retorno) <= 0.01:
            self.estado = "normal"

    def aplicar_efeitos_dano(self, dt):
        self.tempo_flash = max(
            0,
            self.tempo_flash - dt
        )

        self.tempo_tremor = max(
            0,
            self.tempo_tremor - dt
        )

        if self.tempo_flash <= 0 and self.tempo_tremor <= 0:
            self.image = self.imagem_original
            return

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
                        movimento = (
                            direcao_player.normalize()
                            * self.velocidade
                            * dt
                        )

                        self.mover_com_colisoes(movimento)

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

        pygame.mixer.Sound("assets/music/acerto_pillager.wav").play()
        self.tempo_flash = self.duracao_flash
        self.tempo_tremor = self.duracao_tremor

        print(f"Vida do inimigo: {self.health}")

        if self.health <= 0:

            self.morto = True
            self.kill()

            print("Inimigo derrotado!")

            drops = []

            for item in self.itens:
                print(f"DROP DO INIMIGO: {item['nome']}")

                drops.append({
                    "nome": item["nome"],
                    "x": self.rect.centerx,
                    "y": self.rect.centery,
                    "imagem": item["imagem"]
                })

            if self.drop_aleatorio is not None:

                if (
                    self.drop_garantido_aleatorio
                    or random.random() < self.chance_drop
                ):
                    drops.append({
                        "nome": self.drop_aleatorio,
                        "x": self.rect.centerx,
                        "y": self.rect.centery,
                        "imagem": (
                            f"assets/sprites/itensjogo/"
                            f"{self.drop_aleatorio}.png"
                        )
                    })

            return drops if drops else None

        return None
