# Imports
import pygame
import sys
import math
import random

# Start Pygame
pygame.init()

# Controls
# RIGHT = faster
# LEFT = slower
# SPACE = pause/resume

# Screen
SCENE_W = 1285
SCENE_H = 650

info = pygame.display.Info()
max_w = info.current_w - 80
max_h = info.current_h - 100

start_scale = min(max_w / SCENE_W, max_h / SCENE_H, 1)
START_W = int(SCENE_W * start_scale)
START_H = int(SCENE_H * start_scale)

window = pygame.display.set_mode((START_W, START_H), pygame.RESIZABLE)
pygame.display.set_caption("Dynamic City Park: Animated Urban Scene")

clock = pygame.time.Clock()
canvas = pygame.Surface((SCENE_W, SCENE_H))
hud_font = pygame.font.SysFont("arial", 18)

# Colors
SKY = (95, 205, 247)
DAY_SKY = (95, 205, 247)
SUNSET_SKY = (245, 145, 95)
NIGHT_SKY = (18, 26, 55)
DEEP_NIGHT_SKY = (8, 12, 30)
SUN_COLOR = (255, 220, 70)
MOON_COLOR = (235, 240, 255)
STAR_COLOR = (255, 255, 220)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)

GRASS_BACK = (124, 205, 58)
GRASS_PARK = (116, 194, 54)

ROAD = (78, 78, 78)
CURB = (215, 215, 215)

ORANGE = (232, 108, 68)
GRAY = (210, 210, 210)
DARK_GRAY = (150, 150, 150)
WINDOW_COLOR = (65, 87, 98)

GREEN = (72, 160, 35)
TREE_GREEN = (102, 188, 35)
BUSH_GREEN = (69, 160, 26)
TRUNK = (135, 85, 38)

RED = (255, 45, 35)
YELLOW_BUS = (245, 195, 45)
MINI_BUS_RED = (220, 45, 45)
BLUE_WINDOW = (85, 165, 215)
CAR_BLUE = (45, 130, 230)
CAR_GREEN = (50, 170, 80)
CAR_ORANGE = (240, 140, 45)
CAR_PURPLE = (165, 85, 210)
CAR_CYAN = (35, 190, 190)

PATH = (245, 224, 190)
WATER = (25, 160, 245)
WATER_LIGHT = (175, 230, 255)

BENCH = (180, 105, 40)
LAMP_LIGHT = (255, 220, 90)

FLOWER_PINK = (255, 95, 145)
FLOWER_YELLOW = (255, 210, 45)
FLOWER_ORANGE = (255, 160, 35)
DOOR_COLOR = (105, 125, 135)

# Position Settings
FLOWER_BED_DOWN = 18

PINE_LEAF_UP = 18

# Fountain Settings
FOUNTAIN_X = 640
FOUNTAIN_Y = 562
FOUNTAIN_SCALE = 0.72

# Time Settings
time_shift = 0.25
time_shift_speed = 0.03
last_time_shift_speed = time_shift_speed
NORMAL_TIME_SHIFT_SPEED = 0.03
TIME_SPEED_STEP = NORMAL_TIME_SHIFT_SPEED
MIN_TIME_SPEED = NORMAL_TIME_SHIFT_SPEED * 0.5
MAX_TIME_SPEED = NORMAL_TIME_SHIFT_SPEED * 10
ANIMATION_SPEED_MAX = 10.0

# Shape Helpers
def rect(surface, color, outline, x, y, w, h, border=2, radius=0):
    pygame.draw.rect(surface, color, (int(x), int(y), int(w), int(h)), border_radius=radius)
    if outline is not None:
        pygame.draw.rect(surface, outline, (int(x), int(y), int(w), int(h)), border, border_radius=radius)

def circle(surface, color, outline, x, y, r, border=2):
    pygame.draw.circle(surface, color, (int(x), int(y)), int(r))
    if outline is not None:
        pygame.draw.circle(surface, outline, (int(x), int(y)), int(r), border)

def ellipse(surface, color, outline, x, y, w, h, border=2):
    pygame.draw.ellipse(surface, color, (int(x), int(y), int(w), int(h)))
    if outline is not None:
        pygame.draw.ellipse(surface, outline, (int(x), int(y), int(w), int(h)), border)

def polygon(surface, color, outline, points, border=2):
    pts = [(int(px), int(py)) for px, py in points]
    pygame.draw.polygon(surface, color, pts)
    if outline is not None:
        pygame.draw.polygon(surface, outline, pts, border)

def line(surface, color, start, end, width=2):
    pygame.draw.line(
        surface,
        color,
        (int(start[0]), int(start[1])),
        (int(end[0]), int(end[1])),
        width,
    )

def bezier_points(p0, p1, p2, p3, total=60):
    points = []

    for i in range(total + 1):
        t = i / total

        x = (
            (1 - t) ** 3 * p0[0]
            + 3 * (1 - t) ** 2 * t * p1[0]
            + 3 * (1 - t) * t ** 2 * p2[0]
            + t ** 3 * p3[0]
        )

        y = (
            (1 - t) ** 3 * p0[1]
            + 3 * (1 - t) ** 2 * t * p1[1]
            + 3 * (1 - t) * t ** 2 * p2[1]
            + t ** 3 * p3[1]
        )

        points.append((int(x), int(y)))

    return points

def thick_curve(surface, color, points, width):
    pygame.draw.lines(surface, color, False, points, width)

    radius = width // 2
    for p in points:
        pygame.draw.circle(surface, color, p, radius)

# Math Helpers
def clamp(value, low, high):
    return max(low, min(high, value))

