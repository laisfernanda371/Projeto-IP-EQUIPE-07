import pygame

class Inventario:

  def __init__(self,largura_tela=1280,altura_tela=720):
    self.slots=[None]*5
    self.slot_selecionado=0

    #Carrega e redmensionar hud
    hud_original=pygame.image.load('sprites/hud.png').convert_alpha()
    self.largura_hud=350
    self.altura_hud=143
    self.hud_img=pygame.transform.smoothscale(hud_original, (self.largura_hud, self.altura_hud))

    #Centraliza na parte inferior igual ao Minecraft
    self.x=(largura_tela-self.largura_hud)//2 #465
    self.y=altura_tela-self.altura_hud-15 #562
    self.rect=self.hud_img.get_rect(topleft=(self.x, self.y))

    #Configuração dos 5 slots
    self.tamanho_slot=52
    espacamento=64
    margem_esquerda=20
    margem_topo=45

    self.posicoes_slots=[(self.x+margem_esquerda+(i*espacamento),self.y+margem_topo)for i in range(5)]

  def adicionar_item(self, nome, imagem_item): #Redimensiona automaticamente o ícone do item para caber dentro do slot
    icone_ajustado=pygame.transform.smoothscale(imagem_item, (self.tamanho_slot - 8, self.tamanho_slot - 8))
    for i in range(5):
      if self.slots[i] is None:
        self.slots[i]={"nome": nome, "imagem": icone_ajustado}
        return True
    return False

  def eventos(self, event):
    #Troca de slot pelos números 1 a 5
    if event.type==pygame.KEYDOWN:
      if event.key==pygame.K_1:
        self.slot_selecionado=0

      elif event.key==pygame.K_2:
        self.slot_selecionado = 1

      elif event.key==pygame.K_3:
        self.slot_selecionado=2

      elif event.key==pygame.K_4:
        self.slot_selecionado=3

      elif event.key==pygame.K_5:
        self.slot_selecionado=4

    # Troca de slot pela rodinha do mouse (scroll), igual ao Minecraft
    elif event.type==pygame.MOUSEWHEEL:
      self.slot_selecionado=(self.slot_selecionado-event.y) % 5

  def desenhar(self, superficie):
    superficie.blit(self.hud_img, self.rect)

    for i in range(5):
      pos_x, pos_y=self.posicoes_slots[i]

      if self.slots[i] is not None: #Centraliza o ícone dentro do quadrado do slot
        superficie.blit(self.slots[i]["imagem"],(pos_x+4, pos_y+4))

      # Borda branca/amarela no slot selecionado
      if i == self.slot_selecionado:
        pygame.draw.rect(
            superficie,
            (255, 255, 255),
            (pos_x, pos_y, self.tamanho_slot, self.tamanho_slot),
            3,
        )
