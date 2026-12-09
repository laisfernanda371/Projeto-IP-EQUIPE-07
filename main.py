import pygame
from pygame import *
from sys import exit

from interface.scream import *
from interface.telas import *

from classes.player import Player
from classes.camera import Camera
from classes.npcs import Casaveis, NPC
from classes.inventary import Inventario
from classes.inimigos import Inimigo
from classes.combat import Combate
from classes.Dialogues import Dialogo
from classes.coleta import Coletaveis
from classes.forja import Forja
from classes.gerenciador_coleta import GerenciadorColeta
import xml.etree.ElementTree as ET
from classes.gerenciador_mapas import GerenciadorMapas
pygame.init()

#Mapas
#codigo para carregar colisao e mapa(vou criar um classe para mapas dps)
pode_trocar_mapa = True
mapa_atual = "vila"
import xml.etree.ElementTree as ET

def carregar_colisoes(caminho_tmx):
    raiz = ET.parse(caminho_tmx).getroot()
    rects = []
    for grupo in raiz.iter("objectgroup"):
        if grupo.get("name") == "colisao":
            for o in grupo.iter("object"):
                rects.append(pygame.Rect(
                    float(o.get("x")), float(o.get("y")),
                    float(o.get("width", 0)), float(o.get("height", 0))
                ))
    return rects

COLISOES = {
    "vila": carregar_colisoes(
        "assets/graphics/mapas/mapa principal.tmx"
    ),

    "dungeon": carregar_colisoes(
        "assets/graphics/mapas/dungeon.tmx"
    )
}

ENTRADA_DUNGEON = pygame.Rect(935, 1090, 48, 30)
SAIDA_DUNGEON = pygame.Rect(100, 100, 64, 64)

def pes_do_player(r):
    return pygame.Rect(r.x + r.w * 0.25, r.bottom - r.h * 0.25, r.w * 0.5, r.h * 0.25)

def bate(player, mapa):
    pes = pes_do_player(player.rect)
    return any(pes.colliderect(r) for r in COLISOES[mapa])




menu = Menu()
#criando a tela  em forma de dicionario porque
tela_vitoria =  {
    "princesa": TelaFinal('assets/sprites/vitoria.jpeg'),
    "camponesa": TelaFinal('assets/sprites/vitoria_camponesa.jpeg'),
    "jonassnow": TelaFinal('assets/sprites/vitoria_jonassnow.jpeg'),
}
# guarda com qual noiva o jogador casou (como ainda nao tem nenhuma deixei none so que nao sei se vai funcionar ou se tem que colocar alguma)
noiva_casada = None
tela_derrota = TelaFinal('assets/sprites/derrota.jpeg')
estado = "menu"

clock = pygame.time.Clock()


