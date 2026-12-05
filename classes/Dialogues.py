
import pygame

class Dialogo:

    def __init__(self):
        self.fonte = pygame.font.Font(None, 28)
        self.falas = []
        self.indice = 0
        self.ativo = False

    def iniciar(self, falas):
        self.falas = falas
        self.indice = 0
        self.ativo = True

    def avancar(self):
        if not self.ativo:
            return

        self.indice += 1

        if self.indice >= len(self.falas):
            self.fechar()

    def fechar(self):
        self.ativo = False
        self.falas = []
        self.indice = 0

    def quebrar_texto(self, texto, largura_maxima):
        palavras = texto.split()
        linhas = []
        linha_atual = ""

        for palavra in palavras:
            teste = (linha_atual + " " + palavra).strip()

            if self.fonte.size(teste)[0] <= largura_maxima:
                linha_atual = teste
            else:
                if linha_atual:
                    linhas.append(linha_atual)
                linha_atual = palavra

        if linha_atual:
            linhas.append(linha_atual)

        return linhas

    def desenhar(self, tela):
        if not self.ativo:
            return

        largura = tela.get_width() - 80
        altura = 130

        caixa = pygame.Rect(
            40,
            tela.get_height() - altura - 30,
            largura,
            altura
        )

        pygame.draw.rect(
            tela, (20, 20, 30), caixa, border_radius=12
        )

        pygame.draw.rect(
            tela, (230, 230, 230), caixa, 3, border_radius=12
        )

        texto = self.falas[self.indice]
        linhas = self.quebrar_texto(texto, largura - 40)

        for i, linha in enumerate(linhas):
            imagem = self.fonte.render(
                linha, True, (255, 255, 255)
            )

            tela.blit(
                imagem,
                (caixa.x + 20, caixa.y + 25 + i * 30)
            )
