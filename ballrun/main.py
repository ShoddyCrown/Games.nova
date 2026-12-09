
import pygame
import random
import asyncio

pygame.init()

# SCREEN
width = 800
height = 400
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Ball Run")

clock = pygame.time.Clock()

# COLORS
WHITE = (255, 255, 255)
BLACK = (25, 25, 35)
RED = (220, 70, 70)
GRAY = (120, 120, 120)
BLUE = (80, 160, 255)

# PLAYER
ball_x = 120
ball_y = 300
ball_radius = 20

velocity_y = 0
gravity = 0.8
jump_power = -14
on_ground = True

# GROUND
ground_y = 330

# OBSTACLES
obstacles = []
obstacle_timer = 0
next_obstacle_time = 100
obstacle_speed = 6

# SCORE
score = 0
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 65)

game_over = False


async def main():
    global ball_x, ball_y, velocity_y, on_ground
    global obstacles, obstacle_timer, next_obstacle_time
    global score, game_over

    running = True

    while running:
        clock.tick(60)

        # EVENTS
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                # JUMP
                if event.key == pygame.K_SPACE and on_ground and not game_over:
                    velocity_y = jump_power
                    on_ground = False

                # RESTART
                if event.key == pygame.K_r and game_over:
                    ball_x = 120
                    ball_y = ground_y - ball_radius
                    velocity_y = 0
                    on_ground = True

                    obstacles = []
                    obstacle_timer = 0
                    next_obstacle_time = 100

                    score = 0
                    game_over = False

        keys = pygame.key.get_pressed()

        if not game_over:

            # MOVE LEFT AND RIGHT
            if keys[pygame.K_LEFT]:
                ball_x -= 5

            if keys[pygame.K_RIGHT]:
                ball_x += 5

            ball_x = max(ball_radius, min(width - ball_radius, ball_x))

            # GRAVITY
            velocity_y += gravity
            ball_y += velocity_y

            # GROUND COLLISION
            if ball_y >= ground_y - ball_radius:
                ball_y = ground_y - ball_radius
                velocity_y = 0
                on_ground = True

            # CREATE STONES
            obstacle_timer += 1

            if obstacle_timer > next_obstacle_time:
                obstacle_x = width
                obstacle_size = random.randint(35, 60)

                obstacles.append([obstacle_x, obstacle_size, False])

                obstacle_timer = 0
                next_obstacle_time = random.randint(90, 160)

            # MOVE STONES
            for obstacle in obstacles:
                obstacle[0] -= obstacle_speed

                # SCORE
                if obstacle[0] + obstacle[1] < ball_x:
                    if not obstacle[2]:
                        score += 1
                        obstacle[2] = True

                # COLLISION
                stone_rect = pygame.Rect(
                    obstacle[0],
                    ground_y - obstacle[1],
                    obstacle[1],
                    obstacle[1]
                )

                ball_rect = pygame.Rect(
                    ball_x - ball_radius,
                    ball_y - ball_radius,
                    ball_radius * 2,
                    ball_radius * 2
                )

                if ball_rect.colliderect(stone_rect):
                    game_over = True

            # REMOVE OLD STONES
            obstacles = [
                obstacle for obstacle in obstacles
                if obstacle[0] + obstacle[1] > 0
            ]

        # DRAW BACKGROUND
        screen.fill((255, 130, 65))

        # SUN
        pygame.draw.circle(
            screen,
            (255, 220, 130),
            (650, 110),
            55
        )

        # MOUNTAINS
        pygame.draw.polygon(
            screen,
            (120, 65, 75),
            [
                (0, 280),
                (130, 190),
                (250, 280),
                (420, 170),
                (600, 280),
                (800, 190),
                (800, ground_y),
                (0, ground_y)
            ]
        )

        # TREES
        for x in [60, 190, 350, 520, 740]:

            pygame.draw.rect(
                screen,
                (45, 35, 45),
                (x, 240, 12, 70)
            )

            pygame.draw.polygon(
                screen,
                (45, 35, 45),
                [
                    (x - 25, 260),
                    (x + 6, 185),
                    (x + 37, 260)
                ]
            )

            pygame.draw.polygon(
                screen,
                (45, 35, 45),
                [
                    (x - 20, 230),
                    (x + 6, 165),
                    (x + 32, 230)
                ]
            )

        # GROUND
        pygame.draw.rect(
            screen,
            (45, 35, 45),
            (0, ground_y, width, height - ground_y)
        )

        # DRAW BALL
        pygame.draw.circle(
            screen,
            BLUE,
            (int(ball_x), int(ball_y)),
            ball_radius
        )

        # DRAW STONES
        for obstacle in obstacles:
            x = obstacle[0]
            size = obstacle[1]

            pygame.draw.polygon(
                screen,
                GRAY,
                [
                    (x, ground_y),
                    (x + size // 2, ground_y - size),
                    (x + size, ground_y)
                ]
            )

        # SCORE
        score_text = font.render(
            f"Score: {score}", True, BLACK
        )
        screen.blit(score_text, (20, 20))

        # GAME OVER
        if game_over:
            text = big_font.render(
                "GAME OVER", True, RED
            )

            restart = font.render(
                "Press R to restart", True, BLACK
            )

            screen.blit(text, (260, 140))
            screen.blit(restart, (300, 210))

        pygame.display.flip()

        await asyncio.sleep(0)


asyncio.run(main())
