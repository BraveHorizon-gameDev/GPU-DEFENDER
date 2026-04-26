import pygame
import random
import os
import sys

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

from pygame.locals import (
    K_LEFT,
    K_RIGHT,
    K_SPACE,
    K_a,
    K_d,
    RLEACCEL,
)

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700

background = pygame.image.load(resource_path("hardware.jpeg"))
background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))

game_over_img = pygame.image.load(resource_path("gameover.png"))
game_over_img = pygame.transform.scale(game_over_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
game_over_rect = game_over_img.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super(Player, self).__init__()
        player_image = pygame.image.load(resource_path("player.png"))
        player_image = pygame.transform.scale(player_image, (70, 100))
        self.surf = player_image.convert()
        self.surf.set_colorkey((255, 255, 255), RLEACCEL)
        self.rect = self.surf.get_rect(midbottom=(SCREEN_WIDTH / 2, SCREEN_HEIGHT - 40))

    def update(self, pressed_keys):
        if pressed_keys[K_LEFT] or pressed_keys[K_a]:
            self.rect.move_ip(-20, 0)
        if pressed_keys[K_RIGHT] or pressed_keys[K_d]:
            self.rect.move_ip(20, 0)


        if self.rect.left < 30:
            self.rect.left = 30
        if self.rect.right > SCREEN_WIDTH - 30:
            self.rect.right = SCREEN_WIDTH - 30


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super(Enemy, self).__init__()
        virus_image = pygame.image.load(resource_path("virus.png"))
        virus_image = pygame.transform.scale(virus_image, (100, 100))
        self.surf = virus_image.convert()
        self.surf.set_colorkey((255, 255, 255), RLEACCEL)
        self.rect = self.surf.get_rect(
            center=(
                random.randint(30, SCREEN_WIDTH - 30), 0
            )
        )
        self.speed = random.randint(1, 6)

    def update(self):
        self.rect.move_ip(0, self.speed)
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super(Bullet, self).__init__()
        self.surf = pygame.Surface((5, 15))
        self.surf.fill((255, 0, 0))
        self.rect = self.surf.get_rect(center=(x, y))
        self.speed = 10

    def update(self):
        self.rect.move_ip(0, -self.speed)

        if self.rect.bottom < 0:
            self.kill()

player = Player()
all_sprites = pygame.sprite.Group()
all_sprites.add(player)
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()

pygame.mixer.init()

pygame.init()

clock = pygame.time.Clock()

add_enemy = pygame.USEREVENT + 1

enemy_spawn_time = random.randint(400, 1200)
pygame.time.set_timer(add_enemy, enemy_spawn_time)

running = True
game_over = False
game_over_counter = 0

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == add_enemy:
            new_enemy = Enemy()
            enemies.add(new_enemy)
            all_sprites.add(new_enemy)

            enemy_spawn_time = random.randint(400, 1200)
            pygame.time.set_timer(add_enemy, enemy_spawn_time)

        elif event.type == pygame.KEYDOWN:
            if event.key == K_SPACE:
                bullet = Bullet(player.rect.centerx, player.rect.top)
                bullets.add(bullet)
                all_sprites.add(bullet)


    pressed_keys = pygame.key.get_pressed()
    player.update(pressed_keys)

    enemies.update()
    bullets.update()

    if not game_over:
        for enemy in enemies:
            if enemy.rect.bottom >= SCREEN_HEIGHT:
                game_over = True
                game_over_counter = pygame.time.get_ticks()

                enemies.empty()
                bullets.empty()
                all_sprites.empty()

    pygame.sprite.groupcollide(enemies, bullets, True, True)

    screen.blit(background, (0, 0))

    if not game_over:
        for entity in all_sprites:
            screen.blit(entity.surf, entity.rect)
    else:
        screen.blit(game_over_img, game_over_rect)

    pygame.display.flip()

    if game_over:
        if pygame.time.get_ticks() - game_over_counter > 3000:
            running = False

    clock.tick(70)

pygame.quit()
