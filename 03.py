#UMA AVENTURA PELO TESOURO
import pgzrun
from pygame import Rect

WIDTH = 800
HEIGHT = 600

# Status do jogo
MENU = 0
PLAYING = 1
GAME_OVER = 2

game_state = MENU
sound_enabled = True
music_enabled = True

# Clase jogador com animação
class Player:
    def __init__(self):
        self.rect = Rect(100, 515, 32, 32)
        self.vel_y = 0
        self.jumping = False
        self.lives = 3
        self.coins = 0
        self.frame = 0
        self.anim_timer = 0
        self.direction = "front"
        self.invulnerable = False
        self.invuln_timer = 0
        self.sprites = {
            "front": ["man1_fr1", "man1_fr2"],
            "left": ["man1_lf1", "man1_lf2"],
            "right": ["man1_rt1", "man1_rt2"],
        }

    def update(self, dt):
        self.anim_timer += dt
        if self.anim_timer > 0.2:
            self.frame = 1 - self.frame  # Alterna entre 0 e 1
            self.anim_timer = 0
        # Tempo de recuperação
        if self.invulnerable:
            self.invuln_timer -= dt
            if self.invuln_timer <= 0:
                self.invulnerable = False
        # Gravidade
        self.vel_y += 0.8
        self.rect.y += self.vel_y

        # Colisão no chão
        if self.rect.y >= 515:
            self.rect.y = 515
            self.vel_y = 0
            self.jumping = False

    def jump(self):
        if not self.jumping:
            self.vel_y = -15
            self.jumping = True
            if sound_enabled:
                try:
                    sounds.jump.play()
                except:
                    pass

    def move_left(self):
        self.direction = "left"
        self.rect.x -= 5
        if self.rect.x < 0:
            self.rect.x = 0

    def move_right(self):
        self.direction = "right"
        self.rect.x += 5
        if self.rect.x > WIDTH - 32:
            self.rect.x = WIDTH - 32

    def draw(self):
        # Piscar quando invulnerável
        if self.invulnerable and int(self.invuln_timer * 10) % 2 == 0:
            return
        sprite_name = self.sprites[self.direction][self.frame]
        screen.blit(sprite_name, (self.rect.x, self.rect.y))


# Classe Inimigo animada
class Enemy:
    def __init__(self, x, y, speed, patrol_left, patrol_right):
        self.rect = Rect(x, y, 32, 32)
        self.speed = speed
        self.direction = 1  # 1 = right, -1 = left
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.frame = 0
        self.anim_timer = 0
        self.sprites_left = ["spd1_lf1", "spd1_lf2"]
        self.sprites_right = ["spd1_rt1", "spd1_rt2"]

    def update(self, dt):
        self.anim_timer += dt
        if self.anim_timer > 0.2:
            self.frame = 1 - self.frame  # Alterna entre 0 e 1
            self.anim_timer = 0
        self.rect.x += self.speed * self.direction

        # Patrulha pela área definida
        if self.rect.x >= self.patrol_right:
            self.direction = -1
            self.rect.x = self.patrol_right
        elif self.rect.x <= self.patrol_left:
            self.direction = 1
            self.rect.x = self.patrol_left

    def draw(self):
        if self.direction == -1:  # Indo para esquerda
            sprite_name = self.sprites_left[self.frame]
        else:  # Indo para direita
            sprite_name = self.sprites_right[self.frame]
        screen.blit(sprite_name, (self.rect.x, self.rect.y))


# Classe das Pltaformas
class Platform:
    def __init__(self, x, y, w):
        self.rect = Rect(x, y, w, 20)

    def draw(self):
        screen.draw.filled_rect(self.rect, (100, 100, 100))
        screen.draw.rect(self.rect, (50, 50, 50))


