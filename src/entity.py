# src/entity.py
from abc import ABC, abstractmethod
import pygame
import os
from src.const import WIN_WIDTH, WIN_HEIGHT


class Entity(ABC):
    def __init__(self, name: str, position: tuple):
        self.name = name

        # Carrega a imagem da entidade de forma genérica
        try:
            self.surf = pygame.image.load(os.path.join('asset', f'{name}.png')).convert_alpha()
        except pygame.error:
            # Fallback temporário caso falte alguma imagem
            self.surf = pygame.Surface((40, 40))
            self.surf.fill((255, 0, 0) if 'Enemy' in name else (0, 255, 0))

        self.rect = self.surf.get_rect(topleft=position)
        self.last_damage = 'None'  # Controla quem causou o último dano para o sistema de score

    @abstractmethod
    def move(self):
        """Cada entidade implementará sua própria lógica de movimentação"""
        pass


class Player(Entity):
    def __init__(self, name: str, position: tuple):
        super().__init__(name, position)
        self.hp = 100  # Vida do jogador

    def move(self):
        # Captura as teclas pressionadas para mover o jogador
        pressed_keys = pygame.key.get_pressed()

        if pressed_keys[pygame.K_UP] or pressed_keys[pygame.K_w]:
            self.rect.y -= 5
        if pressed_keys[pygame.K_DOWN] or pressed_keys[pygame.K_s]:
            self.rect.y += 5
        if pressed_keys[pygame.K_LEFT] or pressed_keys[pygame.K_a]:
            self.rect.x -= 5
        if pressed_keys[pygame.K_RIGHT] or pressed_keys[pygame.K_d]:
            self.rect.x += 5

        # Garante que o jogador não saia das bordas da tela
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > WIN_HEIGHT:
            self.rect.bottom = WIN_HEIGHT
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIN_WIDTH:
            self.rect.right = WIN_WIDTH


class Enemy(Entity):
    def __init__(self, name: str, position: tuple, velocity: int):
        super().__init__(name, position)
        # Mudamos para speed para bater certinho com a lógica de dificuldade do game.py
        self.speed = velocity

    def move(self):
        # Movimento padrão do inimigo para a esquerda usando self.speed corrigido!
        self.rect.x -= self.speed


class PlayerShot(Entity):
    def __init__(self, name: str, position: tuple):
        super().__init__(name, position)

    def move(self):
        # Tiros do jogador se movem para a direita (X aumenta)
        from src.const import VELOCITY_SHOT_PLAYER
        self.rect.x += VELOCITY_SHOT_PLAYER


class EnemyShot(Entity):
    def __init__(self, position):
        # Passa o nome correto para herdar os atributos da Entity base
        super().__init__('enemy_shot', position)
        self.rect = self.surf.get_rect(center=position)

    def move(self):
        # O tiro se move horizontalmente para a esquerda
        self.rect.x -= 8


class EntityFactory:
    @staticmethod
    def create_entity(entity_type: str, position: tuple) -> Entity:
        """Centraliza a criação de objetos visíveis através de strings"""
        from src.const import VELOCITY_ENEMY_1, VELOCITY_ENEMY_2

        if entity_type == 'Player1':
            return Player('Player1', position)
        elif entity_type == 'Enemy1':
            return Enemy('Enemy1', position, VELOCITY_ENEMY_1)
        elif entity_type == 'Enemy2':
            return Enemy('Enemy2', position, VELOCITY_ENEMY_2)
        elif entity_type == 'PlayerShot':
            return PlayerShot('player_shot', position)
        elif entity_type == 'EnemyShot':
            return EnemyShot(position)  # O construtor do EnemyShot só pede position agora
        else:
            raise ValueError(f"Tipo de entidade desconhecido: {entity_type}")