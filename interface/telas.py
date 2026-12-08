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
    

class TelaFinal:

    def __init__(self, imagem_fundo):

      
        # abre a imagem  e ela se ajusta 
        self.fundo = pygame.image.load(imagem_fundo).convert_alpha() # .convert_alpha() prepara a imagem para o pygame desenhar mais rápido, e mantém as partes transparentes dela (eu ia deixar sem ele, mas pesquisando preferi manter como ja tava na classe Menu)
        self.fundo = pygame.transform.scale(self.fundo, (LARGURA, ALTURA))
    

        # a frase que vai aparecer e continuar na tela (apeguei isso porque como temos pouco tempos achei melhor colocar direto no asset)
    
        
        # botão menu  para o jogador nao ficar preso - rever quando terminar tudo
        self.botao_play = pygame.image.load('assets/sprites/botaoplay.png').convert_alpha()
        
        # personalizacao dele para teal
        largura_btn = int(LARGURA * 0.35)
        altura_btn = int(ALTURA * 0.18)
        self.botao_play = pygame.transform.scale(self.botao_play, (largura_btn, altura_btn))
        self.botao_rect = self.botao_play.get_rect(center=(int(LARGURA * 0.50), int(ALTURA * 0.90)))


    #colocar as coisas na tela
    def desenhar(self, tela):
        # (0, 0) = começa no canto de cima, à esquerda
        tela.blit(self.fundo, (0, 0))
        tela.blit(self.botao_play, self.botao_rect)

    # Confere se o jogador clicou no botão Devolve True (clicou) ou False (não clicou)
    def verificar_clique(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.botao_rect.collidepoint(evento.pos):
                return True
        return False
    
       
       
     
    

