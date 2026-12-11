import pygame


def remover_borda_branca(imagem):
    """Remove o fundo branco conectado às bordas usando máscaras do Pygame."""
    largura, altura = imagem.get_size()
    mascara_branca = pygame.mask.from_threshold(imagem, (200, 200, 200, 255), (75, 75, 75, 255))
    componentes = mascara_branca.connected_components()
    resultado = imagem.copy()

    for componente in componentes:
        toca_borda = False

        for x in range(largura):
            if componente.get_at((x, 0)) or componente.get_at((x, altura - 1)):
                toca_borda = True
                break

        if not toca_borda:
            for y in range(altura):
                if componente.get_at((0, y)) or componente.get_at((largura - 1, y)):
                    toca_borda = True
                    break

        if toca_borda:
            componente.to_surface(surface=resultado, setcolor=(0, 0, 0, 0), unsetcolor=None)

    return resultado


class NPC(pygame.sprite.Sprite):

    def __init__(self, nome, posicao, grupo, imagem, dialogos):
        super().__init__(grupo)
        self.nome = nome
        imagem = remover_borda_branca(imagem)

        # Mantém o tamanho original usado pelos NPCs antes da limpeza das bordas.
        self.image = pygame.transform.scale(imagem, (90, 90))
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
        self.etiqueta = etiqueta
        self.anel_correto = anel_correto
        self.fala_casamento = fala_casamento
        self.fala_rejeicao = fala_rejeicao

    def entregar_anel(self, anel_do_player):
        if anel_do_player == self.anel_correto:
            return self.casar()
        return self.rejeitar()

    def casar(self):
        return "FINAL_CASAMENTO", f"{self.nome}: {self.fala_casamento}"

    def rejeitar(self):
        return "FINAL_REJEICAO", f"{self.nome}: {self.fala_rejeicao}"
