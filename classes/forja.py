
import pygame


class Forja:

    def __init__(self, tilesize=36):

        self.receitas = {

            "anel camponesa": {
                "ingredientes": [
                    "colheitasol",
                    "ligoteanao",
                    "lagrimaconceito"
                ],

                "imagem": pygame.transform.smoothscale(
                    pygame.image.load(
                        "assets/sprites/itensjogo/anelcamponesa.png"
                    ).convert_alpha(),
                    (tilesize, tilesize)
                )
            },

            "anel princesa": {
                "ingredientes": [
                    "carretelelfico",
                    "esmeraldab",
                    "pedraambar"
                ],

                "imagem": pygame.transform.smoothscale(
                    pygame.image.load(
                        "assets/sprites/itensjogo/Anel Esmeralda das Vinhas.png"
                    ).convert_alpha(),
                    (tilesize, tilesize)
                )
            },

            "anel jonassnow": {
                "ingredientes": [
                    "olhosbalkior",
                    "podenebulosa",
                    "petalalunar"
                ],

                "imagem": pygame.transform.smoothscale(
                    pygame.image.load(
                        "assets/sprites/itensjogo/anelmaga.png"
                    ).convert_alpha(),
                    (tilesize, tilesize)
                )
            }
        }


    def fabricar(self, inventario):

        # Lista os nomes dos itens presentes no inventário
        itens_no_inv = [
            slot["nome"]
            for slot in inventario.slots
            if slot is not None
        ]

        # Verifica cada receita
        for nome_anel, dados in self.receitas.items():

            ingredientes = dados["ingredientes"]

            # Verifica se possui todos os ingredientes
            if all(
                item in itens_no_inv
                for item in ingredientes
            ):

                # Remove os ingredientes utilizados
                for ingrediente in ingredientes:

                    for i in range(len(inventario.slots)):

                        slot = inventario.slots[i]

                        if (
                            slot is not None
                            and slot["nome"] == ingrediente
                        ):

                            inventario.slots[i] = None
                            break

                # Adiciona o anel ao inventário
                inventario.adicionar_item(
                    nome_anel,
                    dados["imagem"]
                )

                return f"Você fabricou: {nome_anel}!"

        # Caso não tenha os ingredientes
        return "Você ainda não tem os 3 itens necessários para um anel."
