import pygame

class DynamicSolid(pygame.Rect):  # NOTA: por enquanto só funciona colisões dinamico -> estatico, e não dinamico -> dinamico
                     # (a não ser que você trate um dos sólidos como estatico)

    def __init__(self, rect : pygame.Rect):
        super().__init__(rect)
        self.velocity = pygame.Vector2(0, 0)

    def update_pos(self, dt: float): # atualiza a posição baseado em dt e a velocidade
        self.x += self.velocity.x * dt
        self.y += self.velocity.y * dt

    def unclip(self, rect: pygame.Rect):

        if self.velocity.x != 0: # transforma uma das componentes da velocidade em 1
            dx = self.velocity.x / abs(self.velocity.x)
            dy = self.velocity.y / abs(self.velocity.x)
        elif self.velocity.y != 0:
            dx = self.velocity.x / abs(self.velocity.y)
            dy = self.velocity.y / abs(self.velocity.y)
        else:
            return # se as duas componentes forem 0, espera uma próxima chamada válida

        back_x = back_y = 0 # contagem separada para manter a precisão do float

        while rect.colliderect(self.move(back_x, back_y)): # regride o movimento até não colidir
            back_x -= dx
            back_y -= dy

        if (rect.colliderect(self.move(back_x - 1, back_y)) or
            rect.colliderect(self.move(back_x + 1, back_y))): # move um pixel para cada lado para manter uma das componentes
            self.center = self.move(back_x, 0).center                # da velocidade
        elif (rect.colliderect(self.move(back_x, back_y - 1)) or
            rect.colliderect(self.move(back_x, back_y + 1))):
            self.center = self.move(0, back_y).center
        else:
            self.center = self.move(back_x, back_y).center # caso de colisão de canto

        return

    def unclip_list(self, rect_list : list):    # aplica unclip a uma série de objetos sólidos
        for rect in rect_list:
            if rect.colliderect(self):
                self.unclip(rect)

