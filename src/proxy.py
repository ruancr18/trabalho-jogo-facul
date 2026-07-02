# code/const.py
import pygame

# Configurações de Tela
WIN_WIDTH = 1024
WIN_HEIGHT = 576

# Cores (RGB)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_RED = (255, 0, 0)
COLOR_YELLOW = (255, 255, 0)

# Regras do Jogo
GAME_TIMEOUT = 60000  # Tempo limite da partida em milissegundos (60 segundos)
PLAYER_START_HP = 100  # Vida inicial do jogador

# Velocidades de Movimento
VELOCITY_PLAYER = 5
VELOCITY_ENEMY_1 = 3
VELOCITY_ENEMY_2 = 5
VELOCITY_SHOT_PLAYER = 8
VELOCITY_SHOT_ENEMY = -6

# Pontuações
SCORE_DESTROY_ENEMY = 100
SCORE_HP_BONUS = 10  # Pontos extras por cada ponto de HP que sobrou no final

# Eventos Customizados (Spawn de inimigos, tiros, etc.)
EVENT_ENEMY_SPAWN = pygame.USEREVENT + 1
EVENT_ENEMY_SHOT = pygame.USEREVENT + 2