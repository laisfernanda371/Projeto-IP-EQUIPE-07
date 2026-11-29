import pygame

class Casaveis(pygame.sprite.Sprite):
    def __init__(self, nome, posicao, grupo, imagem):
        super().__init__(grupo)

        self.nome = nome
        self.image = imagem
        self.rect = self.image.get_rect(topleft=posicao)