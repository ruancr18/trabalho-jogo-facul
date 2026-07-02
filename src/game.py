# src/game.py
import pygame
import sys
import random
from typing import cast
import tkinter as tk
from tkinter import simpledialog

from src.const import WIN_WIDTH, WIN_HEIGHT, COLOR_BLACK, EVENT_ENEMY_SPAWN
from src.mediator import EntityMediator
from src.entity import EntityFactory


class Game:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        pygame.mixer.init()

        self.window = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
        pygame.display.set_caption("Mountain Shooter")
        self.font = pygame.font.SysFont(None, 32)
        self.clock = pygame.time.Clock()

        self.current_state = 'MENU'
        self.running = True
        self.mediator = EntityMediator()

        from src.entity import Player
        self.player1 = cast(Player, EntityFactory.create_entity('Player1', (100, 260)))
        self.mediator.add_entity(self.player1)

        pygame.time.set_timer(EVENT_ENEMY_SPAWN, 1500)

        self.menu_bg = pygame.image.load("asset/menu_bg.png").convert()
        self.menu_bg = pygame.transform.scale(self.menu_bg, (WIN_WIDTH, WIN_HEIGHT))

        self.bg_layer1 = pygame.image.load("asset/bg_layer1.png").convert_alpha()
        self.bg_layer1 = pygame.transform.scale(self.bg_layer1, (WIN_WIDTH, WIN_HEIGHT))

        self.bg_layer2 = pygame.image.load("asset/bg_layer2.png").convert_alpha()
        self.bg_layer2 = pygame.transform.scale(self.bg_layer2, (WIN_WIDTH, WIN_HEIGHT))

        self.bg1_x = 0
        self.bg2_x = 0

        # ATUALIZADO: Menu contendo os controles obrigatórios exigidos pelo professor
        self.menu_options = [
            "1. Começar a Jogar",
            "2. Pontuação",
            "",
            "[ CONTROLES ]",
            "W / S ou Setas - Mover",
            "ESPAÇO - Atirar / Selecionar"
        ]


        self.menu_index = 0

    def run(self):
        while self.running:
            if self.current_state == 'MENU':
                self.menu_loop()
            elif self.current_state == 'PLAYING':
                self.gameplay_loop()
            elif self.current_state == 'SCORE':
                self.score_loop()

        pygame.quit()
        sys.exit()

    def draw_hud(self):
        from src.const import COLOR_WHITE

        text_hp = f"HP: {self.player1.hp}"
        text_score = f"Score: {self.mediator.score}"

        surf_hp = self.font.render(text_hp, True, COLOR_WHITE)
        surf_score = self.font.render(text_score, True, COLOR_WHITE)

        self.window.blit(surf_hp, (10, 10))
        self.window.blit(surf_score, (WIN_WIDTH - 150, 10))

    def menu_loop(self):
        from src.const import COLOR_WHITE
        COLOR_SELECTED = (255, 215, 0)

        while self.current_state == 'MENU':
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.current_state = 'QUIT'
                    self.running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.menu_index = (self.menu_index - 1) % len(self.menu_options)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.menu_index = (self.menu_index + 1) % len(self.menu_options)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.menu_index == 0:
                            Game.play_game_music()
                            self.current_state = 'PLAYING'
                        elif self.menu_index == 1:
                            self.current_state = 'SCORE'
                    elif event.key == pygame.K_ESCAPE:
                        self.current_state = 'QUIT'
                        self.running = False

            self.window.blit(self.menu_bg, (0, 0))

            for i, option in enumerate(self.menu_options):
                color = COLOR_SELECTED if i == self.menu_index else COLOR_WHITE
                surf_text = self.font.render(option, True, color)
                text_rect = surf_text.get_rect(center=(WIN_WIDTH // 2, (WIN_HEIGHT // 2) + (i * 50)))
                self.window.blit(surf_text, text_rect)

            pygame.display.flip()

    @staticmethod
    def play_game_music():
        try:
            pygame.mixer.music.load("asset/game_music.mp3")
            pygame.mixer.music.play(-1)
            pygame.mixer.music.set_volume(0.3)
        except Exception as e:
            print(f"\n[ERRO DE ÁUDIO] Não foi possível rodar o som: {e}\n")

    @staticmethod
    def salvar_pontuacao(nome: str, pontos: int):
        try:
            with open("scores.txt", "a", encoding="utf-8") as arquivo:
                arquivo.write(f"{nome}:{pontos}\n")
        except Exception as e:
            print(f"Erro ao salvar pontuação: {e}")

    @staticmethod
    def carregar_pontuacoes():
        lista_scores = []
        try:
            with open("scores.txt", "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    if ":" in linha:
                        nome, pontos = linha.strip().split(":")
                        lista_scores.append((nome, int(pontos)))
            lista_scores.sort(key=lambda x: x[1], reverse=True)
        except FileNotFoundError:
            pass
        return lista_scores[:5]

    def gameplay_loop(self):
        from src.const import EVENT_ENEMY_SPAWN, WIN_WIDTH, WIN_HEIGHT
        from src.entity import EnemyShot, EntityFactory

        start_ticks = pygame.time.get_ticks()
        tempo_spawn_atual = 1500

        while self.current_state == 'PLAYING':
            self.clock.tick(60)
            segundos_jogados = (pygame.time.get_ticks() - start_ticks) // 1000

            # Dificuldade progressiva com base no tempo sobrevivendo
            novo_tempo_spawn = max(500, 1500 - (segundos_jogados * 100))
            if novo_tempo_spawn != tempo_spawn_atual:
                tempo_spawn_atual = novo_tempo_spawn
                pygame.time.set_timer(EVENT_ENEMY_SPAWN, tempo_spawn_atual)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.current_state = 'QUIT'
                    self.running = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.current_state = 'MENU'
                    if event.key == pygame.K_SPACE:
                        tiro_pos = (self.player1.rect.right, self.player1.rect.centery)
                        novo_tiro = EntityFactory.create_entity('PlayerShot', tiro_pos)
                        self.mediator.add_entity(novo_tiro)

                if event.type == EVENT_ENEMY_SPAWN:
                    pos_x = WIN_WIDTH
                    pos_y = random.randint(40, WIN_HEIGHT - 80)
                    tipo_inimigo = random.choice(['Enemy1', 'Enemy2'])
                    novo_inimigo = EntityFactory.create_entity(tipo_inimigo, (pos_x, pos_y))

                    bonus_velocidade = segundos_jogados // 15
                    if hasattr(novo_inimigo, 'speed'):
                        novo_inimigo.speed += bonus_velocidade

                    self.mediator.add_entity(novo_inimigo)

            # Lógica dos disparos do inimigo do tipo Enemy2
            for entidade in list(self.mediator.entidades):
                if hasattr(entidade, 'name') and entidade.name == 'Enemy2':
                    if random.randint(1, 100) == 50:
                        pos_tiro = (entidade.rect.left, entidade.rect.centery)
                        tiro_inimigo = EnemyShot(pos_tiro)
                        self.mediator.add_entity(tiro_inimigo)

            self.draw_background()
            self.mediator.check_collisions()
            self.mediator.update_and_draw(self.window)
            self.draw_hud()

            if self.mediator.score >= 6000:  # Condição de vitória!
                pygame.mixer.music.stop()
                # Aqui você pode direcioná-lo para salvar o score como campeão!
                self.current_state = 'SCORE'

            if self.player1.hp <= 0:
                pygame.mixer.music.stop()
                root = tk.Tk()
                root.withdraw()
                nome_jogador = simpledialog.askstring(
                    "GAME OVER",
                    "Sua nave foi destruída!\n\nDigite seu nome para o Ranking:",
                    parent=root
                )
                nome_jogador = nome_jogador.strip()[:10] if nome_jogador else "Piloto_Anonimo"
                root.destroy()
                Game.salvar_pontuacao(nome_jogador, self.mediator.score)
                self.current_state = 'SCORE'

            pygame.display.flip()

    def score_loop(self):
        from src.const import COLOR_WHITE
        COLOR_GOLD = (255, 215, 0)
        top_scores = Game.carregar_pontuacoes()

        while self.current_state == 'SCORE':
            self.clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.current_state = 'QUIT'
                    self.running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_ESCAPE:
                        self.__init__()
                        self.current_state = 'MENU'

            self.window.fill(COLOR_BLACK)

            surf_titulo = self.font.render("RANKING - TOP 5 PILOTOS", True, COLOR_GOLD)
            rect_titulo = surf_titulo.get_rect(center=(WIN_WIDTH // 2, 80))
            self.window.blit(surf_titulo, rect_titulo)

            if not top_scores:
                surf_vazio = self.font.render("Nenhum recorde registrado ainda!", True, COLOR_WHITE)
                rect_vazio = surf_vazio.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 2))
                self.window.blit(surf_vazio, rect_vazio)
            else:
                for idx, (nome, pontos) in enumerate(top_scores):
                    texto_linha = f"{idx + 1}. {nome} - {pontos} pts"
                    surf_linha = self.font.render(texto_linha, True, COLOR_WHITE)
                    rect_linha = surf_linha.get_rect(center=(WIN_WIDTH // 2, 160 + (idx * 45)))
                    self.window.blit(surf_linha, rect_linha)

            surf_instrucao = self.font.render("Pressione ESPAÇO para voltar ao Menu", True, COLOR_GOLD)
            rect_instrucao = surf_instrucao.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT - 60))
            self.window.blit(surf_instrucao, rect_instrucao)

            pygame.display.flip()

    def draw_background(self):
        self.bg1_x -= 1
        self.bg2_x -= 3

        if self.bg1_x <= -WIN_WIDTH:
            self.bg1_x = 0
        if self.bg2_x <= -WIN_WIDTH:
            self.bg2_x = 0

        self.window.blit(self.bg_layer1, (self.bg1_x, 0))
        self.window.blit(self.bg_layer1, (self.bg1_x + WIN_WIDTH, 0))
        self.window.blit(self.bg_layer2, (self.bg2_x, 0))
        self.window.blit(self.bg_layer2, (self.bg2_x + WIN_WIDTH, 0))