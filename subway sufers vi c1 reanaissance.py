import pygame
import random
import os

# Initialize Pygame
pygame.init()
pygame.display.set_caption("Subway Surfers - Python Starter (Clone)")

# Screen dimensions
WIDTH, HEIGHT = 800, 450
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
CLOCK = pygame.time.Clock()
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
GROUND_GREEN = (34, 139, 34)
GREY = (70, 70, 70)

# Player properties
PLAYER_WIDTH, PLAYER_HEIGHT = 40, 60
PLAYER_START_X = 100
GROUND_Y = HEIGHT - 60  # ground level

# Obstacle properties
OBSTACLE_MIN_GAP = 180  # minimum horizontal gap between obstacles
OBSTACLE_MAX_GAP = 320

# Scenery / background layers (parallax)
# For a quick starter, we'll generate simple colored strips to simulate depth.
def create_layer_surface(color, height_fraction, speed_factor):
    layer_height = int(HEIGHT * height_fraction)
    surf = pygame.Surface((WIDTH * 2, layer_height))
    surf.fill(color)
    return surf, layer_height, speed_factor

# Simple layer assets (we'll reuse colored rectangles to keep it lightweight)
layer1, layer1_h, layer1_speed = create_layer_surface((180, 220, 255), 0.5, 0.6)  # far sky glow
layer2, layer2_h, layer2_speed = create_layer_surface((100, 100, 200), 0.25, 0.9)  # distant mountains
layer3, layer3_h, layer3_speed = create_layer_surface((60, 180, 60), 0.15, 1.0)  # ground detail

# Ground surface
GROUND_RECT = pygame.Rect(0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y)

# Player class
class Player:
    def __init__(self):
        self.rect = pygame.Rect(PLAYER_START_X, GROUND_Y - PLAYER_HEIGHT, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.color = (255, 215, 0)  # amber
        self.vel_y = 0
        self.jump_strength = 14
        self.gravity = 0.8
        self.on_ground = True

        self.move_left = False
        self.move_right = False

    def handle_input(self, keys):
        self.move_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        self.move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vel_y = -self.jump_strength
            self.on_ground = False

    def update(self):
        # Horizontal movement (limited to screen width)
        if self.move_left and not self.move_right:
            self.rect.x -= 5
        if self.move_right and not self.move_left:
            self.rect.x += 5

        self.rect.x = max(0, min(self.rect.x, WIDTH - self.rect.width))

        # Gravity / vertical movement
        self.vel_y += self.gravity
        self.rect.y += int(self.vel_y)

        # Ground collision
        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.vel_y = 0
            self.on_ground = True

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=6)

# Obstacle class
class Obstacle:
    def __init__(self, x):
        self.width = random.randint(20, 40)
        self.height = random.randint(40, 90)
        self.rect = pygame.Rect(x, GROUND_Y - self.height, self.width, self.height)
        self.color = (200, 0, 0)

    def update(self, speed):
        self.rect.x -= speed

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=6)

    def off_screen(self):
        return self.rect.right < 0

# Power-up (optional, simple placeholder)
class Coin:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 12, 12)
        self.color = (255, 223, 0)

    def update(self, speed):
        self.rect.x -= speed

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)

    def off_screen(self):
        return self.rect.right < 0

def draw_parallax_layers(offsets, speeds, layers, layer_heights):
    # layers is a list of tuples (surface, height, speed_factor)
    for i, (surf, h, speed) in enumerate(layers):
        ox = offsets[i] % surf.get_width()
        # draw two copies for seamless scrolling
        y = HEIGHT - h
        SCREEN.blit(surf, (-ox, y))
        SCREEN.blit(surf, (-ox + surf.get_width(), y))

