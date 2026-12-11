
import random
import pygame

from classes.animation import AnimationGroup
from classes.DynamicSolid import DynamicSolid


class Player(pygame.sprite.Sprite):

    def __init__(self, tamanho_na_tela=(45, 45)):
        super().__init__()

        # Atributos do jogador
        self.health = 100
        self.health_maxima = 100
        self.velocidade = 200
        self.tamanho = tamanho_na_tela

        # Iframes
        self.itime = 1
        self.itime_count = self.itime
        self.damage_call = pygame.time.get_ticks() / 1000

        # Efeitos de dano
        self.tempo_flash = 0
        self.duracao_flash = 0.25

        self.tempo_tremida = 0
        self.duracao_tremida = 0.20
        self.intensidade_tremida = 2

        # Altura visual padrão do personagem nos spritesheets
        self.altura_personagem = 160

        # Sistema de animações
        self.animation_handler = AnimationGroup(254, 254)
        self.animation_handler.add_folder("assets/sprites/protagonist", frame_beats=10)

         # Sobrescreve a animação com 8 frames (troque "up" por "down" se o seu arquivo for down.png)
        if "up" in self.animation_handler.animation_dict:
            self.animation_handler.add_animation("assets/sprites/protagonist/up.png", name="up", frame_beats=10, total_frames=8)
        if "down" in self.animation_handler.animation_dict:
            self.animation_handler.add_animation("assets/sprites/protagonist/down.png", name="down", frame_beats=10, total_frames=8)
    
        # Carrega a animação inicial
        frame = self.animation_handler.roll("idle")
        frame = self.normalizar_frame(frame)

        self.image = pygame.transform.scale(frame, self.tamanho)

        # Retângulo de colisão
        self.rect = DynamicSolid(self.image.get_rect(topleft=(100, 100)))

    def normalizar_frame(self, frame):

        area = frame.get_bounding_rect()

        if area.width == 0 or area.height == 0:
            return pygame.Surface(self.tamanho, pygame.SRCALPHA)

        personagem = frame.subsurface(area)

        nova_altura = round(self.tamanho[1] * 160 / 254)
        nova_largura = round(personagem.get_width() * nova_altura / personagem.get_height())

        personagem = pygame.transform.scale(personagem, (nova_largura, nova_altura))

        resultado = pygame.Surface(self.tamanho, pygame.SRCALPHA)

        pos_x = (self.tamanho[0] - nova_largura) // 2
        pos_y = self.tamanho[1] - nova_altura

        resultado.blit(personagem, (pos_x, pos_y))

        return resultado

    def aplicar_efeitos_dano(self, frame, dt):

        self.tempo_flash = max(0, self.tempo_flash - dt)
        self.tempo_tremida = max(0, self.tempo_tremida - dt)

        # Flash vermelho
        if self.tempo_flash > 0:
            frame = frame.copy()
            frame.fill((255, 100, 100, 255), special_flags=pygame.BLEND_RGBA_MULT)

        # Tremida visual
        if self.tempo_tremida > 0:
            deslocamento_x = random.randint(-self.intensidade_tremida, self.intensidade_tremida)
            deslocamento_y = random.randint(-self.intensidade_tremida, self.intensidade_tremida)

            superficie = pygame.Surface(self.tamanho, pygame.SRCALPHA)
            superficie.blit(frame, (deslocamento_x, deslocamento_y))

            return superficie

        return frame

    def update(self, dt):

        teclas = pygame.key.get_pressed()

        novo_estado = "idle"
        espelhar = False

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
            novo_estado = "right"
            espelhar = True

        # Atualiza a posição
        if self.rect.velocity.length() > 0:
            self.rect.velocity = self.rect.velocity.normalize() * self.velocidade

        self.rect.update_pos(dt)
        self.rect.unclip_list([])

        # Atualiza animação
        frame = self.animation_handler.roll(novo_estado)
        frame = self.normalizar_frame(frame)

        if espelhar:
            frame = pygame.transform.flip(frame, True, False)

        # Aplica efeitos visuais
        self.image = self.aplicar_efeitos_dano(frame, dt)

    def receber_dano(self, dano):

        curr_time = pygame.time.get_ticks() / 1000
        self.itime_count += curr_time - self.damage_call
        self.damage_call = curr_time

        if self.itime_count >= self.itime:
            self.health = max(0, self.health - dano)
            self.itime_count %= self.itime

            # Ativa os efeitos visuais
            self.tempo_flash = self.duracao_flash
            self.tempo_tremida = self.duracao_tremida

            print("levou {} de dano, sobrou {}".format(dano, self.health))

        else:
            print("ia levar {} de dano, mas você tem iframes :)".format(dano))
