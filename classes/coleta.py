
import pygame


class Coletaveis(pygame.sprite.Sprite):

    def __init__(
        self,
        nome,
        x,
        y,
        image_path=None,
        imagem_pronta=None,
        tilesize=36
    ):
        super().__init__()

        self.nome = nome

        if imagem_pronta is not None:
            self.image = pygame.transform.smoothscale(
                imagem_pronta,
                (tilesize, tilesize)
            )

        else:
            imagem_original = pygame.image.load(
                image_path
            ).convert_alpha()

            self.image = pygame.transform.smoothscale(
                imagem_original,
                (tilesize, tilesize)
            )

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
