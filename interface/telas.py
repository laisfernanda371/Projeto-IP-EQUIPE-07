import pygame
from constante import LARGURA, ALTURA

class Menu:
    def __init__(self):
        # Fundo do menu
        self.fundo = pygame.image.load('assets/sprites/menu.jpg').convert_alpha()
        self.fundo = pygame.transform.scale(self.fundo, (LARGURA, ALTURA))
        
        # Botão Jogar
        self.botao_play = pygame.image.load('assets/sprites/botaoplay.png').convert_alpha()
        
        # Redimensiona proporcionalmente a tela
        largura_btn = int(LARGURA * 0.50)
        altura_btn = int(ALTURA * 0.30)
        self.botao_play = pygame.transform.scale(self.botao_play, (largura_btn, altura_btn))
        self.botao_rect = self.botao_play.get_rect(center=(int(LARGURA * 0.30), int(ALTURA * 0.72)))
        
    def desenhar(self, tela):
        tela.blit(self.fundo, (0, 0))
        tela.blit(self.botao_play, self.botao_rect)

    def verificar_clique(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.botao_rect.collidepoint(evento.pos):
                return True
        return False

