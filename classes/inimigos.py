import pygame
from interface.scream  import tela
from classes.animation import AnimationGroup
from classes.DynamicSolid import DynamicSolid


class Inimigo(pygame.sprite.Sprite):
    def __init__(self, player, tamanho_na_tela=(90, 90)):
        super().__init__()
        self.health = 100
        self.velocidade = 60

        self.animation_handler = AnimationGroup(254, 254)
        self.animation_handler.add_folder("sprites/enemy", frame_beats=6) # já adicionei a pasta, é só colocar as animações
        self.image = self.animation_handler.roll("idle")
        self.tamanho = tamanho_na_tela
        self.rect = DynamicSolid(self.image.get_rect(topleft=(100, 100)))
        self.player = player

    def update(self):  #movimentação do player
        #teclas - tirei poque o inicmigo nao vai precisar usar teclado
        
        novo_estado = "idle"  # NOTA: quando for fazer as animações, nomear os arquivos com o nome dos estados
        self.rect.velocity = pygame.Vector2(0, 0)

        #moviemnto vertical
        if self.player.rect.y > self.rect.y:    
            self.rect.velocity.y += self.velocidade
            novo_estado = "down"
        elif self.player.rect.y < self.rect.y:
            self.rect.velocity.y -= self.velocidade
            novo_estado = "up"

        # movimento horizontal
        if self.player.rect.x > self.rect.x:
            self.rect.velocity.x += self.velocidade
            novo_estado = "right"
        elif self.player.rect.x < self.rect.x:
            self.rect.velocity.x -= self.velocidade
            novo_estado = "left"

        self.rect.update_pos(1 / 60)  # to-do: passar a dt do relogio
        self.rect.unclip_list([])   # to-do: passar a lista que representa paredes (Rects)
        self.image = self.animation_handler.roll(novo_estado)