def lerp(a, b, t):
    return a + (b - a) * t

def lerp_color(c1, c2, t):
    t = clamp(t, 0, 1)
    return (
        int(lerp(c1[0], c2[0], t)),
        int(lerp(c1[1], c2[1], t)),
        int(lerp(c1[2], c2[2], t)),
    )

def get_day_factor():
    raw = math.sin(2 * math.pi * time_shift)
    return clamp((raw + 0.18) / 1.18, 0, 1)

def get_night_factor():
    return 1 - get_day_factor()

def get_animation_speed_factor():
    if time_shift_speed <= 0:
        return 0.0

    return clamp(
        time_shift_speed / NORMAL_TIME_SHIFT_SPEED,
        0.0,
        ANIMATION_SPEED_MAX
    )

def get_twilight_factor():
    sunrise = 1 - min(abs(time_shift - 0.00), abs(time_shift - 1.00)) / 0.12
    sunset = 1 - abs(time_shift - 0.50) / 0.12
    return clamp(max(sunrise, sunset), 0, 1)

def get_sky_color():
    day_factor = get_day_factor()
    night_factor = get_night_factor()
    twilight_factor = get_twilight_factor()

    sky = lerp_color(DEEP_NIGHT_SKY, DAY_SKY, day_factor)

    if twilight_factor > 0:
        sunset_mix = twilight_factor * (0.75 if night_factor > 0.25 else 0.35)
        sky = lerp_color(sky, SUNSET_SKY, sunset_mix)

    return sky

def get_dynamic_window_color():
    night = get_night_factor()
    return lerp_color(WINDOW_COLOR, (255, 215, 105), night * 0.70)

def get_cloud_color():
    night = get_night_factor()
    return lerp_color(WHITE, (110, 125, 155), night * 0.75)

# Star Data
STAR_RANDOM = random.Random(42)
stars = [
    {
        "x": STAR_RANDOM.randint(20, SCENE_W - 20),
        "y": STAR_RANDOM.randint(20, 260),
        "r": STAR_RANDOM.choice([1, 1, 1, 2]),
        "twinkle": STAR_RANDOM.random() * 6.28,
    }
    for _ in range(90)
]

# Stars
def draw_stars(surface, time_value):
    night = get_night_factor()

    if night <= 0.10:
        return

    for star in stars:
        twinkle = 0.55 + 0.45 * math.sin(time_value * 2.5 + star["twinkle"])
        alpha = int(220 * night * twinkle)

        star_surface = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.circle(
            star_surface,
            (STAR_COLOR[0], STAR_COLOR[1], STAR_COLOR[2], alpha),
            (4, 4),
            star["r"]
        )
        surface.blit(star_surface, (star["x"] - 4, star["y"] - 4))

# Sun and Moon
def draw_sun_moon(surface):
    sky_color = get_sky_color()

    if 0.0 <= time_shift <= 0.5:
        sun_progress = time_shift / 0.5
        sun_x = 85 + sun_progress * (SCENE_W - 170)
        sun_y = 285 - math.sin(math.pi * sun_progress) * 225

        glow = pygame.Surface((150, 150), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 215, 80, 65), (75, 75), 68)
        pygame.draw.circle(glow, (255, 235, 115, 95), (75, 75), 45)
        surface.blit(glow, (int(sun_x - 75), int(sun_y - 75)))

        pygame.draw.circle(surface, SUN_COLOR, (int(sun_x), int(sun_y)), 30)
        pygame.draw.circle(surface, (255, 245, 150), (int(sun_x - 8), int(sun_y - 8)), 10)

    moon_phase = (time_shift - 0.5) % 1.0

    if 0.0 <= moon_phase <= 0.5:
        moon_progress = moon_phase / 0.5
        moon_x = 85 + moon_progress * (SCENE_W - 170)
        moon_y = 285 - math.sin(math.pi * moon_progress) * 220

        moon_glow = pygame.Surface((130, 130), pygame.SRCALPHA)
        pygame.draw.circle(moon_glow, (190, 210, 255, 55), (65, 65), 58)
        surface.blit(moon_glow, (int(moon_x - 65), int(moon_y - 65)))

        pygame.draw.circle(surface, MOON_COLOR, (int(moon_x), int(moon_y)), 25)
        pygame.draw.circle(surface, sky_color, (int(moon_x + 10), int(moon_y - 4)), 25)

# Time Panel
def draw_time_hud(surface):
    label = "Night" if get_night_factor() > 0.55 else "Day"
    speed_factor = get_animation_speed_factor()

    if time_shift_speed <= 0:
        time_speed_text = "Time speed: paused"
        animation_speed_text = "Animation speed: paused"
    else:
        time_speed_text = f"Time speed: {speed_factor:.1f}x"
        animation_speed_text = f"Animation speed: {speed_factor:.1f}x"

    lines = [
        f"{label} cycle: {time_shift:.2f}",
        time_speed_text,
        animation_speed_text,
        "Keys: RIGHT faster | LEFT slower | SPACE pause/resume",
    ]

    panel = pygame.Surface((520, 92), pygame.SRCALPHA)
    pygame.draw.rect(panel, (0, 0, 0, 105), (0, 0, 520, 92), border_radius=8)

    for i, text_line in enumerate(lines):
        txt = hud_font.render(text_line, True, (255, 255, 255))
        panel.blit(txt, (12, 10 + i * 20))

    surface.blit(panel, (18, 18))

