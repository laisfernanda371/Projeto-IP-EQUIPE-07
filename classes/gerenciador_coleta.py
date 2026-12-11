import pygame
from classes.coleta import Coletaveis


class GerenciadorColeta:

    def __init__(self, player, inventario, grupo_sprites):
        self.player = player
        self.inventario = inventario
        self.grupo_sprites = grupo_sprites
        self.grupo_coletaveis = pygame.sprite.Group()
        self.itens_coletados = []
        self.itens = {
            "colheitasol": "assets/sprites/itensjogo/colheitasol.png",
            "ligoteanao": "assets/sprites/itensjogo/ligoteanao.png",
            "lagrimaconceito": "assets/sprites/itensjogo/lagrimaconceito.png",
            "olhosbalkior": "assets/sprites/itensjogo/olhosbalkior.png",
            "petalalunar": "assets/sprites/itensjogo/petalalunar.png",
            "podenebulosa": "assets/sprites/itensjogo/podenebulosa.png",
            "carretel": "assets/sprites/itensjogo/carretel.png",
            "esmeralda": "assets/sprites/itensjogo/esmeralda.png",
            "pedraambar": "assets/sprites/itensjogo/pedraambar.png"
        }
        self.nomes_exibicao = {
            "colheitasol": "Colheita do Sol",
            "ligoteanao": "Lingote de Anão",
            "lagrimaconceito": "Lágrima de Dragão Ancestral",
            "olhosbalkior": "Olhos de Balkior",
            "petalalunar": "Pétala Lunar",
            "podenebulosa": "Pó de Nebulosa",
            "carretel": "Carretel",
            "esmeralda": "Esmeralda",
            "pedraambar": "Pedra Âmbar"
        }

    def adicionar(self, ingrediente):
        item = Coletaveis(nome=ingrediente["nome"], x=ingrediente["x"], y=ingrediente["y"], image_path=ingrediente["imagem"], tilesize=36, animar_drop=True, bloqueio_jogador=0.55)
        self.grupo_coletaveis.add(item)
        self.grupo_sprites.add(item)
        return item

    def adicionar_por_nome(self, nome, x, y):
        if nome not in self.itens:
            print(f"Item não encontrado: {nome}")
            return None

        ingrediente = {"nome": nome, "x": x, "y": y, "imagem": self.itens[nome]}
        return self.adicionar(ingrediente)

    def atualizar(self, dt):
        for item in list(self.grupo_coletaveis):
            if item not in self.grupo_sprites or item.bloqueio_jogador > 0:
                continue

            if self.player.rect.colliderect(item.rect):
                adicionado = self.inventario.adicionar_item(item.nome, item.imagem_original)
                if adicionado:
                    print(f"Você coletou: {item.nome}")
                    self.itens_coletados.append({"nome": item.nome, "imagem": item.imagem_original})
                    item.kill()
                elif not getattr(item, "aviso_inventario", False):
                    print("Inventário cheio! O item continua no chão.")
                    item.aviso_inventario = True