# Classe para as moedas
class Coin:
    def __init__(self, x, y):
        self.rect = Rect(x, y, 20, 20)
        self.frame = 0
        self.anim_timer = 0
        self.collected = False

    def update(self, dt):
        self.anim_timer += dt
        if self.anim_timer > 0.1:
            self.frame = (self.frame + 1) % 8
            self.anim_timer = 0

    def draw(self):
        if not self.collected:
            size = 20 if self.frame < 4 else 18
            screen.draw.filled_circle(
                (self.rect.x + 10, self.rect.y + 10), size // 2, (255, 215, 0)
            )
            screen.draw.filled_circle(
                (self.rect.x + 10, self.rect.y + 10), (size // 2) - 2, (218, 165, 32)
            )


# Classe do Tesouro
class Treasure:
    def __init__(self, x, y):
        self.rect = Rect(x, y, 50, 50)
        self.frame = 0
        self.anim_timer = 0

    def update(self, dt):
        self.anim_timer += dt
        if self.anim_timer > 0.15:
            self.frame = (self.frame + 1) % 10
            self.anim_timer = 0

    def draw(self):
        glow = 5 if self.frame < 5 else 0
        screen.draw.filled_rect(
            Rect(
                self.rect.x - glow,
                self.rect.y + 20 - glow,
                50 + glow * 2,
                30 + glow * 2,
            ),
            (255, 215, 0),
        )
        screen.draw.filled_rect(
            Rect(self.rect.x + 10, self.rect.y - glow, 30, 25 + glow), (218, 165, 32)
        )
        screen.draw.filled_circle(
            (self.rect.x + 25, self.rect.y + 10), 5, (255, 255, 0)
        )


# Objetos do Jogo
player = Player()
enemies = []
platforms = []
coins = []
treasure = None


def init_game():
    global player, enemies, platforms, coins, treasure, game_state
    player = Player()
    player.rect.x = 50
    player.rect.y = 515

    # Iniciar música de fundo
    if music_enabled:
        try:
            music.play("music")
        except:
            pass
    # Plataformas
    platforms = [
        Platform(0, 550, WIDTH),  # Camada 0 (chão)
        Platform(200, 400, 200),  # Camada 1
        Platform(450, 250, 200),  # Camada 2
        Platform(150, 100, 200),  # Camada 3
    ]

    # Inimigos - cada um patrulha toda sua camada (longe do jogador no início)
    enemies = [
        Enemy(600, 515, 2, 0, WIDTH - 32),  # Camada 0 - patrulha toda a largura
        Enemy(350, 360, 1.5, 200, 380),  # Camada 1 - patrulha toda a plataforma
        Enemy(600, 210, 2, 450, 630),  # Camada 2 - patrulha toda a plataforma
    ]

    # Moedas
    coins = [
        Coin(250, 360), Coin(300, 360), Coin(350, 360),  # Camada 1
        Coin(500, 210), Coin(550, 210), Coin(600, 210),  # Camada 2
        Coin(180, 60), Coin(230, 60), Coin(280, 60),  # Camada 3
    ]

    treasure = Treasure(200, 30)
    game_state = PLAYING


def draw():
    screen.fill((255, 255, 255))

    if game_state == MENU:
        draw_menu()
    elif game_state == PLAYING:
        draw_game()
    elif game_state == GAME_OVER:
        draw_game_over()


def draw_menu():
    screen.draw.text(
        "UMA AVENTURA PELO TESOURO",
        centerx=WIDTH // 2,
        centery=150,
        fontsize=40,
        color=(255, 140, 0),
    )
    screen.draw.filled_rect(Rect(300, 250, 200, 50), (255, 140, 0))
    screen.draw.text(
        "JOGAR", centerx=WIDTH // 2, centery=275, fontsize=30, color=(0, 0, 0)
    )
    screen.draw.filled_rect(Rect(300, 320, 200, 50), (255, 140, 0))
    sound_text = "SOM: ON" if sound_enabled else "SOM: OFF"
    screen.draw.text(
        sound_text, centerx=WIDTH // 2, centery=345, fontsize=25, color=(0, 0, 0)
    )
    screen.draw.filled_rect(Rect(300, 390, 200, 50), (50, 50, 50))
    screen.draw.text(
        "SAIR", centerx=WIDTH // 2, centery=415, fontsize=30, color=(255, 255, 255)
    )
    screen.draw.text(
        "Use as SETAS < > para mover e ESPAÇO para pular",
        centerx=WIDTH // 2,
        centery=520,
        fontsize=20,
        color=(100, 100, 100),
    )


def draw_game():
    for platform in platforms:
        platform.draw()
    for coin in coins:
        coin.draw()
    for enemy in enemies:
        enemy.draw()
    treasure.draw()
    player.draw()

    screen.draw.text(
        f"Suas vidas: {player.lives}", (10, 10), fontsize=30, color=(255, 0, 0)
    )
    screen.draw.text(
        f"Suas Moedas: {player.coins}", (10, 50), fontsize=30, color=(255, 215, 0)
    )


def draw_game_over():
    won = player.rect.colliderect(treasure.rect) if treasure else False

    if won:
        screen.draw.text(
            "SHOW, VOCÊ VENCEU!",
            centerx=WIDTH // 2,
            centery=200,
            fontsize=60,
            color=(0, 200, 0),
        )
    else:
        screen.draw.text(
            "VISH, GAME OVER PARA VOCÊ!",
            centerx=WIDTH // 2,
            centery=200,
            fontsize=60,
            color=(255, 0, 0),
        )
    screen.draw.text(
        f"Moedas coletadas: {player.coins}",
        centerx=WIDTH // 2,
        centery=300,
        fontsize=35,
        color=(255, 140, 0),
    )
    screen.draw.filled_rect(Rect(300, 370, 200, 50), (255, 140, 0))
    screen.draw.text(
        "BORA JOGAR +", centerx=WIDTH // 2, centery=395, fontsize=30, color=(0, 0, 0)
    )


def update(dt):
    global game_state

    if game_state == PLAYING:
        moving = False
        if keyboard.left:
            player.move_left()
            moving = True
        if keyboard.right:
            player.move_right()
            moving = True
        # Se não está se movendo, voltar para frente
        if not moving and not keyboard.left and not keyboard.right:
            player.direction = "front"
        player.update(dt)

        for enemy in enemies:
            enemy.update(dt)
            # Detectar colisão apenas se não estiver invulnerável
            if not player.invulnerable and player.rect.colliderect(enemy.rect):
                player.lives -= 1
                player.invulnerable = True
                player.invuln_timer = 2.0  # 2 segundos de invulnerabilidade
                player.rect.x = 50
                player.rect.y = 500
                player.vel_y = 0
                if sound_enabled:
                    try:
                        sounds.hit.play()
                    except:
                        pass
                if player.lives <= 0:
                    game_state = GAME_OVER
                    # Parar música do jogo e tocar game over
                    try:
                        music.stop()
                        if music_enabled:
                            music.play("game_over")
                    except:
                        pass
        for coin in coins:
            coin.update(dt)
            if not coin.collected and player.rect.colliderect(coin.rect):
                coin.collected = True
                player.coins += 1
                if sound_enabled:
                    try:
                        sounds.coin.play()
                    except:
                        pass
        treasure.update(dt)
        if player.rect.colliderect(treasure.rect):
            game_state = GAME_OVER
            # Parar música do jogo e tocar música de vitória
            try:
                music.stop()
                if music_enabled:
                    music.play("victory")
            except:
                pass
        for platform in platforms:
            if player.vel_y > 0 and player.rect.colliderect(platform.rect):
                if player.rect.bottom <= platform.rect.top + 15:
                    player.rect.bottom = platform.rect.top
                    player.vel_y = 0
                    player.jumping = False


def on_key_down(key):
    if game_state == PLAYING:
        if key == keys.SPACE:
            player.jump()


def on_key_up(key):
    pass


def on_mouse_down(pos):
    global game_state, sound_enabled, music_enabled

    if game_state == MENU:
        if Rect(300, 250, 200, 50).collidepoint(pos):
            init_game()
        elif Rect(300, 320, 200, 50).collidepoint(pos):
            sound_enabled = not sound_enabled
            music_enabled = sound_enabled
            # Controlar música
            if music_enabled:
                try:
                    music.play("music")
                except:
                    pass
            else:
                try:
                    music.stop()
                except:
                    pass
        elif Rect(300, 390, 200, 50).collidepoint(pos):
            exit()
    elif game_state == GAME_OVER:
        if Rect(300, 370, 200, 50).collidepoint(pos):
            try:
                music.stop()
            except:
                pass
            game_state = MENU


pgzrun.go()
