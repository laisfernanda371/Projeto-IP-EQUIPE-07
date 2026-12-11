import pygame

class NPC(pygame.sprite.Sprite):
    def __init__(self, nome, posicao, grupo, imagem, dialogos):
        super().__init__(grupo)
        self.nome = nome
        self.tamanho = (90,90)
        self.image = pygame.transform.scale(imagem, self.tamanho)

        largura_original, altura_original = imagem.get_size()
        escala = min(90 / largura_original, 90 / altura_original)

        nova_largura = int(largura_original * escala)
        nova_altura = int(altura_original * escala)


        self.image = pygame.transform.scale(imagem, self.tamanho)
        self.rect = self.image.get_rect(topleft=posicao)
        
        self.dialogos = dialogos
        self.indice_fala = 0

    def esta_perto(self, player_rect, distancia_maxima=80):
        pos_npc = pygame.math.Vector2(self.rect.center)
        pos_player = pygame.math.Vector2(player_rect.center)
        return pos_npc.distance_to(pos_player) <= distancia_maxima

    def conversar(self):
        fala = self.dialogos[self.indice_fala]
        self.indice_fala = (self.indice_fala + 1) % len(self.dialogos)
        return f"{self.nome}: {fala}"


class Casaveis(NPC):
    def __init__(self, nome, posicao, grupo, imagem, dialogos_dicas, anel_correto, fala_casamento, fala_rejeicao, etiqueta):
        super().__init__(nome, posicao, grupo, imagem, dialogos_dicas)
         # quando a noiva aceita o jogo precisa saber qual tela  mostrar. Cada noiva guarda a etiqueta dela é a mesma usada no dicionário da tela vitoria
        self.etiqueta = etiqueta
        
        self.anel_correto = anel_correto
        self.fala_casamento = fala_casamento
        self.fala_rejeicao = fala_rejeicao

    def entregar_anel(self, anel_do_player):
        if anel_do_player == self.anel_correto:
            return self.casar()
        else:
            return self.rejeitar()

    def casar(self):
        return "FINAL_CASAMENTO", f"{self.nome}: {self.fala_casamento}"

    def rejeitar(self):
        return "FINAL_REJEICAO", f"{self.nome}: {self.fala_rejeicao}"
