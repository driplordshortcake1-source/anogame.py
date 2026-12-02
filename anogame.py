import pygame
import random
import sys
import json
import os

pygame.init()

WIDTH = 800
HEIGHT = 400

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Cyber Runner")

clock = pygame.time.Clock()

SKY = (135, 206, 235)
GROUND = (80, 80, 80)
PLAYER_COLOR = (50, 150, 255)
OBSTACLE_COLOR = (220, 60, 60)
COIN_COLOR = (255, 215, 0)
CLOUD = (245, 245, 245)

font = pygame.font.SysFont("Arial", 24, bold=True)
big_font = pygame.font.SysFont("Arial", 48, bold=True)

gravity = 1
jump_vel = -16
ground_y = 320
base_speed = 7

HIGHSCORE_FILE = "highscore.json"


def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return json.load(f).get("highscore", 0)
        except:
            return 0
    return 0


def save_highscore(score):
    with open(HIGHSCORE_FILE, "w") as f:
        json.dump({"highscore": score}, f)


class Cloud:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(20, 120)
        self.speed = random.uniform(0.5, 1.5)
        self.size = random.randint(40, 80)

    def update(self):
        self.x -= self.speed

        if self.x < -100:
            self.x = WIDTH + 100
            self.y = random.randint(20, 120)

    def draw(self):
        pygame.draw.ellipse(
            screen,
            CLOUD,
            (self.x, self.y, self.size, self.size // 2)
        )


class Player:
    def __init__(self):
        self.rect = pygame.Rect(100, 270, 40, 50)
        self.vel_y = 0
        self.on_ground = True

    def update(self):
        self.vel_y += gravity
        self.rect.y += self.vel_y

        if self.rect.y >= 270:
            self.rect.y = 270
            self.vel_y = 0
            self.on_ground = True

    def jump(self):
        if self.on_ground:
            self.vel_y = jump_vel
            self.on_ground = False

    def draw(self):
        pygame.draw.rect(
            screen,
            PLAYER_COLOR,
            self.rect,
            border_radius=5
        )


class Obstacle:
    def __init__(self, x):
        self.rect = pygame.Rect(x, 280, 35, 40)

    def update(self, speed):
        self.rect.x -= speed

    def draw(self):
        pygame.draw.rect(
            screen,
            OBSTACLE_COLOR,
            self.rect,
            border_radius=3
        )


class Coin:
    def __init__(self, x):
        self.rect = pygame.Rect(
            x,
            random.randint(220, 280),
            20,
            20
        )

    def update(self, speed):
        self.rect.x -= speed

    def draw(self):
        pygame.draw.circle(
            screen,
            COIN_COLOR,
            self.rect.center,
            10
        )


def reset_game():
    return Player(), [], [], 0, 0, 0


player, obstacles, coins, score, obstacle_timer, coin_timer = reset_game()

clouds = [Cloud() for _ in range(5)]

highscore = load_highscore()

game_state = "menu"

running = True

while running:

    clock.tick(60)

    screen.fill(SKY)

    pygame.draw.rect(
        screen,
        GROUND,
        (0, ground_y, WIDTH, HEIGHT - ground_y)
    )

    for cloud in clouds:
        if game_state == "playing":
            cloud.update()

        cloud.draw()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # KEYBOARD CONTROLS
        if event.type == pygame.KEYDOWN:

            # MENU
            if game_state == "menu":

                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:

                    player, obstacles, coins, score, obstacle_timer, coin_timer = reset_game()

                    game_state = "playing"

            # PLAYING
            elif game_state == "playing":

                if event.key == pygame.K_SPACE:
                    player.jump()

            # GAME OVER
            elif game_state == "game_over":

                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    game_state = "menu"

        # MOBILE TOUCH CONTROLS
        if event.type == pygame.MOUSEBUTTONDOWN:

            # START GAME
            if game_state == "menu":

                player, obstacles, coins, score, obstacle_timer, coin_timer = reset_game()

                game_state = "playing"

            # JUMP
            elif game_state == "playing":

                player.jump()

            # RETURN TO MENU
            elif game_state == "game_over":

                game_state = "menu"

    # GAMEPLAY
    if game_state == "playing":

        player.update()
        player.draw()

        obstacle_timer += 1
        coin_timer += 1

        spawn_rate = max(30, 100 - score // 50)

        # SPAWN OBSTACLES
        if obstacle_timer > spawn_rate:

            obstacles.append(Obstacle(WIDTH + 50))

            obstacle_timer = 0

        # SPAWN COINS
        if coin_timer > 120:

            coins.append(Coin(WIDTH + 50))

            coin_timer = 0

        # OBSTACLES
        for obs in obstacles[:]:

            obs.update(base_speed)
            obs.draw()

            if obs.rect.right < 0:

                obstacles.remove(obs)

                score += 10

            if player.rect.colliderect(obs.rect):

                game_state = "game_over"

        # COINS
        for coin in coins[:]:

            coin.update(base_speed)
            coin.draw()

            if coin.rect.right < 0:

                coins.remove(coin)

            if player.rect.colliderect(coin.rect):

                coins.remove(coin)

                score += 50

        # SAVE HIGH SCORE
        if score > highscore:

            highscore = score

            save_highscore(highscore)

        # TEXT
        score_text = font.render(
            f"Score: {score}",
            True,
            (0, 0, 0)
        )

        high_text = font.render(
            f"High: {highscore}",
            True,
            (0, 0, 0)
        )

        screen.blit(score_text, (15, 15))
        screen.blit(high_text, (15, 45))

    # MENU
    elif game_state == "menu":

        title = big_font.render(
            "ANONYMOUS CODE",
            True,
            (50, 50, 200)
        )

        info = font.render(
            "Tap Screen or Press SPACE",
            True,
            (0, 0, 0)
        )

        screen.blit(
            title,
            (WIDTH // 2 - title.get_width() // 2, 120)
        )

        screen.blit(
            info,
            (WIDTH // 2 - info.get_width() // 2, 220)
        )

    # GAME OVER
    elif game_state == "game_over":

        over = big_font.render(
            "GAME OVER",
            True,
            (200, 0, 0)
        )

        score_txt = font.render(
            f"Score: {score}",
            True,
            (0, 0, 0)
        )

        retry = font.render(
            "Tap Screen to Return",
            True,
            (0, 0, 0)
        )

        screen.blit(
            over,
            (WIDTH // 2 - over.get_width() // 2, 120)
        )

        screen.blit(
            score_txt,
            (WIDTH // 2 - score_txt.get_width() // 2, 220)
        )

        screen.blit(
            retry,
            (WIDTH // 2 - retry.get_width() // 2, 270)
        )

    pygame.display.flip()

pygame.quit()
sys.exit()