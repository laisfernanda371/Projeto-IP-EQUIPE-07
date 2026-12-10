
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

# MAPAS
pode_trocar_mapa = True
mapa_atual = "vila"


def carregar_colisoes(caminho_tmx):
    raiz = ET.parse(caminho_tmx).getroot()
    largura_tile = int(raiz.get("tilewidth"))
    altura_tile = int(raiz.get("tileheight"))
    rects = []

    # retângulos desenhados numa camada de objetos "colisao"
    for grupo in raiz.iter("objectgroup"):
        if grupo.get("name") == "colisao":
            for o in grupo.iter("object"):
                rects.append(pygame.Rect(float(o.get("x")), float(o.get("y")), float(o.get("width", 0)), float(o.get("height", 0))))

    # tiles pintados numa camada de blocos "colisao"
    for camada in raiz.iter("layer"):
        if camada.get("name") == "colisao":
            colunas = int(camada.get("width"))
            numeros = [int(n) for n in camada.find("data").text.replace("\n", "").split(",") if n.strip()]
            for i, gid in enumerate(numeros):
                if gid != 0:
                    rects.append(pygame.Rect((i % colunas) * largura_tile, (i // colunas) * altura_tile, largura_tile, altura_tile))

    return rects

COLISOES = {
    "vila": carregar_colisoes("assets/graphics/mapas/mapa principal.tmx"),
    "dungeon": carregar_colisoes("assets/graphics/mapas/dungeon.tmx"),
    "masmorra": carregar_colisoes("assets/graphics/mapas/masmorra3.tmx")
}


# COORDENADAS DE TRANSIÇÃO
ENTRADA_DUNGEON = pygame.Rect(935, 1090, 48, 30)
SAIDA_DUNGEON = pygame.Rect(100, 100, 64, 64)

PORTA_MASMORRA = pygame.Rect(1504, 690, 64, 40)   
VOLTA_DUNGEON = (1480, 730)                       
SPAWN_MASMORRA = (740, 70)                        
SAIDA_MASMORRA = pygame.Rect(686, 26, 37, 39)   

def pes_do_player(r):
    return pygame.Rect(r.x + r.w * 0.25, r.bottom - r.h * 0.25, r.w * 0.5, r.h * 0.25)


def bate(player, mapa):
    pes = pes_do_player(player.rect)
    return any(pes.colliderect(r) for r in COLISOES[mapa])


# VERIFICA SE UM ITEM ESTÁ NO INVENTÁRIO
def possui_item(inventario, nome):
    return any(slot is not None and slot.get("nome") == nome for slot in inventario.slots)


# VERIFICA SE OS TRÊS INGREDIENTES ESTÃO NO INVENTÁRIO
def possui_ingredientes_balkior(inventario):
    ingredientes = [
        "olhosbalkior",
        "podenebulosa",
        "petalalunar"
    ]

    return all(possui_item(inventario, ingrediente) for ingrediente in ingredientes)


# DESENHA O BRILHO DO BAÚ
def desenhar_brilho_bau(tela, camera, posicao, tempo):
    deslocamento = camera.deslocamento
    zoom = camera.zoom

    posicao_tela = (pygame.Vector2(posicao) - deslocamento) * zoom
    centro = (int(posicao_tela.x - 1.5 * zoom),int(posicao_tela.y - 15 * zoom))

    pulsacao = (math.sin(tempo * 0.004) + 1) / 2

    superficie = pygame.Surface(tela.get_size(), pygame.SRCALPHA)

    raio_externo = int((55 + pulsacao * 8) * zoom)
    raio_medio = int((42 + pulsacao * 5) * zoom)
    raio_interno = int((30 + pulsacao * 3) * zoom)

    pygame.draw.circle(superficie, (255, 180, 40, 12), centro, raio_externo)
    pygame.draw.circle(superficie, (255, 190, 65, 22), centro, raio_medio)
    pygame.draw.circle(superficie, (255, 210, 100, 28), centro, raio_interno)

    pygame.draw.circle(superficie, (255, 210, 100, 85), centro, raio_medio, max(1, int(2 * zoom)))

    tela.blit(superficie, (0, 0))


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

                # POSIÇÕES DOS ESQUELETOS NA DUNGEON
                posicoes_esqueletos = [
                    (834, 245),
                    (555.5, 359),
                    (885, 436.5),
                    (1115.5, 193.5),
                    (924, 729.5),
                    (1175, 860.5)
                ]

                # ESCOLHE DOIS ESQUELETOS DIFERENTES PARA DROPAR OS INGREDIENTES
                indices_com_drop = random.sample(range(len(posicoes_esqueletos)), 2)

                itens_drop = [
                    "podenebulosa",
                    "petalalunar"
                ]

                # ALEATORIZA QUAL INGREDIENTE FICA EM CADA ESQUELETO
                random.shuffle(itens_drop)

                drops_por_indice = dict(zip(indices_com_drop, itens_drop))

                inimigos = []

                for indice, posicao in enumerate(posicoes_esqueletos):
                    drop = drops_por_indice.get(indice)

                    inimigo = Inimigo(player, item_drop=drop, drop_aleatorio=None)

                    inimigo.rect.center = posicao
                    inimigo.pos = pygame.Vector2(inimigo.rect.topleft)
                    inimigo.centro_patrulha = pygame.Vector2(inimigo.rect.center)

                    gerenciador_mapas.adicionar_sprite("dungeon", inimigo)

                    inimigos.append(inimigo)

                inventario = Inventario()

                gerenciador_coleta = GerenciadorColeta(player, inventario, grupo_vila)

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
                    dialogos_dicas=["Do que adianta matar um dragão e não guarda um troféu?",
                                    "Eu teria arrancado os olhos de balkior, mais brilhantes que rubis.",
                                    "Imagine sua alma se contorcendo de ódio, chorando lágrimas de fogo!",
                                    "Joias não me despertam nada, o único brilho que almejo e o rastro de uma nebulosa"],
                    anel_correto="anel jonassnow",
                    fala_casamento="Eu aceito!",
                    fala_rejeicao="Esse não é o anel certo para mim.",
                     etiqueta="jonassnow" 
                )
                jonassnow_npc.rect.center = (1395, 755.5) 
                # BIGORNA
                bigorna = Coletaveis(nome="Bigorna", x=1346, y=678, image_path="assets/sprites/Props/Bigorna.png", tilesize=45)
                gerenciador_mapas.adicionar_sprite("vila", bigorna)

                # ATIVA OS SPRITES DA VILA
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
                mensagem_receita = "Você pode criar o Anel Balkior!"
                tempo_mensagem_receita = 0
                fonte_mensagem_receita = pygame.font.Font(None, 36)

                # ESPERA PARA MOSTRAR A RECEITA
                tempo_espera_receita = 0

                # CONTROLE DA RECEITA
                receita_balkior_desbloqueada = False

                estado = "jogo"

        # JOGO
        elif estado == "jogo":

            # INVENTÁRIO: DEVOLVE O ITEM QUANDO R É PRESSIONADO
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

            # INTERAÇÕES COM O MOUSE
            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:
                    mouse = pygame.Vector2(pygame.mouse.get_pos()) / todas_sprites.zoom
                    coordenadas_mundo = mouse + todas_sprites.deslocamento

                    print("Coordenadas do mundo:", coordenadas_mundo)

                    if dialogo.ativo:
                        if not pergunta_forja_ativa:
                            dialogo.avancar()

                    else:
                        ingrediente = combate.atacar(inimigos)

                        if ingrediente:
                            gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]

                            # CRIA O ITEM NO CHÃO
                            gerenciador_coleta.adicionar(ingrediente)

                elif event.button == 3:
                    dialogo.fechar()
                    pergunta_forja_ativa = False

            # TECLADO
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_e and not dialogo.ativo:

                    # INTERAÇÃO COM O BAÚ
                    if mapa_atual == "dungeon" and not bau_aberto:

                        distancia_bau = pygame.Vector2(player.rect.center).distance_to(pygame.Vector2(bau_posicao))

                        if distancia_bau <= bau_alcance:

                            imagem_item = pygame.image.load(gerenciador_coleta.itens["olhosbalkior"]).convert_alpha()

                            adicionado = inventario.adicionar_item("olhosbalkior", imagem_item)

                            if adicionado:
                                bau_aberto = True

                                mensagem_item = "Você encontrou: Olhos de Balkior!"

                                imagem_mensagem_item = pygame.transform.scale(imagem_item, (48, 48))

                                tempo_mensagem_item = 3

                                print(mensagem_item)

                            else:
                                print("Inventário cheio! Não foi possível pegar os Olhos de Balkior.")

                    # INTERAÇÃO COM A BIGORNA
                    if mapa_atual == "vila":

                        distancia_bigorna = pygame.Vector2(player.rect.center).distance_to(pygame.Vector2(bigorna.rect.center))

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
                                            noiva_casada = npc.etiqueta  # diz qual tela de vitória mostrar
                                            estado = "vitoria"
                                        else:
                                            estado = "derrota"
                                    # troquei pelo elif: se não entregou o anel, conversa normal
                                    elif npc.dialogos:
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

        # ATUALIZA COLETÁVEIS
        gerenciador_coleta.atualizar()

        # NOTIFICAÇÃO DOS ITENS REALMENTE COLETADOS
        for item_coletado in gerenciador_coleta.itens_coletados:
            mensagem_item = f"Você encontrou: {item_coletado['nome']}!"
            imagem_mensagem_item = pygame.transform.scale(item_coletado["imagem"], (48, 48))
            tempo_mensagem_item = 3

        gerenciador_coleta.itens_coletados.clear()

        # VERIFICA SE OS TRÊS ITENS DA DUNGEON FORAM OBTIDOS
        if not receita_balkior_desbloqueada and possui_ingredientes_balkior(inventario):
            receita_balkior_desbloqueada = True

            # ESPERA A NOTIFICAÇÃO DO ITEM TERMINAR + 1 SEGUNDO
            tempo_espera_receita = tempo_mensagem_item + 1

            print("Receita do Anel Balkior desbloqueada!")

        # CONTAGEM REGRESSIVA PARA A NOTIFICAÇÃO DA RECEITA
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
        if pode_trocar_mapa:

            if mapa_atual == "vila":
                if player.rect.colliderect(ENTRADA_DUNGEON):
                    mapa_atual = gerenciador_mapas.change_map("dungeon", player, (65, 155))

                    gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]

                    pode_trocar_mapa = False

            elif mapa_atual == "dungeon":
                if player.rect.colliderect(SAIDA_DUNGEON):
                    mapa_atual = gerenciador_mapas.change_map("vila", player, (900, 1101.5))

                    gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]

                    pode_trocar_mapa = False

                elif player.rect.colliderect(PORTA_MASMORRA):
                    mapa_atual = gerenciador_mapas.change_map("masmorra", player, SPAWN_MASMORRA)

                    gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]

                    pode_trocar_mapa = False

            elif mapa_atual == "masmorra":
                if player.rect.colliderect(SAIDA_MASMORRA):
                    mapa_atual = gerenciador_mapas.change_map("dungeon", player, VOLTA_DUNGEON)

                    gerenciador_coleta.grupo_sprites = gerenciador_mapas.grupos_mapas[mapa_atual]

                    pode_trocar_mapa = False

        else:
            # LIBERA OUTRA TRANSIÇÃO SOMENTE DEPOIS DE SAIR DA REGIÃO
            if mapa_atual == "vila":
                if not player.rect.colliderect(ENTRADA_DUNGEON):
                    pode_trocar_mapa = True

            elif mapa_atual == "dungeon":
                if not player.rect.colliderect(SAIDA_DUNGEON) and not player.rect.colliderect(PORTA_MASMORRA):
                    pode_trocar_mapa = True

            elif mapa_atual == "masmorra":
                if not player.rect.colliderect(SAIDA_MASMORRA):
                    pode_trocar_mapa = True

        # CÂMERA
        todas_sprites.custom_draw(player)

        # BRILHO DOURADO DO BAÚ
        if mapa_atual == "dungeon" and not bau_aberto:
            desenhar_brilho_bau(tela, todas_sprites, bau_posicao, pygame.time.get_ticks())

        # INVENTÁRIO
        inventario.desenhar(tela)

        # DIÁLOGOS
        dialogo.desenhar(tela)

        # NOTIFICAÇÃO DE ITEM ENCONTRADO
        if tempo_mensagem_item > 0:
            tempo_mensagem_item = max(0, tempo_mensagem_item - dt)

            texto = fonte_mensagem_item.render(mensagem_item, True, (255, 230, 150))

            espacamento = 15

            largura_total = imagem_mensagem_item.get_width() + espacamento + texto.get_width()
            altura_total = max(imagem_mensagem_item.get_height(), texto.get_height())

            fundo = pygame.Surface((largura_total + 40, altura_total + 24), pygame.SRCALPHA)
            fundo.fill((0, 0, 0, 190))

            pos_x = (tela.get_width() - fundo.get_width()) // 2
            pos_y = 80

            tela.blit(fundo, (pos_x, pos_y))

            # ÍCONE DO ITEM
            tela.blit(imagem_mensagem_item, (pos_x + 15, pos_y + (fundo.get_height() - imagem_mensagem_item.get_height()) // 2))

            # NOME DO ITEM
            tela.blit(texto, (pos_x + 15 + imagem_mensagem_item.get_width() + espacamento, pos_y + (fundo.get_height() - texto.get_height()) // 2))

        # NOTIFICAÇÃO ROXA: RECEITA DO ANEL BALKIOR
        if tempo_mensagem_receita > 0:
            tempo_mensagem_receita = max(0, tempo_mensagem_receita - dt)

            texto_receita = fonte_mensagem_receita.render(mensagem_receita, True, (197, 139, 255))

            fundo_receita = pygame.Surface((texto_receita.get_width() + 40, texto_receita.get_height() + 24), pygame.SRCALPHA)
            fundo_receita.fill((25, 15, 40, 210))

            pos_x_receita = (tela.get_width() - fundo_receita.get_width()) // 2
            pos_y_receita = 145

            tela.blit(fundo_receita, (pos_x_receita, pos_y_receita))
            tela.blit(texto_receita, (pos_x_receita + 20, pos_y_receita + 12))

    elif estado == "vitoria":
        tela_vitoria[noiva_casada].desenhar(tela)

    elif estado == "derrota":
        tela_derrota.desenhar(tela)

    pygame.display.update()
