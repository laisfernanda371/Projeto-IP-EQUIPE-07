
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

            "Anel Balkior": {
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

        # NOMES DOS ITENS NO INVENTÁRIO
        itens_no_inv = [
            slot["nome"]
            for slot in inventario.slots
            if slot is not None
        ]

        # VERIFICA TODAS AS RECEITAS
        for nome_anel, dados in self.receitas.items():

            ingredientes = dados["ingredientes"]

            # VERIFICA SE POSSUI TODOS OS INGREDIENTES
            if all(
                ingrediente in itens_no_inv
                for ingrediente in ingredientes
            ):

                # REMOVE OS INGREDIENTES
                for ingrediente in ingredientes:

                    for i, slot in enumerate(inventario.slots):

                        if (
                            slot is not None
                            and slot["nome"] == ingrediente
                        ):

                            inventario.slots[i] = None
                            break

                # ADICIONA O ANEL FABRICADO
                inventario.adicionar_item(
                    nome_anel,
                    dados["imagem"]
                )

                return f"Você fabricou: {nome_anel}!"

        # NENHUMA RECEITA DISPONÍVEL
        return "Nenhum item pra forjar, dê uma volta."
