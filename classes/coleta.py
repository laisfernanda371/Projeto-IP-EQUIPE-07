import pygame

class Coletaveis(pygame.sprite.Sprite):
    def __init__(self, nome, x, y, image_path=None, imagem_pronta=None, tilesize=36):
        super().__init__()
        self.nome = nome

        if imagem_pronta is not None:
            self.image = pygame.transform.smoothscale(imagem_pronta, (tilesize, tilesize))
        else:
            imagem_original = pygame.image.load(image_path).convert_alpha()
            self.image = pygame.transform.smoothscale(imagem_original, (tilesize, tilesize))

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)


class Forja:
    def __init__(self, tilesize=36):
        self.receitas = {
            "anel camponesa": {
                "ingredientes": ["colheitasol", "ligoteanao", "lagrimaconceito"],
                "imagem": pygame.transform.smoothscale(
                    pygame.image.load("sprites/itensjogo/anelcamponesa.png").convert_alpha(),
                    (tilesize, tilesize)
                )
            },
            "anel princesa": {
                "ingredientes": ["carretelelfico", "esmeraldab", "pedraambar"],
                "imagem": pygame.transform.smoothscale(
                    pygame.image.load("sprites/itensjogo/anelesmeralda.png").convert_alpha(),
                    (tilesize, tilesize)
                )
            },
            "anel jonassnow": {
                "ingredientes": ["olhosbalkior", "podenebulosa", "petalalunar"],
                "imagem": pygame.transform.smoothscale(
                    pygame.image.load("sprites/itensjogo/anelmaga.png").convert_alpha(),
                    (tilesize, tilesize)
                )
            }
        }

    def fabricar(self, inventario):
        itens_no_inv = [slot["nome"] for slot in inventario.slots if slot is not None]

        for nome_anel, dados in self.receitas.items():
            ingredientes = dados["ingredientes"]

            if all(item in itens_no_inv for item in ingredientes):
                for ing in ingredientes:
                    for i in range(5):
                        if inventario.slots[i] is not None and inventario.slots[i]["nome"] == ing:
                            inventario.slots[i] = None
                            break

                inventario.adicionar_item(nome_anel, dados["imagem"])
                return f"Você fabricou: {nome_anel}!"

        return "Você ainda não tem os 3 itens necessários para um anel."