# Cloud
def draw_cloud(surface, x, y, scale=1.0):
    cloud_color = get_cloud_color()
    circle(surface, cloud_color, None, x - 42 * scale, y + 8 * scale, 21 * scale)
    circle(surface, cloud_color, None, x - 15 * scale, y - 10 * scale, 28 * scale)
    circle(surface, cloud_color, None, x + 20 * scale, y - 12 * scale, 34 * scale)
    circle(surface, cloud_color, None, x + 52 * scale, y + 6 * scale, 24 * scale)

    ellipse(surface, cloud_color, None, x - 75 * scale, y, 150 * scale, 36 * scale)

# Pine Tree
def draw_pine_tree(surface, x, ground_y, scale=1.0):
    trunk_w = 12 * scale
    trunk_h = 48 * scale

    rect(surface, TRUNK, None, x - trunk_w // 2, ground_y - trunk_h, trunk_w, trunk_h)

    leaf_up = PINE_LEAF_UP * scale

    polygon(
        surface,
        GREEN,
        None,
        [
            (x, ground_y - 125 * scale - leaf_up),
            (x - 42 * scale, ground_y - 60 * scale - leaf_up),
            (x + 42 * scale, ground_y - 60 * scale - leaf_up),
        ],
    )

    polygon(
        surface,
        GREEN,
        None,
        [
            (x, ground_y - 94 * scale - leaf_up),
            (x - 52 * scale, ground_y - 30 * scale - leaf_up),
            (x + 52 * scale, ground_y - 30 * scale - leaf_up),
        ],
    )

    polygon(
        surface,
        GREEN,
        None,
        [
            (x, ground_y - 65 * scale - leaf_up),
            (x - 42 * scale, ground_y - leaf_up),
            (x + 42 * scale, ground_y - leaf_up),
        ],
    )

# Round Tree
def draw_round_tree(surface, x, ground_y, scale=1.0):
    trunk_w = 15 * scale
    trunk_h = 58 * scale

    rect(surface, TRUNK, None, x - trunk_w // 2, ground_y - trunk_h, trunk_w, trunk_h)
    circle(surface, TREE_GREEN, None, x, ground_y - trunk_h - 28 * scale, 38 * scale)

# Bush
def draw_bush(surface, x, y, scale=1.0):
    circle(surface, BUSH_GREEN, None, x - 22 * scale, y + 7 * scale, 14 * scale)
    circle(surface, BUSH_GREEN, None, x, y, 19 * scale)
    circle(surface, BUSH_GREEN, None, x + 22 * scale, y + 7 * scale, 14 * scale)

    ellipse(surface, BUSH_GREEN, None, x - 38 * scale, y, 76 * scale, 24 * scale)

# Window
def draw_window(surface, x, y, w=22, h=28, move_x=0, move_y=0):
    rect(surface, get_dynamic_window_color(), BLACK, x + move_x, y + move_y, w, h, 2)

# Left Building
def draw_left_building(surface):
    x = 130
    y = 211

    rect(surface, ORANGE, BLACK, x, y, 220, 115, 2)
    rect(surface, GRAY, BLACK, x + 70, y, 78, 115, 2)

    rect(surface, GRAY, BLACK, x - 5, y - 10, 230, 10, 2)
    rect(surface, WHITE, None, x, y + 55, 220, 7, 0)

    for wx in [x + 24, x + 58, x + 162, x + 192]:
        draw_window(surface, wx, y + 20, 22, 28, -12, 0)
        draw_window(surface, wx, y + 74, 22, 28, -12, 0)

    draw_window(surface, x + 87, y + 20, 22, 28, 0, 0)
    draw_window(surface, x + 116, y + 20, 22, 28, 0, 0)

    rect(surface, WINDOW_COLOR, BLACK, x + 92, y + 74, 42, 41, 2)
    line(surface, BLACK, (x + 113, y + 74), (x + 113, y + 115), 2)

    rect(surface, (238, 238, 238), BLACK, x + 80, y + 113, 70, 6, 1)
    rect(surface, (238, 238, 238), BLACK, x + 70, y + 119, 90, 6, 1)

# Balcony
def draw_balcony(surface, x, y, w):
    rect(surface, (240, 240, 240), BLACK, x, y, w, 7, 1)

    line(surface, BLACK, (x + 8, y), (x + 8, y - 22), 2)
    line(surface, BLACK, (x + w - 8, y), (x + w - 8, y - 22), 2)
    line(surface, BLACK, (x + 8, y - 22), (x + w - 8, y - 22), 2)

    for i in range(4):
        xx = x + 18 + i * 16
        line(surface, BLACK, (xx, y), (xx, y - 22), 2)

# Center Building
def draw_center_building(surface):
    x = 425
    y = 132

    rect(surface, ORANGE, BLACK, x, y + 20, 130, 170, 2)
    rect(surface, ORANGE, BLACK, x + 295, y + 20, 130, 170, 2)
    rect(surface, ORANGE, BLACK, x + 120, y, 185, 205, 2)

    rect(surface, GRAY, BLACK, x - 4, y + 20, 433, 10, 2)
    rect(surface, GRAY, BLACK, x + 115, y - 10, 195, 10, 2)

    rect(surface, DARK_GRAY, None, x, y + 185, 425, 10, 0)

    for wx in [x + 145, x + 190, x + 235]:
        draw_window(surface, wx, y + 22, 22, 30, 10, 13)
        draw_window(surface, wx, y + 84, 22, 30, 10, 12)

    for wx in [x + 25, x + 70]:
        draw_window(surface, wx, y + 45, 22, 30, 0, 0)
        draw_window(surface, wx, y + 100, 22, 30, 0, 0)
        draw_window(surface, wx, y + 140, 22, 30, 0, 10)

    for wx in [x + 325, x + 370]:
        draw_window(surface, wx, y + 45, 22, 30, 10, 0)
        draw_window(surface, wx, y + 100, 22, 30, 10, 0)
        draw_window(surface, wx, y + 140, 22, 30, 10, 10)

    draw_balcony(surface, x + 12, y + 80, 90)
    draw_balcony(surface, x + 12, y + 136, 90)
    draw_balcony(surface, x + 323, y + 80, 90)
    draw_balcony(surface, x + 323, y + 136, 90)

    rect(surface, WINDOW_COLOR, BLACK, x + 175, y + 140, 75, 58, 2)
    line(surface, BLACK, (x + 210, y + 140), (x + 210, y + 198), 2)

    rect(surface, WHITE, BLACK, x + 160, y + 130, 105, 10, 1)
    rect(surface, (240, 240, 240), BLACK, x + 145, y + 198, 115, 6, 1)
    rect(surface, (240, 240, 240), BLACK, x + 132, y + 204, 140, 6, 1)

# Right Building
def draw_right_building(surface):
    x = 955
    y = 90
    scale = 0.52

    body_points = [
        (x + 15 * scale, y + 455 * scale),
        (x + 405 * scale, y + 455 * scale),
        (x + 405 * scale, y + 58 * scale),
        (x + 5 * scale, y + 5 * scale),
    ]
    polygon(surface, GRAY, BLACK, body_points, 3)

    roof_points = [
        (x - 10 * scale, y),
        (x + 425 * scale, y + 58 * scale),
        (x + 425 * scale, y + 85 * scale),
        (x - 10 * scale, y + 28 * scale),
    ]
    polygon(surface, GREEN, BLACK, roof_points, 3)

    win_w = 45 * scale
    win_h = 55 * scale

    start_x = x + 70 * scale
    start_y = y + 120 * scale
    gap_x = 95 * scale
    gap_y = 100 * scale

    for row in range(2):
        for col in range(3):
            wx = start_x + col * gap_x + 0
            wy = start_y + row * gap_y + 0
            rect(surface, WINDOW_COLOR, BLACK, wx, wy, win_w, win_h, 3)

    rect(
        surface,
        GREEN,
        BLACK,
        x + 55 * scale,
        y + 320 * scale,
        280 * scale,
        38 * scale,
        3
    )

    rect(
        surface,
        DOOR_COLOR,
        BLACK,
        x + 90 * scale,
        y + 350 * scale,
        210 * scale,
        105 * scale,
        3
    )

    line(
        surface,
        BLACK,
        (x + 160 * scale, y + 358 * scale),
        (x + 160 * scale, y + 453 * scale),
        3
    )
    line(
        surface,
        BLACK,
        (x + 230 * scale, y + 358 * scale),
        (x + 230 * scale, y + 453 * scale),
        3
    )

# Road
def draw_road(surface):
    rect(surface, CURB, None, 0, 326, SCENE_W, 18, 0)
    rect(surface, ROAD, None, 0, 344, SCENE_W, 95, 0)
    rect(surface, CURB, None, 0, 439, SCENE_W, 20, 0)

    x = 22
    while x < SCENE_W:
        rect(surface, WHITE, None, x, 386, 48, 6, 0, 3)
        x += 90

# Vehicle Road Light
def draw_vehicle_road_light(surface, head_x, road_y, scale=1.0, direction="right", length=90, height=30):
    night = get_night_factor()

    if night <= 0.18:
        return

    light_w = int(length * scale)
    light_h = int(height * scale)
    alpha = int(105 * night)

    light_surface = pygame.Surface((light_w, light_h), pygame.SRCALPHA)

    pygame.draw.ellipse(
        light_surface,
        (255, 225, 90, alpha),
        (0, 0, light_w, light_h)
    )

    pygame.draw.ellipse(
        light_surface,
        (255, 245, 170, int(alpha * 0.55)),
        (int(light_w * 0.15), int(light_h * 0.25), int(light_w * 0.55), int(light_h * 0.45))
    )

    if direction == "left":
        draw_x = int(head_x - light_w + 4 * scale)
    else:
        draw_x = int(head_x - 4 * scale)

    draw_y = int(road_y - light_h / 2)
    surface.blit(light_surface, (draw_x, draw_y))

# Car
def draw_car(surface, x, y, scale=1.0, body_color=RED, direction="right"):
    car_w = 126 * scale

    def px(local_x):
        if direction == "left":
            return x + car_w - local_x * scale
        return x + local_x * scale

    def point(local_x, local_y):
        return (px(local_x), y + local_y * scale)

    def mirrored_rect(local_x, local_y, w, h, color, outline=BLACK, border=1):
        if direction == "left":
            rx = x + car_w - (local_x + w) * scale
        else:
            rx = x + local_x * scale

        rect(
            surface,
            color,
            outline,
            rx,
            y + local_y * scale,
            w * scale,
            h * scale,
            border
        )

    draw_vehicle_road_light(surface, point(123, 31)[0], point(123, 45)[1], scale, direction, 95, 28)

    body_points = [
        point(0, 32),
        point(12, 18),
        point(30, 2),
        point(92, 2),
        point(118, 20),
        point(126, 34),
        point(115, 43),
        point(12, 43),
    ]
    polygon(surface, body_color, BLACK, body_points, 2)

    window_down = 14

    front_window = [
        point(30, 8 + window_down),
        point(43, -8 + window_down),
        point(60, -8 + window_down),
        point(60, 8 + window_down),
    ]
    polygon(surface, BLUE_WINDOW, BLACK, front_window, 2)

    back_window = [
        point(66, 8 + window_down),
        point(66, -8 + window_down),
        point(88, -8 + window_down),
        point(102, 8 + window_down),
    ]
    polygon(surface, BLUE_WINDOW, BLACK, back_window, 2)

    line(
        surface,
        BLACK,
        point(63, 8 + window_down),
        point(63, 38),
        2
    )

    mirrored_rect(119, 27, 6, 6, (255, 230, 80), BLACK, 1)
    mirrored_rect(2, 28, 5, 7, (180, 30, 30), BLACK, 1)

    circle(surface, BLACK, BLACK, *point(32, 43), 12 * scale, 2)
    circle(surface, (110, 110, 110), BLACK, *point(32, 43), 6 * scale, 1)

    circle(surface, BLACK, BLACK, *point(98, 43), 12 * scale, 2)
    circle(surface, (110, 110, 110), BLACK, *point(98, 43), 6 * scale, 1)

# Bus
def draw_bus(surface, x, y, scale=1.0, direction="left", body_color=YELLOW_BUS):
    bus_w = 190 * scale

    def bx(local_x):
        if direction == "right":
            return x + bus_w - local_x * scale
        return x + local_x * scale

    def point(local_x, local_y):
        return (bx(local_x), y + local_y * scale)

    def mirrored_rect(local_x, local_y, w, h, color, outline=BLACK, border=1, radius=0):
        if direction == "right":
            rx = x + bus_w - (local_x + w) * scale
        else:
            rx = x + local_x * scale

        rect(
            surface,
            color,
            outline,
            rx,
            y + local_y * scale,
            w * scale,
            h * scale,
            border,
            radius
        )

    draw_vehicle_road_light(surface, point(-4, 39)[0], point(-4, 62)[1], scale, direction, 125, 32)

    rect(surface, body_color, BLACK, x, y, 190 * scale, 58 * scale, 2, 6)

    mirrored_rect(-6, 11, 6, 34, body_color, BLACK, 2)

    for wx in [12, 44, 76, 108, 140]:
        mirrored_rect(wx, 13, 26, 23, BLUE_WINDOW, BLACK, 2)

    mirrored_rect(186, 19, 5, 12, (220, 55, 55), BLACK, 1)

    mirrored_rect(-4, 35, 5, 8, (255, 230, 80), BLACK, 1)

    circle(surface, BLACK, BLACK, *point(40, 58), 14 * scale, 2)
    circle(surface, (110, 110, 110), BLACK, *point(40, 58), 7 * scale, 1)

    circle(surface, BLACK, BLACK, *point(160, 58), 14 * scale, 2)
    circle(surface, (110, 110, 110), BLACK, *point(160, 58), 7 * scale, 1)

# Vehicle Selector
def draw_vehicle(surface, vehicle, direction):
    if vehicle["type"] == "bus":
        draw_bus(
            surface,
            vehicle["x"],
            vehicle["y"],
            vehicle["scale"],
            direction,
            vehicle.get("color", YELLOW_BUS)
        )
    else:
        draw_car(
            surface,
            vehicle["x"],
            vehicle["y"],
            vehicle["scale"],
            vehicle["color"],
            direction
        )

# Flower
def draw_flower(surface, x, y, color):
    circle(surface, color, None, x - 4, y, 3, 0)
    circle(surface, color, None, x + 4, y, 3, 0)
    circle(surface, color, None, x, y - 4, 3, 0)
    circle(surface, color, None, x, y + 4, 3, 0)
    circle(surface, FLOWER_YELLOW, None, x, y, 2, 0)

# Flower Bed
def draw_flower_bed(surface, x, y, right=False):
    ellipse(surface, GREEN, None, x - 58, y - 17, 116, 34)

    if right:
        data = [
            (-30, 0, FLOWER_PINK),
            (-14, -6, FLOWER_PINK),
            (4, 2, FLOWER_ORANGE),
            (22, -4, FLOWER_YELLOW),
            (38, 5, FLOWER_ORANGE),
            (50, -2, FLOWER_YELLOW),
        ]
    else:
        data = [
            (-32, 2, FLOWER_YELLOW),
            (-16, -5, FLOWER_ORANGE),
            (2, 2, FLOWER_YELLOW),
            (20, -6, FLOWER_PINK),
            (34, 4, FLOWER_ORANGE),
            (47, -2, FLOWER_YELLOW),
        ]

    for dx, dy, color in data:
        draw_flower(surface, x + dx, y + dy, color)

# Lamp
def draw_lamp(surface, x, y, scale=1.0):
    night = get_night_factor()

    if night > 0.25:
        glow_size = int(95 * scale)
        glow = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        pygame.draw.circle(
            glow,
            (255, 220, 90, int(95 * night)),
            (glow_size // 2, glow_size // 2),
            glow_size // 2
        )
        surface.blit(glow, (int(x - glow_size // 2), int(y + 28 * scale - glow_size // 2)))

    rect(surface, BLACK, BLACK, x - 9 * scale, y + 88 * scale, 18 * scale, 7 * scale, 1)
    rect(surface, BLACK, BLACK, x - 5 * scale, y + 80 * scale, 10 * scale, 8 * scale, 1)
    rect(surface, BLACK, BLACK, x - 2 * scale, y + 15 * scale, 4 * scale, 65 * scale, 1)

    polygon(
        surface,
        LAMP_LIGHT,
        BLACK,
        [
            (x - 12 * scale, y + 15 * scale),
            (x + 12 * scale, y + 15 * scale),
            (x + 8 * scale, y + 43 * scale),
            (x - 8 * scale, y + 43 * scale),
        ],
        2,
    )

    polygon(
        surface,
        BLACK,
        BLACK,
        [
            (x - 15 * scale, y + 15 * scale),
            (x, y),
            (x + 15 * scale, y + 15 * scale),
        ],
        2,
    )

# Bench
def draw_bench(surface, x, y, scale=1.0):
    rect(surface, BLACK, BLACK, x + 8 * scale, y + 36 * scale, 5 * scale, 22 * scale, 1)
    rect(surface, BLACK, BLACK, x + 86 * scale, y + 36 * scale, 5 * scale, 22 * scale, 1)

    rect(surface, BENCH, BLACK, x, y, 100 * scale, 10 * scale, 2)
    rect(surface, BENCH, BLACK, x, y + 15 * scale, 100 * scale, 10 * scale, 2)
    rect(surface, BENCH, BLACK, x, y + 30 * scale, 100 * scale, 10 * scale, 2)

# Park Ground
def draw_park_base_and_paths(surface):
    rect(surface, lerp_color(GRASS_PARK, (28, 68, 34), get_night_factor() * 0.65), None, 0, 459, SCENE_W, SCENE_H - 459, 0)

    path_a = bezier_points((-40, 560), (145, 495), (370, 488), (540, 515), 65)
    path_b = bezier_points((540, 515), (620, 535), (745, 522), (850, 500), 65)
    path_c = bezier_points((850, 500), (1030, 470), (1185, 505), (1320, 560), 65)

    main_path = path_a + path_b + path_c
    thick_curve(surface, PATH, main_path, 50)

    path_d = bezier_points((230, 670), (360, 575), (500, 535), (625, 535), 65)
    path_e = bezier_points((625, 535), (775, 535), (920, 575), (1050, 670), 65)

    lower_path = path_d + path_e
    thick_curve(surface, PATH, lower_path, 58)

    ellipse(surface, PATH, None, 475, 500, 330, 125)

# Water Drop
class WaterDrop:
    def __init__(self, x, y):
        self.start_x = x
        self.start_y = y
        self.reset()

    def reset(self):
        s = FOUNTAIN_SCALE

        self.x = self.start_x
        self.y = self.start_y

        self.vx = random.uniform(-1.8 * s, 1.8 * s)
        self.vy = random.uniform(-6.2 * s, -3.6 * s)
        self.gravity = 0.22 * s

        self.radius = random.randint(1, 3)
        self.life = random.randint(35, 65)

    def update(self, speed_factor=1.0):
        s = FOUNTAIN_SCALE

        if speed_factor <= 0:
            return

        self.x += self.vx * speed_factor
        self.y += self.vy * speed_factor
        self.vy += self.gravity * speed_factor
        self.life -= speed_factor

        if self.y > self.start_y + int(34 * s) or self.life <= 0:
            self.reset()

    def draw(self, surface):
        pygame.draw.circle(surface, WATER_LIGHT, (int(self.x), int(self.y)), self.radius)

# Fountain Base
def draw_fountain_base(surface, cx, cy):
    s = FOUNTAIN_SCALE

    shadow = pygame.Surface((int(300 * s), int(110 * s)), pygame.SRCALPHA)
    pygame.draw.ellipse(
        shadow,
        (0, 0, 0, 45),
        (int(25 * s), int(45 * s), int(250 * s), int(44 * s))
    )
    surface.blit(shadow, (cx - int(150 * s), cy - int(45 * s)))

    pygame.draw.ellipse(
        surface,
        (105, 105, 105),
        (cx - int(140 * s), cy - int(30 * s), int(280 * s), int(88 * s))
    )

    pygame.draw.ellipse(
        surface,
        (165, 165, 165),
        (cx - int(136 * s), cy - int(38 * s), int(272 * s), int(88 * s))
    )

    pygame.draw.ellipse(
        surface,
        BLACK,
        (cx - int(136 * s), cy - int(38 * s), int(272 * s), int(88 * s)),
        2
    )

    pygame.draw.ellipse(
        surface,
        (210, 210, 210),
        (cx - int(116 * s), cy - int(28 * s), int(232 * s), int(66 * s))
    )

    pygame.draw.ellipse(
        surface,
        BLACK,
        (cx - int(116 * s), cy - int(28 * s), int(232 * s), int(66 * s)),
        2
    )

    pygame.draw.ellipse(
        surface,
        WATER,
        (cx - int(95 * s), cy - int(18 * s), int(190 * s), int(44 * s))
    )

    pygame.draw.ellipse(
        surface,
        BLACK,
        (cx - int(95 * s), cy - int(18 * s), int(190 * s), int(44 * s)),
        1
    )

    pygame.draw.ellipse(
        surface,
        (230, 230, 230),
        (cx - int(136 * s), cy - int(38 * s), int(272 * s), int(88 * s)),
        4
    )

    pygame.draw.rect(
        surface,
        (95, 95, 95),
        (cx - int(8 * s), cy - int(29 * s), int(16 * s), int(31 * s))
    )

    pygame.draw.ellipse(
        surface,
        (165, 165, 165),
        (cx - int(13 * s), cy - int(36 * s), int(26 * s), int(13 * s))
    )

    pygame.draw.ellipse(
        surface,
        BLACK,
        (cx - int(13 * s), cy - int(36 * s), int(26 * s), int(13 * s)),
        1
    )

# Fountain Ripples
def draw_fountain_ripples(surface, cx, cy, frame):
    s = FOUNTAIN_SCALE

    for i in range(4):
        size = int((22 + i * 28 + (frame % 28)) * s)

        alpha_surface = pygame.Surface((int(240 * s), int(80 * s)), pygame.SRCALPHA)

        pygame.draw.ellipse(
            alpha_surface,
            (210, 245, 255, 130),
            (
                int(120 * s - size // 2),
                int(40 * s - size // 7),
                size,
                int(size // 3),
            ),
            2
        )

        surface.blit(alpha_surface, (cx - int(120 * s), cy - int(38 * s)))

# Fountain Jets
def draw_water_jets(surface, cx, cy, time_value):
    s = FOUNTAIN_SCALE

    frame_wave = math.sin(time_value * 5)

    main_h = int((82 + frame_wave * 8) * s)
    side_h = int((55 + math.sin(time_value * 5 + 1.5) * 6) * s)

    pygame.draw.line(
        surface,
        WATER_LIGHT,
        (cx, cy - int(33 * s)),
        (cx, cy - main_h),
        max(2, int(6 * s))
    )

    pygame.draw.line(
        surface,
        WHITE,
        (cx + int(3 * s), cy - int(36 * s)),
        (cx + int(3 * s), cy - main_h + int(8 * s)),
        max(1, int(2 * s))
    )

    pygame.draw.arc(
        surface,
        WATER_LIGHT,
        (cx - int(74 * s), cy - side_h - int(20 * s), int(75 * s), int(80 * s)),
        math.radians(205),
        math.radians(335),
        max(2, int(4 * s))
    )

    pygame.draw.arc(
        surface,
        WATER_LIGHT,
        (cx - int(1 * s), cy - side_h - int(20 * s), int(75 * s), int(80 * s)),
        math.radians(205),
        math.radians(335),
        max(2, int(4 * s))
    )

    pygame.draw.arc(
        surface,
        WHITE,
        (cx - int(67 * s), cy - side_h - int(16 * s), int(60 * s), int(66 * s)),
        math.radians(210),
        math.radians(330),
        max(1, int(2 * s))
    )

    pygame.draw.arc(
        surface,
        WHITE,
        (cx + int(7 * s), cy - side_h - int(16 * s), int(60 * s), int(66 * s)),
        math.radians(210),
        math.radians(330),
        max(1, int(2 * s))
    )

# Fountain Animation
def update_fountain_particles(speed_factor=1.0):
    for drop in fountain_drops:
        drop.update(speed_factor)

# Fountain
def draw_fountain(surface, cx, cy, time_value):
    frame = int(time_value * 60)

    draw_fountain_ripples(surface, cx, cy, frame)
    draw_water_jets(surface, cx, cy, time_value)

    for drop in fountain_drops:
        drop.draw(surface)

    draw_fountain_base(surface, cx, cy)

# Park Objects
def draw_park_objects(surface, animation_time_value):
    # Park Trees
    draw_round_tree(surface, 190, 586, 0.86)
    draw_round_tree(surface, 1125, 586, 0.86)

    # Bushes
    draw_bush(surface, 70, 615, 0.8)
    draw_bush(surface, 385, 535, 0.75)
    draw_bush(surface, 535, 464, 0.8)
    draw_bush(surface, 760, 464, 0.82)
    draw_bush(surface, 900, 535, 0.78)
    draw_bush(surface, 1210, 615, 0.78)

    # Flower Beds
    draw_flower_bed(surface, 280, 506 + FLOWER_BED_DOWN, right=False)
    draw_flower_bed(surface, 1015, 506 + FLOWER_BED_DOWN, right=True)

    # Lamps
    draw_lamp(surface, 105, 492, 0.95)
    draw_lamp(surface, 485, 430, 0.95)
    draw_lamp(surface, 815, 430, 0.95)
    draw_lamp(surface, 1185, 492, 0.95)

    # Benches
    draw_bench(surface, 245, 558, 0.88)
    draw_bench(surface, 595, 468, 0.88)
    draw_bench(surface, 940, 558, 0.88)

    # Fountain
    draw_fountain(surface, FOUNTAIN_X, FOUNTAIN_Y, animation_time_value)

# Cloud Data
clouds = [
    {"x": 160, "y": 52, "scale": 1.00, "speed": 7, "amp": 2, "phase": 0.0},
    {"x": 420, "y": 75, "scale": 0.55, "speed": 9, "amp": 1.5, "phase": 1.2},
    {"x": 945, "y": 58, "scale": 0.92, "speed": 6, "amp": 2, "phase": 2.0},
    {"x": 1115, "y": 78, "scale": 0.65, "speed": 8, "amp": 1.5, "phase": 3.1},
    {"x": 300, "y": 150, "scale": 0.62, "speed": 5, "amp": 1.2, "phase": 4.0},
]

# Cloud Animation
def update_clouds(dt, speed_factor=1.0):
    for cloud in clouds:
        cloud["x"] += cloud["speed"] * dt * speed_factor

        if cloud["x"] > SCENE_W + 100:
            cloud["x"] = -100

# Clouds
def draw_clouds(surface, time_value):
    for cloud in clouds:
        natural_y = cloud["y"] + math.sin(time_value * 0.7 + cloud["phase"]) * cloud["amp"]
        draw_cloud(surface, cloud["x"], natural_y, cloud["scale"])

# Background
def draw_static_background(surface, time_value):
    surface.fill(get_sky_color())

    # Sky Objects
    draw_stars(surface, time_value)
    draw_sun_moon(surface)
    draw_clouds(surface, time_value)

    # Back Grass
    grass_back_color = lerp_color(GRASS_BACK, (35, 70, 35), get_night_factor() * 0.65)
    rect(surface, grass_back_color, None, 0, 285, SCENE_W, 60, 0)

    # Background Trees
    draw_pine_tree(surface, 70, 335, 0.80)
    draw_pine_tree(surface, 120, 335, 0.88)
    draw_bush(surface, 132, 314, 0.78)

    draw_round_tree(surface, 390, 322, 0.95)
    draw_bush(surface, 420, 316, 0.72)

    draw_pine_tree(surface, 875, 330, 0.78)
    draw_round_tree(surface, 925, 320, 0.95)

    draw_round_tree(surface, 1180, 325, 0.86)
    draw_pine_tree(surface, 1230, 335, 0.72)
    draw_bush(surface, 1195, 318, 0.72)

    # Buildings
    draw_left_building(surface)
    draw_center_building(surface)
    draw_right_building(surface)

# Display
def show_scaled_canvas():
    win_w, win_h = window.get_size()

    scale = min(win_w / SCENE_W, win_h / SCENE_H)
    draw_w = int(SCENE_W * scale)
    draw_h = int(SCENE_H * scale)

    x_offset = (win_w - draw_w) // 2
    y_offset = (win_h - draw_h) // 2

    window.fill(get_sky_color())

    scaled_canvas = pygame.transform.smoothscale(canvas, (draw_w, draw_h))
    window.blit(scaled_canvas, (x_offset, y_offset))

    pygame.display.update()

# Vehicle Data
VEHICLE_SPEED = 115

RIGHT_VEHICLE_GAP = 430
LEFT_VEHICLE_GAP = 430

vehicles_right = [
    {"type": "car", "x": -1280, "y": 372, "scale": 1.00, "color": RED},
    {"type": "bus", "x": -850, "y": 356, "scale": 0.82, "color": MINI_BUS_RED},
    {"type": "car", "x": -420, "y": 376, "scale": 0.92, "color": CAR_BLUE},
    {"type": "car", "x": 10, "y": 369, "scale": 0.88, "color": CAR_ORANGE},
    {"type": "bus", "x": 440, "y": 354, "scale": 0.78, "color": MINI_BUS_RED},
    {"type": "car", "x": 870, "y": 379, "scale": 0.82, "color": CAR_CYAN},
]

vehicles_left = [
    {"type": "bus", "x": 1290, "y": 326, "scale": 0.92, "color": YELLOW_BUS},
    {"type": "car", "x": 1720, "y": 334, "scale": 0.88, "color": CAR_GREEN},
    {"type": "car", "x": 2150, "y": 337, "scale": 0.82, "color": CAR_PURPLE},
    {"type": "bus", "x": 2580, "y": 324, "scale": 0.86, "color": MINI_BUS_RED},
    {"type": "car", "x": 3010, "y": 331, "scale": 0.78, "color": CAR_BLUE},
    {"type": "car", "x": 3440, "y": 338, "scale": 0.84, "color": CAR_ORANGE},
]

# Fountain Drops
fountain_drops = [
    WaterDrop(
        FOUNTAIN_X,
        FOUNTAIN_Y - int(25 * FOUNTAIN_SCALE)
    )
    for _ in range(60)
]

# Main Loop
running = True
animation_time_value = 0.0

while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.VIDEORESIZE:
            new_w = max(500, event.w)
            new_h = max(300, event.h)
            window = pygame.display.set_mode((new_w, new_h), pygame.RESIZABLE)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT:
                if time_shift_speed <= 0:
                    time_shift_speed = last_time_shift_speed
                else:
                    time_shift_speed = min(time_shift_speed + TIME_SPEED_STEP, MAX_TIME_SPEED)

                last_time_shift_speed = time_shift_speed

            elif event.key == pygame.K_LEFT:
                if time_shift_speed <= 0:
                    time_shift_speed = last_time_shift_speed
                else:
                    time_shift_speed = max(time_shift_speed - TIME_SPEED_STEP, MIN_TIME_SPEED)

                last_time_shift_speed = time_shift_speed

            elif event.key == pygame.K_SPACE:
                if time_shift_speed > 0:
                    last_time_shift_speed = time_shift_speed
                    time_shift_speed = 0
                else:
                    time_shift_speed = last_time_shift_speed

    animation_speed_factor = get_animation_speed_factor()
    animation_time_value += dt * animation_speed_factor

    update_clouds(dt, animation_speed_factor)
    update_fountain_particles(animation_speed_factor)

    time_shift = (time_shift + time_shift_speed * dt) % 1.0

    for vehicle in vehicles_right:
        vehicle["x"] += VEHICLE_SPEED * dt * animation_speed_factor

        if vehicle["x"] > SCENE_W + 220:
            leftmost_x = min(other_vehicle["x"] for other_vehicle in vehicles_right)
            vehicle["x"] = leftmost_x - RIGHT_VEHICLE_GAP

    for vehicle in vehicles_left:
        vehicle["x"] -= VEHICLE_SPEED * dt * animation_speed_factor

        if vehicle["x"] < -240:
            rightmost_x = max(other_vehicle["x"] for other_vehicle in vehicles_left)
            vehicle["x"] = rightmost_x + LEFT_VEHICLE_GAP

    draw_static_background(canvas, animation_time_value)

    draw_road(canvas)

    for vehicle in vehicles_left:
        draw_vehicle(canvas, vehicle, "left")

    for vehicle in vehicles_right:
        draw_vehicle(canvas, vehicle, "right")

    draw_park_base_and_paths(canvas)
    draw_park_objects(canvas, animation_time_value)

    draw_time_hud(canvas)

    show_scaled_canvas()

pygame.quit()
sys.exit()
