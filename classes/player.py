import pygame
from interface.scream import tela


class Player(pygame.sprite.Sprite):
    def __init__(self, tamanho_na_tela=(90, 90)):
        super().__init__()

        self.sprites = {
            "baixo": self.carregar_sprite(
                'sprites/protagonist down.png', tamanho_na_tela
            ),
            "cima": self.carregar_sprite(
                'sprites/protagonist up.png', tamanho_na_tela
            ),
            "parado": self.carregar_sprite(
                'sprites/protagonist idle.png', tamanho_na_tela
            )[:1],   # parado: só o 1º frame
            "direita": self.carregar_sprite(
                'sprites/protagonist right.png', tamanho_na_tela
            ),
            "esquerda": self.carregar_sprite(
                'sprites/protagonist left.png', tamanho_na_tela
            )
        }

        self.estado = "parado"
        self.indice = 0            # qual frame está aparecendo
        self.contador = 0          # conta ticks para trocar de frame
        self.velocidade_anim = 6   # maior = animação mais lenta
        self.image = self.sprites[self.estado][0]

        self.rect = self.image.get_rect(topleft=(100, 100))
        self.velocidade = 5

    def carregar_sprite(self, caminho, tamanho, colunas=8):
        # agora devolve a LISTA de frames, em vez de uma imagem só
        sheet = pygame.image.load(caminho).convert_alpha()
        largura = sheet.get_width() // colunas
        frames = []
        for i in range(colunas):
            frame = sheet.subsurface((i * largura, 0, largura, sheet.get_height()))
            frames.append(pygame.transform.scale(frame, tamanho))
        return frames

    def update(self):
        teclas = pygame.key.get_pressed()
        novo_estado = "parado"

        if teclas[pygame.K_s]:
            self.rect.y += self.velocidade
            novo_estado = "baixo"

        elif teclas[pygame.K_w]:
            self.rect.y -= self.velocidade
            novo_estado = "cima"

        if teclas[pygame.K_d]:
            self.rect.x += self.velocidade
            novo_estado = "direita"

        elif teclas[pygame.K_a]:
            self.rect.x -= self.velocidade
            novo_estado = "esquerda"

        if novo_estado != self.estado:
            self.estado = novo_estado
            self.indice = 0
            self.contador = 0

        # animação: troca de frame a cada `velocidade_anim` ticks
        frames = self.sprites[self.estado]
        self.contador += 1
        if self.contador >= self.velocidade_anim:
            self.contador = 0
            self.indice = (self.indice + 1) % len(frames)
        self.image = frames[self.indice]