while True:

    dt = clock.tick(FPS) / 1000

    # EVENTOS

    if estado == "jogo":
        if player.health <= 0:
            estado = "derrota"

    for event in pygame.event.get():

        if event.type == QUIT:
            pygame.quit()
            exit()

        # MENU

        if estado == "menu":

            if menu.verificar_clique(event):

                todas_sprites = Camera()
                gerenciador_mapas = GerenciadorMapas(todas_sprites)
                mapa_atual = "vila"
                grupo_npcs = pygame.sprite.Group()

                # PLAYER
                player = Player(tamanho_na_tela=(90, 90))
                todas_sprites.add(player)

                # POSIÇÃO DO NPC
                posicao_npc = (
                    player.rect.x + 100,
                    player.rect.y
                )

                combate = Combate()
                dialogo = Dialogo()
                inimigo = Inimigo(player)
                gerenciador_mapas.adicionar_sprite("vila", inimigo)
                inventario = Inventario()
                gerenciador_coleta = GerenciadorColeta(player, inventario, gerenciador_mapas.grupos_mapas["vila"])
                # FORJA
                forja = Forja()
                pergunta_forja_ativa = False

                # IMAGEM DO NPC
                imagem_npc = pygame.image.load('assets/sprites/rich_npc down.png').convert_alpha()

                falas_rica = [
                    "Olá! Meu pai é o maior comerciante da cidade.",
                    "Adoro joias que brilham como o sol...",
                    "Um anel de ouro com rubi seria perfeito para mim."
                ]

                # CRIAÇÃO DO NPC
                rich_npc = Casaveis(
                    nome="Filha do comerciante",
                    posicao=posicao_npc,
                    grupo=[gerenciador_mapas.grupos_mapas["vila"], grupo_npcs],
                    imagem=imagem_npc,
                    dialogos_dicas=falas_rica,
                    anel_correto="Anel de Ouro com Rubi",
                    fala_casamento="É perfeito! Eu aceito me casar com você!",
                    fala_rejeicao="Oh... esse não é o anel certo para mim."
                )

                # AJUSTA O TAMANHO DO NPC
                rich_npc.image = pygame.transform.scale(
                    imagem_npc,
                    player.tamanho
                )

                rich_npc.rect = rich_npc.image.get_rect(
                    topleft=posicao_npc
                )

                # BIGORNA
                bigorna = Coletaveis(
                    nome="Bigorna",
                    x=1369.5,
                    y=756,
                    image_path="assets/sprites/Props/Bigorna.png",
                    tilesize=45
                )

                gerenciador_mapas.adicionar_sprite("vila", bigorna)

                # Ativa os sprites da vila na câmera ao iniciar o jogo
                todas_sprites.add(gerenciador_mapas.grupos_mapas["vila"])

                estado = "jogo"

        # JOGO

        elif estado == "jogo":

            # INVENTÁRIO (devolve o item quando R é pressionado com inventário aberto)
            item_dropado = inventario.eventos(event)

            if item_dropado is not None:
                novo_item = Coletaveis(
                    nome=item_dropado["nome"],
                    x=player.rect.x + 110,
                    y=player.rect.y + 30,
                    imagem_pronta=item_dropado["imagem_original"],
                    tilesize=36
                )
                
                gerenciador_mapas.adicionar_sprite(mapa_atual, novo_item)
                gerenciador_coleta.grupo_coletaveis.add(novo_item)


            gerenciador_coleta.atualizar()

            # INTERAÇÕES COM O MOUSE
            if event.type == pygame.MOUSEBUTTONDOWN:

                # BOTÃO ESQUERDO
                if event.button == 1:
                    mouse = pygame.Vector2(pygame.mouse.get_pos()) / todas_sprites.zoom
                    coordenadas_mundo = mouse + todas_sprites.deslocamento
                    print("Coordenadas do mundo:", coordenadas_mundo)
                    if dialogo.ativo:

                        if not pergunta_forja_ativa:
                            dialogo.avancar()

                    else:
                        ingrediente = combate.atacar(inimigo)
                        if ingrediente:
                            gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]
                            gerenciador_coleta.adicionar(ingrediente)

                # BOTÃO DIREITO
                elif event.button == 3:

                    dialogo.fechar()
                    pergunta_forja_ativa = False

            # TECLADO
            if event.type == pygame.KEYDOWN:
                # TESTE (apagar depois): V/C/J = vitória de cada noiva, F = derrota
                if event.key == pygame.K_v:
                    noiva_casada = "princesa"
                    estado = "vitoria"
                if event.key == pygame.K_c:
                    noiva_casada = "camponesa"
                    estado = "vitoria"
                if event.key == pygame.K_j:
                    noiva_casada = "jonassnow"
                    estado = "vitoria"
                if event.key == pygame.K_f:
                    estado = "derrota"

                if event.key == pygame.K_e:

                    if not dialogo.ativo:

                        distancia_bigorna = pygame.Vector2(
                            player.rect.center
                        ).distance_to(
                            pygame.Vector2(bigorna.rect.center)
                        )

                        # INTERAÇÃO COM A BIGORNA
                        if distancia_bigorna <= 60:

                            resultado = forja.fabricar(inventario)

                            print(resultado)

                            dialogo.iniciar([resultado])

                        # INTERAÇÃO COM NPC
                        else:

                            for npc in grupo_npcs:

                                if npc.esta_perto(player.rect):

                                    dialogo.iniciar(falas_rica)
                                    break
         # Se o jogo está na tela de vitória perguntam se clicaram na tela caso sim ela volta para o menu (na derrota é igual)
        elif estado == "vitoria":
            if tela_vitoria[noiva_casada].verificar_clique(event):
                estado = "menu"

        elif estado == "derrota":
            if tela_derrota.verificar_clique(event):
                estado = "menu"
    # DESENHO

    if estado == "menu":

        menu.desenhar(tela)

    elif estado == "jogo":

        tela.fill((0, 0, 0))

        # ATUALIZA OS SPRITES
        pos_ant = player.rect.copy()
        todas_sprites.update(dt)

        # COLISÃO COM CASAS, CERCAS, ETC.
        if bate(player, mapa_atual):
            novo = player.rect.copy()
            player.rect.topleft = (novo.x, pos_ant.y)      # tenta só andar em X
            if bate(player, mapa_atual):
                player.rect.x = pos_ant.x
            player.rect.y = novo.y                          # tenta só andar em Y
            if bate(player, mapa_atual):
                player.rect.y = pos_ant.y
        if pode_trocar_mapa:

            if mapa_atual == "vila":

                if player.rect.colliderect(ENTRADA_DUNGEON):

                    mapa_atual = gerenciador_mapas.change_map(
                        "dungeon",
                        player,
                        (65, 155)
                    )

                    pode_trocar_mapa = False

            elif mapa_atual == "dungeon":

                if player.rect.colliderect(SAIDA_DUNGEON):

                    mapa_atual = gerenciador_mapas.change_map(
                        "vila",
                        player,
                        (900, 1101.5)
                    )

                    pode_trocar_mapa = False

        else:

            # Só libera outra transição quando sair da região de saída
            if mapa_atual == "vila":

                if not player.rect.colliderect(ENTRADA_DUNGEON):
                    pode_trocar_mapa = True

            elif mapa_atual == "dungeon":

                if not player.rect.colliderect(SAIDA_DUNGEON):
                    pode_trocar_mapa = True
        # CÂMERA
        todas_sprites.custom_draw(player)

        # INVENTÁRIO
        inventario.desenhar(tela)

        # DIÁLOGOS
        dialogo.desenhar(tela)
    # Se o jogo está na tela de vitória, desenha ela
    elif estado == "vitoria":
        tela_vitoria[noiva_casada].desenhar(tela)

    # Se está na de derrota, desenha a de derrota
    elif estado == "derrota":
        tela_derrota.desenhar(tela)


    pygame.display.update()
