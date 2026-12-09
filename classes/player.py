
import pygame

from classes.animation import AnimationGroup
from classes.DynamicSolid import DynamicSolid


class Player(pygame.sprite.Sprite):

    def __init__(self, tamanho_na_tela=(45, 45)):
        super().__init__()

        # Atributos do jogador
        self.health = 100
        self.velocidade = 200
        self.tamanho = tamanho_na_tela

        # reguladores de iframes (tá tudo em segundos)
        self.itime = 1
        self.itime_count = self.itime
        self.damage_call = pygame.time.get_ticks()/1000

        # Altura visual padrão do personagem nos spritesheets
        self.altura_personagem = 160

        # Sistema de animações
        self.animation_handler = AnimationGroup(254, 254)
        self.animation_handler.add_folder(
            "assets/sprites/protagonist",
            frame_beats=10
        )

        # Carrega a animação inicial
        frame = self.animation_handler.roll("idle")
        frame = self.normalizar_frame(frame)

        self.image = pygame.transform.scale(frame, self.tamanho)

        # Cria o retângulo de colisão
        self.rect = DynamicSolid(
            self.image.get_rect(topleft=(100, 100))
        )

    
    def normalizar_frame(self, frame):

        area = frame.get_bounding_rect()

        if area.width == 0 or area.height == 0:
            return pygame.Surface(self.tamanho, pygame.SRCALPHA)

        personagem = frame.subsurface(area)

        # Altura visual proporcional ao padrão anterior
        nova_altura = round(self.tamanho[1] * 160 / 254)

        nova_largura = round(
            personagem.get_width() *
            nova_altura / personagem.get_height()
        )

        personagem = pygame.transform.scale(
            personagem,
            (nova_largura, nova_altura)
        )

        # Superfície final
        resultado = pygame.Surface(
            self.tamanho,
            pygame.SRCALPHA
        )

        pos_x = (self.tamanho[0] - nova_largura) // 2
        pos_y = self.tamanho[1] - nova_altura

        resultado.blit(personagem, (pos_x, pos_y))

        return resultado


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

        # Atualiza a animação
        frame = self.animation_handler.roll(novo_estado)

        # Normaliza a área ocupada pelo personagem
        frame = self.normalizar_frame(frame)

        # Espelha a animação para andar à esquerda
        if espelhar:
            frame = pygame.transform.flip(frame, True, False)

        # Redimensiona para o tamanho definido
        self.image = frame


    def receber_dano(self, dano):
        curr_time = pygame.time.get_ticks()/1000
        self.itime_count += curr_time - self.damage_call
        self.damage_call = curr_time

        if self.itime_count >= self.itime:
            self.health -= dano
            self.itime_count %= self.itime
            print("levou {} de dano, sobrou {}".format(dano, self.health))
        else:
            print("ia levar {} de dano, mas você tem iframes :)".format(dano))