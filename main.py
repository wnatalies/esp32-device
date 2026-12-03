
import pygame
import math

pygame.init()

# -------------------------
# SCREEN
# -------------------------

WIDTH = 480
HEIGHT = 640

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Handheld")

clock = pygame.time.Clock()

# -------------------------
# COLORS AND FONTS
# -------------------------

BLACK = (5, 5, 8)
WHITE = (245, 245, 245)
GRAY = (130, 130, 140)

welcome_font = pygame.font.Font(None, 40)
title_font = pygame.font.Font(None, 34)
app_font = pygame.font.Font(None, 23)
small_font = pygame.font.Font(None, 20)

# -------------------------
# APPS
# -------------------------

apps = ["PET", "ARCADE", "SPOTIFY", "VIDEOS", "TIMER"]

initials = {
    "PET": "P",
    "ARCADE": "A",
    "SPOTIFY": "S",
    "VIDEOS": "V",
    "TIMER": "T"
}

# -------------------------
# SCREEN STATES
# -------------------------

state = "welcome"
selected_app = None

rotation = 0
elapsed_time = 0

# Simulated battery level
battery_level = 100

# -------------------------
# BUTTON AREAS
# -------------------------

back_button = pygame.Rect(12, 12, 48, 48)
power_button = back_button

# -------------------------
# ANIMATIONS
# -------------------------

ripples = []


def get_hue_color(time):
    """Generate a smoothly changing rainbow color."""
    color = pygame.Color(0)
    hue = (time * 45) % 360
    color.hsva = (hue, 75, 100, 100)
    return color


def add_ripple(position):
    ripples.append({
        "position": position,
        "radius": 0,
        "alpha": 180
    })


def draw_ripples(dt, accent):

    for ripple in ripples[:]:

        ripple["radius"] += 190 * dt
        ripple["alpha"] -= 280 * dt

        if ripple["alpha"] <= 0:
            ripples.remove(ripple)
            continue

        ripple_surface = pygame.Surface(
            (WIDTH, HEIGHT), pygame.SRCALPHA
        )

        pygame.draw.circle(
            ripple_surface,
            (accent.r, accent.g, accent.b, int(ripple["alpha"])),
            ripple["position"],
            int(ripple["radius"]),
            width=2
        )

        screen.blit(ripple_surface, (0, 0))


# -------------------------
# TOP STATUS BAR
# -------------------------

def draw_status_bar(accent):

    battery_x = 405
    battery_y = 24

    # Battery outline
    pygame.draw.rect(
        screen, GRAY,
        (battery_x, battery_y, 26, 13),
        width=1,
        border_radius=3
    )

    # Battery tip
    pygame.draw.rect(
        screen, GRAY,
        (battery_x + 26, battery_y + 4, 3, 5)
    )

    # Battery fill
    fill_width = int(22 * battery_level / 100)

    if fill_width > 0:
        pygame.draw.rect(
            screen, accent,
            (battery_x + 2, battery_y + 2, fill_width, 9),
            border_radius=2
        )

    battery_text = small_font.render(
        f"{battery_level}%", True, GRAY
    )

    screen.blit(battery_text, (365, 24))


# -------------------------
# BACK BUTTON
# -------------------------

def draw_back_button(accent):

    pygame.draw.circle(
        screen, (24, 24, 34),
        back_button.center, 20
    )

    pygame.draw.circle(
        screen, accent,
        back_button.center, 20, width=1
    )

    # Arrow
    x, y = back_button.center

    pygame.draw.lines(
        screen, WHITE, False,
        [
            (x + 6, y - 9),
            (x - 4, y),
            (x + 6, y + 9)
        ],
        2
    )

    pygame.draw.line(
        screen, WHITE,
        (x - 4, y), (x + 10, y), 2
    )


# -------------------------
# POWER BUTTON
# -------------------------

def draw_power_button(accent):

    pygame.draw.circle(
        screen, (24, 24, 34),
        power_button.center, 20
    )

    pygame.draw.circle(
        screen, accent,
        power_button.center, 20, width=2
    )

    # Simple circle symbol
    pygame.draw.circle(
        screen, WHITE,
        power_button.center, 8, width=2
    )

# -------------------------
# MAIN LOOP
# -------------------------

running = True

