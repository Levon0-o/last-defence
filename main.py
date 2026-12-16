import math
import random
import sys
import pygame

pygame.init()
W, H = 900, 650
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("LAST-DEFENSE // CAR CHAOS")
clock = pygame.time.Clock()

# Palette
BG = (9, 13, 19)
ROAD = (35, 40, 48)
WHITE = (235, 240, 245)
MUTED = (130, 145, 160)
CYAN = (45, 220, 245)
RED = (245, 75, 85)
YELLOW = (255, 205, 75)
LANES = [W // 2 - 150, W // 2 - 50, W // 2 + 50, W // 2 + 150]
ROAD_LEFT, ROAD_RIGHT = W // 2 - 225, W // 2 + 225
FONT = pygame.font.SysFont("consolas", 22, bold=True)
SMALL = pygame.font.SysFont("consolas", 15, bold=True)
BIG = pygame.font.SysFont("consolas", 54, bold=True)


def text(surface, value, font, color, pos, center=False):
    image = font.render(str(value), True, color)
    rect = image.get_rect()
    rect.center = pos if center else rect.center
    if not center:
        rect.topleft = pos
    surface.blit(image, rect)


def car_surface(color, player=False):
    surf = pygame.Surface((48, 82), pygame.SRCALPHA)
    # body and cabin
    pygame.draw.rect(surf, (8, 10, 14), (4, 3, 40, 76), border_radius=10)
    pygame.draw.rect(surf, color, (7, 3, 34, 76), border_radius=9)
    pygame.draw.rect(surf, (24, 38, 51), (11, 17, 26, 22), border_radius=5)
    pygame.draw.rect(surf, (24, 38, 51), (11, 48, 26, 15), border_radius=4)
    pygame.draw.rect(surf, (210, 235, 245), (9, 7, 7, 4), border_radius=2)
    pygame.draw.rect(surf, (210, 235, 245), (32, 7, 7, 4), border_radius=2)
    pygame.draw.rect(surf, (255, 55, 55), (9, 70, 7, 5), border_radius=2)
    pygame.draw.rect(surf, (255, 55, 55), (32, 70, 7, 5), border_radius=2)
    if player:
        pygame.draw.rect(surf, CYAN, (2, 26, 3, 27), border_radius=2)
        pygame.draw.rect(surf, CYAN, (43, 26, 3, 27), border_radius=2)
    return surf


PLAYER_IMG = car_surface((35, 155, 235), True)
TRAFFIC_COLORS = [(225, 75, 75), (235, 175, 55), (135, 105, 220), (75, 190, 130), (205, 215, 220)]


def reset():
    return {
        "x": float(W // 2), "traffic": [], "spawn": 0.0, "road_offset": 0.0,
        "score": 0.0, "speed": 300.0, "nitro": 100.0, "boost": False,
        "over": False, "shake": 0.0, "near": 0.0
    }


game = reset()
best = 0


def spawn_traffic():
    lane = random.choice(LANES)
    return {"x": lane + random.randint(-9, 9), "y": -100,
            "speed": random.randint(0, 100),
            "img": car_surface(random.choice(TRAFFIC_COLORS))}


def draw_road(offset):
    screen.fill(BG)
    # roadside panels
    pygame.draw.rect(screen, (17, 24, 32), (ROAD_LEFT - 35, 0, 35, H))
    pygame.draw.rect(screen, (17, 24, 32), (ROAD_RIGHT, 0, 35, H))
    pygame.draw.rect(screen, ROAD, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, H))
    pygame.draw.line(screen, (225, 70, 75), (ROAD_LEFT, 0), (ROAD_LEFT, H), 5)
    pygame.draw.line(screen, (225, 70, 75), (ROAD_RIGHT, 0), (ROAD_RIGHT, H), 5)
    for lane_x in [W // 2 - 100, W // 2, W // 2 + 100]:
        y = -100 + int(offset % 100)
        while y < H:
            pygame.draw.rect(screen, (105, 115, 125), (lane_x - 2, y, 4, 48), border_radius=2)
            y += 100
    # roadside lights
    for y in range(-40 + int(offset % 120), H, 120):
        pygame.draw.circle(screen, CYAN, (ROAD_LEFT - 18, y), 3)
        pygame.draw.circle(screen, CYAN, (ROAD_RIGHT + 18, y), 3)


def draw_hud():
    pygame.draw.rect(screen, (12, 19, 28), (18, 18, 225, 82), border_radius=10)
    text(screen, "DISTANCE", SMALL, MUTED, (34, 29))
    text(screen, f"{int(game['score']):06d} m", FONT, WHITE, (34, 51))
    text(screen, f"BEST  {best:06d}", SMALL, CYAN, (34, 79))
    # nitro meter
    pygame.draw.rect(screen, (12, 19, 28), (W - 238, 18, 220, 62), border_radius=10)
    text(screen, "NITRO [SPACE]", SMALL, MUTED, (W - 220, 27))
    pygame.draw.rect(screen, (45, 55, 65), (W - 220, 52, 184, 12), border_radius=5)
    pygame.draw.rect(screen, CYAN, (W - 220, 52, int(184 * game["nitro"] / 100), 12), border_radius=5)
    text(screen, f"{int(game['speed'] * (1.45 if game['boost'] else 1) / 10)} KM/H", SMALL, YELLOW, (W - 220, 83))


def draw():
    draw_road(game["road_offset"])
    for traffic in game["traffic"]:
        rect = traffic["img"].get_rect(center=(int(traffic["x"]), int(traffic["y"])))
        screen.blit(traffic["img"], rect)
    player_rect = PLAYER_IMG.get_rect(center=(int(game["x"]), H - 115))
    screen.blit(PLAYER_IMG, player_rect)
    if game["boost"] and not game["over"]:
        pygame.draw.polygon(screen, YELLOW, [(game["x"] - 8, H - 72), (game["x"], H - 42 - random.randint(0, 12)), (game["x"] + 8, H - 72)])
    draw_hud()
    if game["near"] > 0:
        text(screen, "CLOSE CALL  +250", SMALL, YELLOW, (W // 2, H - 35), True)
    if game["over"]:
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((3, 6, 10, 205))
        screen.blit(shade, (0, 0))
        text(screen, "WRECKED", BIG, RED, (W // 2, H // 2 - 65), True)
        text(screen, f"DISTANCE  {int(game['score'])} m", FONT, WHITE, (W // 2, H // 2), True)
        text(screen, f"BEST  {best} m", SMALL, CYAN, (W // 2, H // 2 + 38), True)
        text(screen, "PRESS R TO RESTART  //  ESC TO QUIT", SMALL, MUTED, (W // 2, H // 2 + 88), True)
    pygame.display.flip()


running = True
while running:
    dt = min(clock.tick(60) / 1000.0, 0.04)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if game["over"] and event.key == pygame.K_r:
                game = reset()

    keys = pygame.key.get_pressed()
    if not game["over"]:
        game["boost"] = keys[pygame.K_SPACE] and game["nitro"] > 0
        if game["boost"]:
            game["nitro"] = max(0, game["nitro"] - 42 * dt)
        else:
            game["nitro"] = min(100, game["nitro"] + 13 * dt)

        steer = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        game["x"] += steer * (390 if not game["boost"] else 440) * dt
        game["x"] = max(ROAD_LEFT + 30, min(ROAD_RIGHT - 30, game["x"]))

        game["speed"] = min(620, game["speed"] + 5.5 * dt)
        world_speed = game["speed"] * (1.45 if game["boost"] else 1)
        game["road_offset"] += world_speed * dt
        game["score"] += world_speed * dt * 0.08
        game["spawn"] -= dt
        if game["spawn"] <= 0:
            game["traffic"].append(spawn_traffic())
            game["spawn"] = max(0.42, 1.05 - game["score"] / 18000) * random.uniform(0.72, 1.18)

        player_box = pygame.Rect(0, 0, 30, 62)
        player_box.center = (int(game["x"]), H - 115)
        survivors = []
        game["near"] = max(0, game["near"] - dt)
        for traffic in game["traffic"]:
            traffic["y"] += (world_speed - traffic["speed"]) * dt
            enemy_box = pygame.Rect(0, 0, 32, 64)
            enemy_box.center = (int(traffic["x"]), int(traffic["y"]))
            if player_box.colliderect(enemy_box):
                game["over"] = True
                best = max(best, int(game["score"]))
            elif H - 155 < traffic["y"] < H - 70 and abs(traffic["x"] - game["x"]) < 48 and game["near"] <= 0:
                game["score"] += 250
                game["near"] = 0.7
            if traffic["y"] < H + 100:
                survivors.append(traffic)
        game["traffic"] = survivors
        best = max(best, int(game["score"]))

    draw()

pygame.quit()
sys.exit()
