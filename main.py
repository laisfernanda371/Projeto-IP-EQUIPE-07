import pygame
from pygame import *
from sys import exit
import xml.etree.ElementTree as ET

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
from classes.gerenciador_mapas import GerenciadorMapas

pygame.init()

# MAPAS
pode_trocar_mapa = True
mapa_atual = "vila"


def carregar_colisoes(caminho_tmx):
    raiz = ET.parse(caminho_tmx).getroot()
    rects = []

    for grupo in raiz.iter("objectgroup"):
        if grupo.get("name") == "colisao":
            for o in grupo.iter("object"):
                rects.append(pygame.Rect(
                    float(o.get("x")),
                    float(o.get("y")),
                    float(o.get("width", 0)),
                    float(o.get("height", 0))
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

# Mantive as coordenadas de transição que já estavam no seu código.
ENTRADA_DUNGEON = pygame.Rect(935, 1090, 48, 30)
SAIDA_DUNGEON = pygame.Rect(100, 100, 64, 64)


def pes_do_player(r):
    return pygame.Rect(
        r.x + r.w * 0.25,
        r.bottom - r.h * 0.25,
        r.w * 0.5,
        r.h * 0.25
    )


def bate(player, mapa):
    pes = pes_do_player(player.rect)
    return any(pes.colliderect(r) for r in COLISOES[mapa])


menu = Menu()

tela_vitoria = {
    "princesa": TelaFinal("assets/sprites/vitoria.jpeg"),
    "camponesa": TelaFinal("assets/sprites/vitoria_camponesa.jpeg"),
    "jonassnow": TelaFinal("assets/sprites/vitoria_jonassnow.jpeg"),
}

noiva_casada = None
tela_derrota = TelaFinal("assets/sprites/derrota.jpeg")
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
                pode_trocar_mapa = True

                grupo_npcs = pygame.sprite.Group()
                grupo_vila = gerenciador_mapas.grupos_mapas["vila"]

                # PLAYER
                player = Player(tamanho_na_tela=(90, 90))
                player.rect.center = (958, 689)
                todas_sprites.add(player)

                combate = Combate()
                dialogo = Dialogo()

                # POSICOES DOS ESQUELETOS NA DUNGEON
                # POSICOES DOS ESQUELETOS NA DUNGEON
                posicoes_esqueletos = [
                    (810, 230),
                    (600.5, 500.5),
                    (948, 382),
                    (1098, 191.5),
                    (1525.5, 879),
                    (1221.5, 84),
                    (1155.5, 898)
                ]

                inimigos = []

                for posicao in posicoes_esqueletos:
                    inimigo = Inimigo(player)

                    # Define a posição desejada pelo centro do sprite
                    inimigo.rect.center = posicao

                    # Sincroniza a posição usada pela IA
                    inimigo.pos = pygame.Vector2(inimigo.rect.topleft)

                    # Atualiza o centro da área de patrulha
                    inimigo.centro_patrulha = pygame.Vector2(inimigo.rect.center)

                    # Adiciona à dungeon
                    gerenciador_mapas.adicionar_sprite("dungeon", inimigo)

                    inimigos.append(inimigo)

                inventario = Inventario()
                gerenciador_coleta = GerenciadorColeta(
                    player,
                    inventario,
                    grupo_vila
                )

                # FORJA
                forja = Forja()
                pergunta_forja_ativa = False


                # SPRITES NPCS
                imagem_rich = pygame.image.load("assets/sprites/rich_npc down.png").convert_alpha()
                imagem_camponesa = pygame.image.load("assets/sprites/camponesa_npc.png").convert_alpha()
                imagem_jonassnow = pygame.image.load("assets/sprites/jonassnow_npc.png").convert_alpha()

                # RICH NPC
                rich_npc = Casaveis(
                    nome="Filha do comerciante",
                    posicao=(0, 0),
                    grupo=[grupo_vila, grupo_npcs],
                    imagem=imagem_rich,
                    dialogos_dicas=[
                        "Olá! Meu pai é o maior comerciante da cidade.",
                        "Adoro joias que brilham como o sol...",
                        "Um anel de ouro com rubi seria perfeito para mim."
                    ],
                    anel_correto="Anel de Ouro com Rubi",
                    fala_casamento="É perfeito! Eu aceito me casar com você!",
                    fala_rejeicao="Oh... esse não é o anel certo para mim."
                )
                rich_npc.rect.center = (867.5, 319)

                # CAMPONESA
                camponesa_npc = Casaveis(
                    nome="",
                    posicao=(0, 0),
                    grupo=[grupo_vila, grupo_npcs],
                    imagem=imagem_camponesa,
                    dialogos_dicas=[],
                    anel_correto="",
                    fala_casamento="",
                    fala_rejeicao=""
                )
                camponesa_npc.rect.center = (463, 355.5)

                # JONASSNOW
                jonassnow_npc = Casaveis(
                    nome="",
                    posicao=(0, 0),
                    grupo=[grupo_vila, grupo_npcs],
                    imagem=imagem_jonassnow,
                    dialogos_dicas=[],
                    anel_correto="",
                    fala_casamento="",
                    fala_rejeicao=""
                )
                jonassnow_npc.rect.center = (1395, 755.5)

                # BIGORNA
                bigorna = Coletaveis(
                    nome="Bigorna",
                    x=1346,
                    y=678,
                    image_path="assets/sprites/Props/Bigorna.png",
                    tilesize=45
                )
                gerenciador_mapas.adicionar_sprite("vila", bigorna)

                # Ativa os sprites da vila na câmera ao iniciar o jogo.
                todas_sprites.add(grupo_vila)

                estado = "jogo"

        # JOGO
        elif estado == "jogo":

            # INVENTÁRIO: devolve o item quando R é pressionado.
            item_dropado = inventario.eventos(event)

            if item_dropado is not None:
                novo_item = Coletaveis(
                    nome=item_dropado["nome"],
                    x=player.rect.x + 150,
                    y=player.rect.y + 50,
                    imagem_pronta=item_dropado["imagem_original"],
                    tilesize=36
                )

                gerenciador_mapas.adicionar_sprite(mapa_atual, novo_item)
                gerenciador_coleta.grupo_coletaveis.add(novo_item)

            gerenciador_coleta.atualizar()

            # INTERAÇÕES COM O MOUSE
            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:
                    mouse = pygame.Vector2(
                        pygame.mouse.get_pos()
                    ) / todas_sprites.zoom

                    coordenadas_mundo = mouse + todas_sprites.deslocamento
                    print("Coordenadas do mundo:", coordenadas_mundo)

                    if dialogo.ativo:
                        if not pergunta_forja_ativa:
                            dialogo.avancar()
                    else:
                        ingrediente = combate.atacar(inimigo)

                        if ingrediente:
                            gerenciador_coleta.grupo_sprites = (
                                gerenciador_mapas.grupos_mapas[mapa_atual]
                            )
                            gerenciador_coleta.adicionar(ingrediente)

                elif event.button == 3:
                    dialogo.fechar()
                    pergunta_forja_ativa = False

            # TECLADO
            if event.type == pygame.KEYDOWN:

                # TESTES DE VITÓRIA/DERROTA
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

                if event.key == pygame.K_e and not dialogo.ativo:

                    distancia_bigorna = pygame.Vector2(
                        player.rect.center
                    ).distance_to(
                        pygame.Vector2(bigorna.rect.center)
                    )

                    # INTERAÇÃO COM A BIGORNA
                    if distancia_bigorna <= 30:
                        resultado = forja.fabricar(inventario)
                        print(resultado)
                        dialogo.iniciar([resultado])

                    # INTERAÇÃO COM NPCs
                    else:
                        for npc in grupo_npcs:
                            if npc.esta_perto(player.rect):
                                # Cada NPC usa os próprios diálogos.
                                if npc.dialogos:
                                    dialogo.iniciar(npc.dialogos)
                                break

        # TELA DE VITÓRIA
        elif estado == "vitoria":
            if tela_vitoria[noiva_casada].verificar_clique(event):
                estado = "menu"

        # TELA DE DERROTA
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
            player.rect.topleft = (novo.x, pos_ant.y)

            if bate(player, mapa_atual):
                player.rect.x = pos_ant.x

            player.rect.y = novo.y

            if bate(player, mapa_atual):
                player.rect.y = pos_ant.y

        # TROCA DE MAPA
        if pode_trocar_mapa:

            if mapa_atual == "vila":
                if player.rect.colliderect(ENTRADA_DUNGEON):
                    mapa_atual = gerenciador_mapas.change_map(
                        "dungeon",
                        player,
                        (65, 155)
                    )

                    gerenciador_coleta.grupo_sprites = (
                        gerenciador_mapas.grupos_mapas[mapa_atual]
                    )
                    pode_trocar_mapa = False

            elif mapa_atual == "dungeon":
                if player.rect.colliderect(SAIDA_DUNGEON):
                    mapa_atual = gerenciador_mapas.change_map(
                        "vila",
                        player,
                        (900, 1101.5)
                    )

                    gerenciador_coleta.grupo_sprites = (
                        gerenciador_mapas.grupos_mapas[mapa_atual]
                    )
                    pode_trocar_mapa = False

        else:
            # Libera outra transição somente depois de sair da região.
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

    elif estado == "vitoria":
        tela_vitoria[noiva_casada].desenhar(tela)

    elif estado == "derrota":
        tela_derrota.desenhar(tela)

    pygame.display.update()
