class GerenciadorMapas:
    def __init__(self):
        self.mapa_atual = "vila"
        self.mapas = {
             "vila": "assets/graphics/ground.png",
            "dungeon": "assets/graphics/mapas/dungeon.png"
        }
    def change_map(self, new_map, player, camera, spawn):
        self.current_map = new_map

        camera.trocar_mapa(self.mapas[new_map])

        player.rect.topleft = spawn