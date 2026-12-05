import pygame
from constante import LARGURA, ALTURA

class Menu:
     def __init__(self):
        self.fundo = pygame.image.load('assets/sprites/menu.png').convert_alpha()

        self.fundo = pygame.transform.scale(self.fundo,(LARGURA, ALTURA))
        
     def desenhar(self, tela):
            tela.blit(self.fundo, (0, 0))