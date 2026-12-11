
import pygame
from pygame import *
from sys import exit
import xml.etree.ElementTree as ET
import random
import math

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

#TRILHA SONORA
pygame.mixer.music.load("assets/music/crafting_game_music.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

# MAPAS
pode_trocar_mapa = True
mapa_atual = "vila"


def carregar_colisoes(caminho_tmx):
    raiz = ET.parse(caminho_tmx).getroot()
    largura_tile = int(raiz.get("tilewidth"))
    altura_tile = int(raiz.get("tileheight"))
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

    for camada in raiz.iter("layer"):
        if camada.get("name") == "colisao":
            colunas = int(camada.get("width"))
            numeros = [
                int(n)
                for n in camada.find("data").text.replace("\n", "").split(",")
                if n.strip()
            ]

            for i, gid in enumerate(numeros):
                if gid != 0:
                    rects.append(pygame.Rect(
                        (i % colunas) * largura_tile,
                        (i // colunas) * altura_tile,
                        largura_tile,
                        altura_tile
                    ))

    return rects


COLISOES = {
    "vila": carregar_colisoes("assets/graphics/mapas/mapa principal.tmx"),
    "dungeon": carregar_colisoes("assets/graphics/mapas/dungeon.tmx"),
    "masmorra": carregar_colisoes("assets/graphics/mapas/masmorra3.tmx")
}


# COORDENADAS DE TRANSIÇÃO
ENTRADA_DUNGEON = pygame.Rect(935, 1090, 48, 30)
SAIDA_DUNGEON = pygame.Rect(100, 100, 64, 64)

PORTA_MASMORRA = pygame.Rect(1450, 650, 150, 100)
RAIO_INTERACAO_PORTA_MASMORRA = 150
SPAWN_MASMORRA = (772, 80)
SAIDA_MASMORRA = pygame.Rect(660, 10, 90, 80)
VOLTA_VILA = (820, 1101)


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


def possui_item(inventario, nome):
    return any(
        slot is not None and slot.get("nome") == nome
        for slot in inventario.slots
    )


def possui_ingredientes(inventario, lista_ingredientes):
    return all(
        possui_item(inventario, ingrediente)
        for ingrediente in lista_ingredientes
    )


def desenhar_brilho_bau(tela, camera, posicao, tempo):
    deslocamento = camera.deslocamento
    zoom = camera.zoom

    posicao_tela = (pygame.Vector2(posicao) - deslocamento) * zoom
    centro = (
        int(posicao_tela.x - 1.5 * zoom),
        int(posicao_tela.y - 15 * zoom)
    )

    pulsacao = (math.sin(tempo * 0.004) + 1) / 2

    superficie = pygame.Surface(tela.get_size(), pygame.SRCALPHA)

    raio_externo = int((55 + pulsacao * 8) * zoom)
    raio_medio = int((42 + pulsacao * 5) * zoom)
    raio_interno = int((30 + pulsacao * 3) * zoom)

    pygame.draw.circle(superficie, (255, 180, 40, 12), centro, raio_externo)
    pygame.draw.circle(superficie, (255, 190, 65, 22), centro, raio_medio)
    pygame.draw.circle(superficie, (255, 210, 100, 28), centro, raio_interno)

    pygame.draw.circle(
        superficie,
        (255, 210, 100, 85),
        centro,
        raio_medio,
        max(1, int(2 * zoom))
    )

    tela.blit(superficie, (0, 0))


def processar_drops(ingredientes, gerenciador_coleta, gerenciador_mapas, mapa):
    if not ingredientes:
        return

    if isinstance(ingredientes, dict):
        ingredientes = [ingredientes]

    for ingrediente in ingredientes:
        item = gerenciador_coleta.adicionar_por_nome(ingrediente["nome"], int(ingrediente["x"] - 18), int(ingrediente["y"] - 18))
        if item is not None:
            gerenciador_mapas.adicionar_sprite(mapa, item)


def desenhar_mensagem_casamento(tela, mensagem, alpha=255):
    tela.fill((18, 18, 24))
    fonte = pygame.font.Font(None, 48)
    texto = fonte.render(mensagem, True, (255, 238, 190))
    caixa = pygame.Rect(0, 0, min(tela.get_width() - 60, texto.get_width() + 80), 130)
    caixa.center = tela.get_rect().center
    pygame.draw.rect(tela, (35, 30, 42), caixa, border_radius=12)
    pygame.draw.rect(tela, (190, 155, 95), caixa, 3, border_radius=12)
    texto_rect = texto.get_rect(center=caixa.center)
    tela.blit(texto, texto_rect)
    tela.set_alpha(alpha)


def desenhar_tela_morte(tela):
    tela.fill((0, 0, 0))
    fonte = pygame.font.Font(None, 76)
    texto = fonte.render("Você Morreu", True, (205, 205, 205))
    sombra = fonte.render("Você Morreu", True, (35, 35, 35))
    rect = texto.get_rect(center=(tela.get_width() // 2, tela.get_height() // 2))
    tela.blit(sombra, rect.move(3, 4))
    tela.blit(texto, rect)


menu = Menu()

noiva_casada = None
mensagem_casamento = ""
tempo_vitoria = 0.0
duracao_mensagem_casamento = 3.0
duracao_transicao_casamento = 1.25
bloqueio_saida_masmorra = False
estado = "menu"

clock = pygame.time.Clock()

while True:
    dt = clock.tick(FPS) / 1000

    if estado == "jogo":
        if player.health <= 0:
            estado = "derrota"

    if estado == "vitoria":
        tempo_vitoria += dt
        if tempo_vitoria >= duracao_mensagem_casamento + duracao_transicao_casamento:
            estado = "menu"

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        # MENU
        if estado == "menu":
            if menu.verificar_clique(event):

                todas_sprites = Camera()
                gerenciador_mapas = GerenciadorMapas(todas_sprites)
                mapa_atual = "vila"
                pode_trocar_mapa = True
                bloqueio_saida_masmorra = False

                menu_dungeon_ativo = False
                fonte_botoes = pygame.font.Font(None, 36)

                largura_tela, altura_tela = tela.get_size()

                rect_btn_masmorra = pygame.Rect(0, 0, 170, 50)
                rect_btn_masmorra.center = (
                    largura_tela // 2 - 110,
                    altura_tela // 2
                )

                rect_btn_dungeon = pygame.Rect(0, 0, 170, 50)
                rect_btn_dungeon.center = (
                    largura_tela // 2 + 110,
                    altura_tela // 2
                )

                grupo_npcs = pygame.sprite.Group()
                grupo_vila = gerenciador_mapas.grupos_mapas["vila"]

                # PLAYER
                player = Player(tamanho_na_tela=(90, 90))
                player.rect.center = (1013, 689)
                todas_sprites.add(player)

                combate = Combate()
                dialogo = Dialogo()

                # POSIÇÕES DOS ESQUELETOS EM CADA MAPA
                posicoes_dungeon = [(834, 245), (555, 359), (885, 436), (1115, 193), (924, 729), (1175, 860)]
                posicoes_masmorra = [(250, 300), (700, 300), (250, 650), (700, 650), (350, 1000), (700, 1000), (150, 160), (600, 150), (820, 250), (450, 780), (800, 1150), (650, 1200)]

                # Olhos de Balkior ficam exclusivos no baú. Os outros oito ingredientes
                # são distribuídos entre os monstros para não depender da sorte.
                todos_os_itens = ["colheitasol", "ligoteanao", "lagrimaconceito", "petalalunar", "podenebulosa", "carretel", "esmeralda", "pedraambar"]
                drops_garantidos_dungeon = ["colheitasol", "ligoteanao", "lagrimaconceito", "podenebulosa", "petalalunar", None]
                drops_garantidos_masmorra = ["carretel", "esmeralda", "pedraambar", None, None, None, None, None, None, None, None, None]
                inimigos_por_mapa = {"dungeon": [], "masmorra": []}

                for indice, posicao in enumerate(posicoes_dungeon):
                    drop = drops_garantidos_dungeon[indice]
                    drops = [drop] if drop else []
                    inimigo = Inimigo(player, item_drops=drops, drop_aleatorio=random.choice(todos_os_itens), chance_drop=0.20, colisoes=COLISOES["dungeon"])
                    inimigo.rect.center = posicao
                    inimigo.pos = pygame.Vector2(inimigo.rect.topleft)
                    inimigo.centro_patrulha = pygame.Vector2(inimigo.rect.center)
                    gerenciador_mapas.adicionar_sprite("dungeon", inimigo)
                    inimigos_por_mapa["dungeon"].append(inimigo)

                for indice, posicao in enumerate(posicoes_masmorra):
                    drop = drops_garantidos_masmorra[indice]
                    drops = [drop] if drop else []
                    inimigo = Inimigo(player, item_drops=drops, drop_aleatorio=random.choice(todos_os_itens), chance_drop=0.20, colisoes=COLISOES["masmorra"])
                    inimigo.rect.center = posicao
                    inimigo.pos = pygame.Vector2(inimigo.rect.topleft)
                    inimigo.centro_patrulha = pygame.Vector2(inimigo.rect.center)
                    gerenciador_mapas.adicionar_sprite("masmorra", inimigo)
                    inimigos_por_mapa["masmorra"].append(inimigo)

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
                imagem_rich = pygame.image.load(
                    "assets/sprites/rich_npc down.png"
                ).convert_alpha()

                imagem_camponesa = pygame.image.load(
                    "assets/sprites/camponesa_npc.png"
                ).convert_alpha()

                imagem_jonassnow = pygame.image.load(
                    "assets/sprites/jonassnow_npc.png"
                ).convert_alpha()

                # RICH NPC
                rich_npc = Casaveis(
                    nome="Filha do comerciante",
                    posicao=(0, 0),
                    grupo=[grupo_vila, grupo_npcs],
                    imagem=imagem_rich,

                    dialogos_dicas=["Não quero ouro frio de mercador.",
                                    "Se pedir minha mão, prenda com uma vinha que não cede,dourada como cabelos de elfos.",
                                    "Uma joia que carregue a beleza da floresta.",
                                    "Um anel que brilha como a Lua"],
                    anel_correto="anel princesa", #eu troquei o anel aqui porque nao tem anel de ouro com rubi no forja 
                    fala_casamento="É perfeito! Eu aceito me casar com você!",
                    fala_rejeicao="Oh... esse não é o anel certo para mim.",
                    etiqueta="princesa" #ir para tela de vitoria da princesa
                )
                rich_npc.rect.center = (867.5, 319)

                # CAMPONESA
                camponesa_npc = Casaveis(
                    nome="Camponesa",
                    posicao=(0, 0),
                    grupo=[grupo_vila, grupo_npcs],
                    imagem=imagem_camponesa,

                    dialogos_dicas=["Nao sou uma mulher de flores.",
                                    "Ja dobrei muitos metais mas nenhum e tao resistente quanto o dos anões.",
                                    "A verdadeira riqueza esta no campo,a algo mais caro do que uma farta colheita?",
                                    "Uma vez vi uma pedra Âmbar que parecia carregar o por do sol, amaria vê-la novamente"],
                    anel_correto="anel camponesa",
                    fala_casamento="Eu aceito!",   # se alguem for rever os dialogos pode trocar isso
                    fala_rejeicao="Esse não é o anel certo para mim.",
                    etiqueta="camponesa" 
                )
                camponesa_npc.rect.center = (463, 355.5)

                # JONASSNOW
                jonassnow_npc = Casaveis(
                    nome="Jonassnow",
                    posicao=(0, 0),
                    grupo=[grupo_vila, grupo_npcs],
                    imagem=imagem_jonassnow,
                    dialogos_dicas=[
                        "Do que adianta matar um dragão e não guarda um troféu?",
                        "Eu teria arrancado os olhos de balkior, mais brilhantes que rubis.",
                        "Imagine sua alma se contorcendo de ódio, chorando lágrimas de fogo!",
                        "Joias não me despertam nada, o único brilho que almejo e o rastro de uma nebulosa"
                    ],
                    anel_correto="Anel Balkior",
                    fala_casamento="Eu aceito!",
                    fala_rejeicao="Esse não é o anel certo para mim.",
                    etiqueta="jonassnow" 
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

                todas_sprites.add(grupo_vila)

                # BAÚ DA DUNGEON
                bau_posicao = (929.5, 200)
                bau_aberto = False
                bau_alcance = 50

                # NOTIFICAÇÃO DE ITEM ENCONTRADO
                mensagem_item = ""
                imagem_mensagem_item = None
                tempo_mensagem_item = 0
                fonte_mensagem_item = pygame.font.Font(None, 36)

                # NOTIFICAÇÃO DE RECEITA DESBLOQUEADA
                mensagem_receita = ""
                tempo_mensagem_receita = 0
                fonte_mensagem_receita = pygame.font.Font(None, 36)

                tempo_espera_receita = 0
                receitas_desbloqueadas = set()

                estado = "jogo"

        # JOGO
        elif estado == "jogo":

            # INVENTÁRIO: DEVOLVE O ITEM QUANDO R É PRESSIONADO
            item_dropado = inventario.eventos(event)

            if item_dropado is not None:
                novo_item = Coletaveis(
                    nome=item_dropado["nome"],
                    x=player.rect.centerx - 18,
                    y=player.rect.centery - 18,
                    imagem_pronta=item_dropado["imagem_original"],
                    tilesize=36,
                    animar_drop=True,
                    bloqueio_jogador=0.9
                )

                gerenciador_mapas.adicionar_sprite(mapa_atual, novo_item)
                gerenciador_coleta.grupo_coletaveis.add(novo_item)

            # INTERAÇÕES COM O MOUSE
            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:
                    mouse = pygame.Vector2(pygame.mouse.get_pos()) / todas_sprites.zoom
                    coordenadas_mundo = mouse + todas_sprites.deslocamento

                    print("Coordenadas do mundo:", coordenadas_mundo)

                    if menu_dungeon_ativo:
                        if rect_btn_dungeon.collidepoint(event.pos):
                            mapa_atual = gerenciador_mapas.change_map(
                                "dungeon",
                                player,
                                (65, 155)
                            )

                            gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]
                            menu_dungeon_ativo = False
                            pode_trocar_mapa = False

                        elif rect_btn_masmorra.collidepoint(event.pos):
                            mapa_atual = gerenciador_mapas.change_map(
                                "masmorra",
                                player,
                                SPAWN_MASMORRA
                            )

                            gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]
                            menu_dungeon_ativo = False
                            pode_trocar_mapa = False
                            bloqueio_saida_masmorra = True

                    elif dialogo.ativo:
                        if not pergunta_forja_ativa:
                            dialogo.avancar()

                    else:
                        ingredientes = combate.atacar(inimigos_por_mapa.get(mapa_atual, []))
                        processar_drops(ingredientes, gerenciador_coleta, gerenciador_mapas, mapa_atual)

                elif event.button == 3:
                    dialogo.fechar()
                    pergunta_forja_ativa = False
                    menu_dungeon_ativo = False

            # TECLADO
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_e and not dialogo.ativo:

                    # INTERAÇÃO COM O BAÚ
                    if mapa_atual == "dungeon" and not bau_aberto:

                        distancia_bau = pygame.Vector2(
                            player.rect.center
                        ).distance_to(pygame.Vector2(bau_posicao))

                        if distancia_bau <= bau_alcance:

                            imagem_item = pygame.image.load(
                                gerenciador_coleta.itens["olhosbalkior"]
                            ).convert_alpha()

                            adicionado = inventario.adicionar_item(
                                "olhosbalkior",
                                imagem_item
                            )

                            if adicionado:
                                bau_aberto = True

                                mensagem_item = "Você encontrou: Olhos de Balkior!"
                                imagem_mensagem_item = pygame.transform.scale(
                                    imagem_item,
                                    (48, 48)
                                )

                                tempo_mensagem_item = 3
                                print(mensagem_item)

                            else:
                                print(
                                    "Inventário cheio! Não foi possível pegar os Olhos de Balkior."
                                )

                    # INTERAÇÃO COM A BIGORNA
                    if mapa_atual == "vila":

                        distancia_bigorna = pygame.Vector2(
                            player.rect.center
                        ).distance_to(pygame.Vector2(bigorna.rect.center))

                        if distancia_bigorna <= 30:
                            resultado = forja.fabricar(inventario)
                            print(resultado)
                            dialogo.iniciar([resultado])

                        # INTERAÇÃO COM NPCs
                        else:
                            item = inventario.slots[inventario.slot_selecionado]  # item que está selecionado no inventário
                            for npc in grupo_npcs:
                                if npc.esta_perto(player.rect):
                                    # a entrega: vê se o NPC é uma noiva e se o item é um dos anéis
                                    if isinstance(npc, Casaveis) and item is not None and item["nome"] in forja.receitas:
                                        resultado, fala = npc.entregar_anel(item["nome"])

                                        if resultado == "FINAL_CASAMENTO":
                                            noiva_casada = npc.etiqueta
                                            nomes_noivas = {"princesa": "Princesa", "camponesa": "Camponesa", "jonassnow": "Maga"}
                                            mensagem_casamento = f"Você se casou com a {nomes_noivas.get(noiva_casada, 'Maga')}"
                                            tempo_vitoria = 0.0
                                            estado = "vitoria"
                                        else:
                                            estado = "derrota"
                                    # troquei pelo elif: se não entregou o anel, conversa normal
                                    elif npc.dialogos:
                                        dialogo.iniciar(npc.dialogos)
                                    break





        # A mensagem de casamento e a transição para o menu são automáticas.
        elif estado == "vitoria":
            pass

        # TELA DE MORTE
        elif estado == "derrota":
            if event.type == pygame.MOUSEBUTTONDOWN or (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE)):
                estado = "menu"

    # DESENHO
    if estado == "menu":
        menu.desenhar(tela)

    elif estado == "jogo":
        tela.fill((0, 0, 0))

        pos_ant = player.rect.copy()
        todas_sprites.update(dt)

        # Mantém o ataque funcionando enquanto o botão esquerdo estiver pressionado.
        if pygame.mouse.get_pressed()[0] and not menu_dungeon_ativo and not dialogo.ativo:
            ingredientes = combate.atacar(inimigos_por_mapa.get(mapa_atual, []))
            processar_drops(ingredientes, gerenciador_coleta, gerenciador_mapas, mapa_atual)

        # ATUALIZA COLETÁVEIS
        gerenciador_coleta.atualizar(dt)

        # NOTIFICAÇÃO DOS ITENS COLETADOS
        for item_coletado in gerenciador_coleta.itens_coletados:
            nome_exibicao = gerenciador_coleta.nomes_exibicao.get(item_coletado["nome"], item_coletado["nome"])
            mensagem_item = f"Você encontrou: {nome_exibicao}!"
            imagem_mensagem_item = pygame.transform.scale(
                item_coletado["imagem"],
                (48, 48)
            )
            tempo_mensagem_item = 3

        gerenciador_coleta.itens_coletados.clear()

        # VERIFICA RECEITAS DESBLOQUEADAS
        for nome_anel, dados in forja.receitas.items():
            if (
                nome_anel not in receitas_desbloqueadas
                and possui_ingredientes(inventario, dados["ingredientes"])
            ):
                receitas_desbloqueadas.add(nome_anel)
                mensagem_receita = f"Você pode criar o {nome_anel.title()}!"
                tempo_espera_receita = tempo_mensagem_item + 1

                print(f"Receita do {nome_anel.title()} desbloqueada!")

        # CONTAGEM REGRESSIVA DA NOTIFICAÇÃO DA RECEITA
        if tempo_espera_receita > 0:
            tempo_espera_receita = max(0, tempo_espera_receita - dt)

            if tempo_espera_receita <= 0:
                tempo_mensagem_receita = 4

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
        if mapa_atual == "vila":
            if player.rect.colliderect(ENTRADA_DUNGEON):
                if pode_trocar_mapa:
                    menu_dungeon_ativo = True
            else:
                menu_dungeon_ativo = False
                pode_trocar_mapa = True

        elif pode_trocar_mapa:

            if mapa_atual == "dungeon":
                if player.rect.colliderect(SAIDA_DUNGEON):
                    mapa_atual = gerenciador_mapas.change_map(
                        "vila",
                        player,
                        VOLTA_VILA
                    )

                    gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]
                    pode_trocar_mapa = False

                elif player.rect.colliderect(PORTA_MASMORRA):
                    mapa_atual = gerenciador_mapas.change_map(
                        "masmorra",
                        player,
                        SPAWN_MASMORRA
                    )

                    gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]
                    pode_trocar_mapa = False
                    bloqueio_saida_masmorra = True

            elif mapa_atual == "masmorra":
                centro_spawn_masmorra = pygame.Vector2(SPAWN_MASMORRA) + pygame.Vector2(player.rect.size) / 2
                distancia_spawn = pygame.Vector2(player.rect.center).distance_to(centro_spawn_masmorra)
                if bloqueio_saida_masmorra and distancia_spawn >= RAIO_INTERACAO_PORTA_MASMORRA * 2:
                    bloqueio_saida_masmorra = False

                if not bloqueio_saida_masmorra and player.rect.colliderect(SAIDA_MASMORRA):
                    mapa_atual = gerenciador_mapas.change_map(
                        "vila",
                        player,
                        VOLTA_VILA
                    )

                    gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]
                    pode_trocar_mapa = False

        else:
            if mapa_atual == "dungeon":
                if (
                    not player.rect.colliderect(SAIDA_DUNGEON)
                    and not player.rect.colliderect(PORTA_MASMORRA)
                ):
                    pode_trocar_mapa = True

            elif mapa_atual == "masmorra":
                if not player.rect.colliderect(SAIDA_MASMORRA):
                    pode_trocar_mapa = True

        # CÂMERA
        todas_sprites.custom_draw(player)

        # BRILHO DOURADO DO BAÚ
        if mapa_atual == "dungeon" and not bau_aberto:
            desenhar_brilho_bau(
                tela,
                todas_sprites,
                bau_posicao,
                pygame.time.get_ticks()
            )

        # INVENTÁRIO
        inventario.desenhar(tela)

        # BOTÕES DE ESCOLHA NA ENTRADA DA DUNGEON
        if menu_dungeon_ativo:
            pygame.draw.rect(
                tela,
                (25, 25, 45),
                rect_btn_masmorra,
                border_radius=8
            )

            pygame.draw.rect(
                tela,
                (120, 180, 255),
                rect_btn_masmorra,
                2,
                border_radius=8
            )

            txt_masmorra = fonte_botoes.render(
                "[ masmorra ]",
                True,
                (255, 255, 255)
            )

            tela.blit(
                txt_masmorra,
                txt_masmorra.get_rect(center=rect_btn_masmorra.center)
            )

            pygame.draw.rect(
                tela,
                (45, 20, 25),
                rect_btn_dungeon,
                border_radius=8
            )

            pygame.draw.rect(
                tela,
                (255, 110, 110),
                rect_btn_dungeon,
                2,
                border_radius=8
            )

            txt_dungeon = fonte_botoes.render(
                "[ dungeon ]",
                True,
                (255, 255, 255)
            )

            tela.blit(
                txt_dungeon,
                txt_dungeon.get_rect(center=rect_btn_dungeon.center)
            )

        # DIÁLOGOS
        dialogo.desenhar(tela)

        # NOTIFICAÇÃO DE ITEM ENCONTRADO
        if tempo_mensagem_item > 0:
            tempo_mensagem_item = max(0, tempo_mensagem_item - dt)

            texto = fonte_mensagem_item.render(
                mensagem_item,
                True,
                (255, 230, 150)
            )

            espacamento = 15

            largura_total = (
                imagem_mensagem_item.get_width()
                + espacamento
                + texto.get_width()
            )

            altura_total = max(
                imagem_mensagem_item.get_height(),
                texto.get_height()
            )

            fundo = pygame.Surface(
                (largura_total + 40, altura_total + 24),
                pygame.SRCALPHA
            )

            fundo.fill((0, 0, 0, 190))

            pos_x = (tela.get_width() - fundo.get_width()) // 2
            pos_y = 80

            tela.blit(fundo, (pos_x, pos_y))

            tela.blit(
                imagem_mensagem_item,
                (
                    pos_x + 15,
                    pos_y + (fundo.get_height() - imagem_mensagem_item.get_height()) // 2
                )
            )

            tela.blit(
                texto,
                (
                    pos_x + 15 + imagem_mensagem_item.get_width() + espacamento,
                    pos_y + (fundo.get_height() - texto.get_height()) // 2
                )
            )

        # NOTIFICAÇÃO ROXA: RECEITA DESBLOQUEADA
        if tempo_mensagem_receita > 0:
            tempo_mensagem_receita = max(
                0,
                tempo_mensagem_receita - dt
            )

            texto_receita = fonte_mensagem_receita.render(
                mensagem_receita,
                True,
                (197, 139, 255)
            )

            fundo_receita = pygame.Surface(
                (
                    texto_receita.get_width() + 40,
                    texto_receita.get_height() + 24
                ),
                pygame.SRCALPHA
            )

            fundo_receita.fill((25, 15, 40, 210))

            pos_x_receita = (tela.get_width() - fundo_receita.get_width()) // 2
            pos_y_receita = 145

            tela.blit(fundo_receita, (pos_x_receita, pos_y_receita))

            tela.blit(
                texto_receita,
                (pos_x_receita + 20, pos_y_receita + 12)
            )

    elif estado == "vitoria":
        tempo_transicao = max(0.0, tempo_vitoria - duracao_mensagem_casamento)
        progresso = min(1.0, tempo_transicao / duracao_transicao_casamento)

        if progresso > 0:
            superficie_menu = pygame.Surface(tela.get_size())
            menu.desenhar(superficie_menu)
            superficie_menu.set_alpha(int(255 * progresso))
            tela.fill((18, 18, 24))
            tela.blit(superficie_menu, (0, 0))

        superficie_mensagem = pygame.Surface(tela.get_size(), pygame.SRCALPHA)
        desenhar_mensagem_casamento(superficie_mensagem, mensagem_casamento)
        superficie_mensagem.set_alpha(int(255 * (1 - progresso)))
        tela.blit(superficie_mensagem, (0, 0))

    elif estado == "derrota":
        desenhar_tela_morte(tela)

    pygame.display.update()