while running:

    dt = clock.tick(60) / 1000
    elapsed_time += dt

    accent = get_hue_color(elapsed_time)

    # ---------------------
    # EVENTS
    # ---------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:

            mouse_position = event.pos

            # Wake from simulated power-off
            if state == "off":
                state = "welcome"
                continue

            # Power button
            if state == "welcome" and power_button.collidepoint(mouse_position):
                state = "off"
                selected_app = None
                continue

            if state == "menu" and back_button.collidepoint(mouse_position):
                state = "welcome"
                selected_app = None
                continue

            # Back button
            if state == "menu" and back_button.collidepoint(mouse_position):
                state = "welcome"
                selected_app = None
                continue

            # Welcome screen
            if state == "welcome":
                add_ripple(mouse_position)
                state = "transition"
                transition_timer = 0

            # App menu
            elif state == "menu":

                center_x = WIDTH // 2
                center_y = HEIGHT // 2 + 30
                orbit_radius = 135

                for i, app in enumerate(apps):

                    angle = (
                        -math.pi / 2
                        + (2 * math.pi * i / len(apps))
                        + rotation
                    )

                    x = center_x + math.cos(angle) * orbit_radius
                    y = center_y + math.sin(angle) * orbit_radius

                    distance = math.hypot(
                        mouse_position[0] - x,
                        mouse_position[1] - y
                    )

                    if distance < 48:
                        selected_app = app
                        add_ripple((int(x), int(y)))
                        break

    # ---------------------
    # BACKGROUND
    # ---------------------

    screen.fill(BLACK)

    # ---------------------
    # POWERED OFF
    # ---------------------

    if state == "off":

        off_text = small_font.render(
            "powered off - tap to wake",
            True, GRAY
        )

        off_rect = off_text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2)
        )

        screen.blit(off_text, off_rect)

    # ---------------------
    # WELCOME SCREEN
    # ---------------------

    elif state == "welcome":

        text = welcome_font.render(
            "welcome back :)", True, WHITE
        )

        text_rect = text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2)
        )

        screen.blit(text, text_rect)

        draw_status_bar(accent)
        draw_power_button(accent)

    # ---------------------
    # TRANSITION
    # ---------------------

    elif state == "transition":

        text = welcome_font.render(
            "welcome back :)", True, WHITE
        )

        text_rect = text.get_rect(
            center=(WIDTH // 2, HEIGHT // 2)
        )

        screen.blit(text, text_rect)

        draw_status_bar(accent)
        draw_power_button(accent)

        transition_timer += dt

        if transition_timer >= 0.45:
            state = "menu"

    # ---------------------
    # APP MENU
    # ---------------------

    elif state == "menu":

        rotation += 0.22 * dt

        # Top controls
        draw_back_button(accent)
        draw_power_button(accent)
        draw_status_bar(accent)

        # Menu title
        title = title_font.render(
            "YOUR APPS", True, WHITE
        )

        title_rect = title.get_rect(
            center=(WIDTH // 2, 105)
        )

        screen.blit(title, title_rect)

        # Circular arrangement
        center_x = WIDTH // 2
        center_y = HEIGHT // 2 + 30
        orbit_radius = 135

        # Orbit ring
        pygame.draw.circle(
            screen,
            (28, 28, 38),
            (center_x, center_y),
            orbit_radius,
            width=1
        )

        for i, app in enumerate(apps):

            angle = (
                -math.pi / 2
                + (2 * math.pi * i / len(apps))
                + rotation
            )

            x = int(center_x + math.cos(angle) * orbit_radius)
            y = int(center_y + math.sin(angle) * orbit_radius)

            is_selected = selected_app == app

            icon_color = (
                (40, 32, 55) if is_selected
                else (24, 24, 34)
            )

            # Icon background
            pygame.draw.circle(
                screen, icon_color, (x, y), 43
            )

            # Hue-shifting outline
            pygame.draw.circle(
                screen, accent, (x, y), 43, width=2
            )

            # Icon letter
            symbol = title_font.render(
                initials[app], True, WHITE
            )

            symbol_rect = symbol.get_rect(
                center=(x, y)
            )

            screen.blit(symbol, symbol_rect)

            # App name
            label = app_font.render(
                app, True, WHITE
            )

            label_rect = label.get_rect(
                center=(x, y + 58)
            )

            screen.blit(label, label_rect)

        # Selected app feedback
        if selected_app:

            selected_text = small_font.render(
                selected_app + " selected",
                True, accent
            )

            selected_rect = selected_text.get_rect(
                center=(WIDTH // 2, 590)
            )

            screen.blit(selected_text, selected_rect)

    # ---------------------
    # RIPPLE ANIMATIONS
    # ---------------------

    draw_ripples(dt, accent)

    pygame.display.flip()

pygame.quit()
