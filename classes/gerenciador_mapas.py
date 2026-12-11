import pygame

class GerenciadorMapas:

    def __init__(self, camera):

        self.mapa_atual = "vila"
        self.camera = camera

        self.mapas = {
            "vila": "assets/graphics/ground.png",
            "dungeon": "assets/graphics/mapas/dungeon.png",
            "masmorra": "assets/graphics/mapas/masmorra3.png"
        }

        # Cada mapa tem seu próprio grupo de sprites
        self.grupos_mapas = {
            "vila": pygame.sprite.Group(),
            "dungeon": pygame.sprite.Group(),
            "masmorra": pygame.sprite.Group()
        }

    def change_map(self, new_map, player, spawn):

        if new_map not in self.mapas:
            return self.mapa_atual

        # Retira os sprites do mapa anterior da câmera
        for sprite in list(self.camera.sprites()):
            if sprite != player:
                self.camera.remove(sprite)

        # Atualiza o mapa atual
        self.mapa_atual = new_map

        # Troca o fundo
        self.camera.trocar_mapa(self.mapas[new_map])

        # Reposiciona o jogador
        player.rect.topleft = spawn

        # Adiciona os objetos pertencentes ao novo mapa
        self.camera.add(player)
        self.camera.add(self.grupos_mapas[new_map])

        return self.mapa_atual

    def adicionar_sprite(self, mapa, sprite):
        if mapa not in self.grupos_mapas:
            return

        self.grupos_mapas[mapa].add(sprite)
        if mapa == self.mapa_atual:
            self.camera.add(sprite)
