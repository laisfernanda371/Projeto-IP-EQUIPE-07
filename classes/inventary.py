import pygame

class Inventario:

  def __init__(self, largura_tela=1280, altura_tela=720):
    self.slots = [None] * 5
    self.slot_selecionado = 0
    self.aberto = False

    self.fonte=pygame.font.SysFont('arial',18,bold=True)

    # Carrega e redimensiona hud
    hud_original = pygame.image.load('assets/sprites/hud.png').convert_alpha()
    self.largura_hud = 500
    self.altura_hud = 204
    self.hud_img = pygame.transform.scale(hud_original, (self.largura_hud, self.altura_hud))

    # Centraliza no meio da tela
    self.x = (largura_tela - self.largura_hud) // 2
    self.y = (altura_tela - self.altura_hud) // 2
    self.rect = self.hud_img.get_rect(topleft=(self.x, self.y))

    # Configuração dos 5 slots
    self.tamanho_slot = 58
    espacamento = 66
    margem_esquerda = 89
    margem_topo = 67

    self.posicoes_slots = [(self.x + margem_esquerda + (i * espacamento), self.y + margem_topo) for i in range(5)]

  def adicionar_item(self, nome, imagem_item):
    for slot in self.slots:# verifica se o item existe para add +1
      if slot is not None and slot["nome"] == nome:
        slot["quantidade"]+=1
        return True
      
    # Redimensiona automaticamente o ícone do item para caber dentro do slot/add item 1 slot vazio
    icone_ajustado = pygame.transform.scale(imagem_item, (self.tamanho_slot - 10, self.tamanho_slot - 10))
    for i in range(5):
      if self.slots[i] is None:
        self.slots[i] = {
            "nome": nome,
            "imagem": icone_ajustado,
            "imagem_original": imagem_item,
            "quantidade": 1
        }
        return True
    return False

  def adicionar_item_prioritario(self, nome, imagem_item):
    for slot in self.slots:
      if slot is not None and slot["nome"] == nome:
        slot["quantidade"] += 1
        return True

    ingredientes_anel_balkior = ["olhosbalkior", "podenebulosa", "petalalunar"]
    for i, slot in enumerate(self.slots):
      if slot is not None and slot["nome"] not in ingredientes_anel_balkior:
        icone_ajustado = pygame.transform.scale(imagem_item, (self.tamanho_slot - 10, self.tamanho_slot - 10))
        self.slots[i] = {"nome": nome, "imagem": icone_ajustado, "imagem_original": imagem_item, "quantidade": 1}
        return True

    return self.adicionar_item(nome, imagem_item)

  def remover_item(self):
    item = self.slots[self.slot_selecionado]
    if item is not None:
      item["quantidade"] -= 1
      if item["quantidade"] <= 0:
        self.slots[self.slot_selecionado] = None
      return item
    return None

  def contar_item(self,nome):
    total=0
    for slot in self.slots:
      if slot is not None and slot["nome"]==nome:
        total+=slot["quantidade"]
    return total

  def eventos(self, event):
    if event.type == pygame.KEYDOWN:
      if event.key == pygame.K_q:
        self.aberto = not self.aberto

      if self.aberto:
        if event.key == pygame.K_1:
          self.slot_selecionado = 0

        elif event.key == pygame.K_2:
          self.slot_selecionado = 1

        elif event.key == pygame.K_3:
          self.slot_selecionado = 2

        elif event.key == pygame.K_4:
          self.slot_selecionado = 3

        elif event.key == pygame.K_5:
          self.slot_selecionado = 4

        elif event.key == pygame.K_r:
          return self.remover_item()

    # Troca de slot pela rodinha do mouse (scroll), igual ao Minecraft
    elif event.type == pygame.MOUSEWHEEL:
      self.slot_selecionado = (self.slot_selecionado - event.y) % 5

    return None

  def desenhar(self, superficie):
    if not self.aberto:
      return

    superficie.blit(self.hud_img, self.rect)

    for i in range(5):
      pos_x, pos_y = self.posicoes_slots[i]

      if self.slots[i] is not None:
        # Centraliza o ícone dentro do quadrado do slot
        superficie.blit(self.slots[i]["imagem"], (pos_x + 4, pos_y + 4))

        quantidade = self.slots[i]["quantidade"]
        qtd_texto=self.fonte.render(str(self.slots[i]["quantidade"]), True, (255, 255, 255))
        rect_texto=qtd_texto.get_rect(bottomright=(pos_x+self.tamanho_slot-4,pos_y+self.tamanho_slot-2))

        superficie.blit(qtd_texto, rect_texto)

      # Borda branca no slot selecionado
      if i == self.slot_selecionado:
        pygame.draw.rect(
            superficie,
            (255, 255, 255),
            (pos_x, pos_y, self.tamanho_slot, self.tamanho_slot),
            3,
        )
