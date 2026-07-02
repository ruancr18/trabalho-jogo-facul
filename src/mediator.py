# src/mediator.py
from src.const import WIN_WIDTH, SCORE_DESTROY_ENEMY


class EntityMediator:
    def __init__(self):
        self.entidades = []
        self.score = 0

    def add_entity(self, entity):
        self.entidades.append(entity)

    def remove_entity(self, entity):
        if entity in self.entidades:
            self.entidades.remove(entity)

    def update_and_draw(self, window):
        from src.entity import Enemy # Importação rápida para a checagem

        for entity in list(self.entidades):
            entity.move()

            # Detecta se a entidade saiu totalmente pela esquerda da tela
            if entity.rect.right < 0 or entity.rect.left > WIN_WIDTH:
                # SE FOR UM INIMIGO VAZADO: Aplica punição de 5 de dano no jogador
                if isinstance(entity, Enemy) and entity.rect.right < 0:
                    from src.entity import Player
                    players = [e for e in self.entidades if isinstance(e, Player)]
                    for player in players:
                        player.hp -= 5

                self.remove_entity(entity)
                continue

            window.blit(entity.surf, entity.rect)

    def check_collisions(self):
        from src.entity import Player, Enemy, PlayerShot

        players = [e for e in self.entidades if isinstance(e, Player)]
        enemies = [e for e in self.entidades if isinstance(e, Enemy)]
        player_shots = [e for e in self.entidades if isinstance(e, PlayerShot)]
        enemy_shots = [e for e in self.entidades if hasattr(e, '__class__') and e.__class__.__name__ == 'EnemyShot']

        # 1. Colisão: Jogador colidindo com Inimigo
        for player in players:
            for enemy in enemies:
                if player.rect.colliderect(enemy.rect):
                    player.hp -= 25
                    self.remove_entity(enemy)

        # 2. Colisão: Tiro do Jogador com Inimigo
        for shot in player_shots:
            for enemy in enemies:
                if shot.rect.colliderect(enemy.rect):
                    enemy.last_damage = 'Player1'
                    if enemy.last_damage == 'Player1':
                        self.score += SCORE_DESTROY_ENEMY
                    self.remove_entity(shot)
                    self.remove_entity(enemy)
                    break

        # 3. Colisão: Tiro do Inimigo com Jogador
        for player in players:
            for e_shot in enemy_shots:
                if player.rect.colliderect(e_shot.rect):
                    player.hp -= 10
                    self.remove_entity(e_shot)