def main():
    # Create game objects
    player = Player()
    obstacles = []
    coins = []

    # Scoring
    score = 0
    high_score = 0
    font = pygame.font.SysFont(None, 28)

    # Obstacle spawn control
    next_obstacle_x = WIDTH + 200
    obstacle_gap = random.randint(OBSTACLE_MIN_GAP, OBSTACLE_MAX_GAP)

    # Background speed (parallax)
    layer_offsets = [0, 0, 0]  # for three layers

    # Game state
    running = True
    game_over = False

    while running:
        CLOCK.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()
        if not game_over:
            player.handle_input(keys)

            # Update player
            player.update()

            # Move background layers for parallax effect
            base_speed = 6  # base scroll speed
            layer_offsets[0] += int(base_speed * 0.3)
            layer_offsets[1] += int(base_speed * 0.6)
            layer_offsets[2] += int(base_speed * 1.0)

            # Spawn obstacles
            if not obstacles:
                obstacles.append(Obstacle(WIDTH + 50))
                obstacle_gap = random.randint(OBSTACLE_MIN_GAP, OBSTACLE_MAX_GAP)
                next_obstacle_x = WIDTH + obstacle_gap
            else:
                # If last obstacle is far enough, spawn next
                last = obstacles[-1]
                if last.rect.x < WIDTH - obstacle_gap:
                    obstacles.append(Obstacle(WIDTH + 50))
                    obstacle_gap = random.randint(OBSTACLE_MIN_GAP, OBSTACLE_MAX_GAP)

            # Update obstacles
            speed = base_speed
            for obs in obstacles:
                obs.update(speed)
            obstacles = [o for o in obstacles if not o.off_screen()]

            # Update coins (optional, simple placement)
            if random.random() < 0.01 and len(coins) < 5:
                coin_y = random.randint(GROUND_Y - 150, GROUND_Y - 20)
                coins.append(Coin(WIDTH + 20, coin_y))

            for c in coins:
                c.update(speed)
            coins = [c for c in coins if not c.off_screen()]

            # Collision detection
            for obs in obstacles:
                if player.rect.colliderect(obs.rect):
                    game_over = True
                    break

            for c in coins:
                if player.rect.colliderect(c.rect):
                    score += 5  # collect coin bonus
                    coins.remove(c)

            # Score increases with time
            score += 0.1
        else:
            # On game over, press r to restart
            if keys[pygame.K_r]:
                # Reset game state
                player = Player()
                obstacles = []
                coins = []
                score = 0
                game_over = False

        # Drawing
        SCREEN.fill(SKY_BLUE)

        # Draw parallax layers
        # Using solid color layers as a simple backdrop
        # We implement a simple scrolling ground for parallax feel
        # Draw layers
        # Layer 1: far sky glow (simple gradient-like strip)
        SCREEN.fill((135, 206, 235))
        # Layer 2: distant mountains (as a dark strip)
        pygame.draw.rect(SCREEN, (100, 100, 150), (0, HEIGHT - 260, WIDTH, 120))
        # Layer 3: ground detail
        pygame.draw.rect(SCREEN, (50, 180, 50), (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))

        # Draw obstacles and coins before player for layering
        for obs in obstacles:
            obs.draw(SCREEN)
        for c in coins:
            c.draw(SCREEN)

        # Draw player
        player.draw(SCREEN)

        # HUD: score
        score_surf = font.render(f"Score: {int(score)}", True, WHITE)
        SCREEN.blit(score_surf, (10, 10))
        if int(score) > int(high_score):
            high_score = score
        hs_surf = font.render(f"High Score: {int(high_score)}", True, WHITE)
        SCREEN.blit(hs_surf, (WIDTH - 180, 10))

        if game_over:
            go_surf = font.render("Game Over! Press R to restart", True, (255, 0, 0))
            SCREEN.blit(go_surf, (WIDTH // 2 - go_surf.get_width() // 2, HEIGHT // 2 - 20))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    # Ensure the script runs in a clean environment
    try:
        main()
    except Exception as e:
        print("An error occurred:", e)
        pygame.quit()
