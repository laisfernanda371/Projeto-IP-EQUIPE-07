
import pygame
from classes.coleta import Coletaveis


class GerenciadorColeta:

    def __init__(self, player, inventario, grupo_sprites):

        self.player = player
        self.inventario = inventario
        self.grupo_sprites = grupo_sprites

        self.grupo_coletaveis = pygame.sprite.Group()

        # Itens coletados aguardando notificação no main.py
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

    # ADICIONA UM ITEM AO MAPA
    def adicionar(self, ingrediente):

        item = Coletaveis(
            nome=ingrediente["nome"],
            x=ingrediente["x"],
            y=ingrediente["y"],
            image_path=ingrediente["imagem"],
            tilesize=36
        )

        self.grupo_coletaveis.add(item)
        self.grupo_sprites.add(item)

        return item

    # CRIA UM ITEM PELO NOME E PELA POSIÇÃO
    def adicionar_por_nome(self, nome, x, y):

        if nome not in self.itens:
            print(f"Item não encontrado: {nome}")
            return None

        ingrediente = {
            "nome": nome,
            "x": x,
            "y": y,
            "imagem": self.itens[nome]
        }

        return self.adicionar(ingrediente)

    # ATUALIZA A COLETA
    def atualizar(self):

        area_coleta = self.player.rect.inflate(
            -self.player.rect.width // 2,
            -self.player.rect.height // 2
        )

        for item in list(self.grupo_coletaveis):

            if area_coleta.colliderect(item.rect):

                adicionado = self.inventario.adicionar_item(
                    item.nome,
                    item.image
                )

                if adicionado:
                    print(f"Você coletou: {item.nome}")

                    self.itens_coletados.append({
                        "nome": item.nome,
                        "imagem": item.image
                    })

                    item.kill()

                else:
                    print("Inventário cheio! O item continua no chão.")
