
import pygame
import random
import math
from array import array

# Prepare the audio system before starting Pygame
pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

# Initialise sound safely
sound_available = True

try:
    if pygame.mixer.get_init() is None:
        pygame.mixer.init()
except pygame.error:
    sound_available = False

# Window settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 500

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
game_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Pong Game")

# Colours
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (50, 150, 255)
DARK_BLUE = (20, 70, 130)

# Fonts
title_font = pygame.font.Font(None, 100)
button_font = pygame.font.Font(None, 40)
score_font = pygame.font.Font(None, 50)
winner_font = pygame.font.Font(None, 70)
message_font = pygame.font.Font(None, 36)

# Main menu buttons
start_button = pygame.Rect(275, 230, 250, 65)
quit_button = pygame.Rect(275, 320, 250, 65)

# Game mode buttons
two_player_button = pygame.Rect(225, 210, 350, 60)
single_player_button = pygame.Rect(225, 290, 350, 60)
mode_back_button = pygame.Rect(325, 380, 150, 50)

# Difficulty buttons
easy_button = pygame.Rect(275, 175, 250, 55)
medium_button = pygame.Rect(275, 245, 250, 55)
hard_button = pygame.Rect(275, 315, 250, 55)
difficulty_back_button = pygame.Rect(325, 390, 150, 50)

# Pause menu buttons
resume_button = pygame.Rect(275, 190, 250, 55)
main_menu_button = pygame.Rect(275, 265, 250, 55)
pause_quit_button = pygame.Rect(275, 340, 250, 55)

# Game-over buttons
play_again_button = pygame.Rect(275, 215, 250, 55)
game_over_menu_button = pygame.Rect(275, 285, 250, 55)
game_over_quit_button = pygame.Rect(275, 355, 250, 55)

# Game states
game_state = "menu"
game_mode = "two_player"
difficulty = "medium"

paused = False
game_over = False
winner = ""

# Sound settings
sound_enabled = True


# Generate a sound effect using a changing tone
def create_sound(start_frequency, end_frequency, duration, volume=0.4):

    if not sound_available:
        return None

    sample_rate = 44100
    samples = array("h")

    total_samples = int(sample_rate * duration)

    for i in range(total_samples):

        progress = i / total_samples

        # Change the frequency gradually
        frequency = (
            start_frequency
            + (end_frequency - start_frequency) * progress
        )

        # Calculate the sound wave
        wave = math.sin(
            2 * math.pi * frequency * i / sample_rate
        )

        # Fade the sound out smoothly
        envelope = 1 - progress

        sample = int(
            wave * 32767 * volume * envelope
        )

        samples.append(sample)

    return pygame.mixer.Sound(buffer=samples.tobytes())


# Create our four sound effects
wall_sound = create_sound(500, 250, 0.08, 0.3)
paddle_sound = create_sound(750, 350, 0.10, 0.4)
score_sound = create_sound(300, 700, 0.25, 0.5)
victory_sound = create_sound(400, 1000, 0.7, 0.5)


# Play a sound only when sound is enabled
def play_sound(sound):

    if sound_enabled and sound_available and sound is not None:
        sound.play()


# Paddle settings
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
PADDLE_SPEED = 6

player1 = pygame.Rect(30, 200, PADDLE_WIDTH, PADDLE_HEIGHT)
player2 = pygame.Rect(755, 200, PADDLE_WIDTH, PADDLE_HEIGHT)

# Computer difficulty settings
COMPUTER_SPEED = 4
AI_REACTION_DELAY = 300
AI_MISS_RANGE = 40

computer_target_y = SCREEN_HEIGHT // 2
last_ai_update = 0

# Ball settings
BALL_START_SPEED = 5
BALL_SPEED_INCREASE = 1
BALL_MAX_SPEED = 20

ball = pygame.Rect(390, 240, 20, 20)
ball_speed_x = BALL_START_SPEED
ball_speed_y = 5

# Score settings
player1_score = 0
player2_score = 0
WINNING_SCORE = 10

# Game clock
clock = pygame.time.Clock()


# Set the computer's difficulty
def set_difficulty(level):

    global difficulty
    global COMPUTER_SPEED, AI_REACTION_DELAY, AI_MISS_RANGE

    difficulty = level

    if level == "easy":
        COMPUTER_SPEED = 3
        AI_REACTION_DELAY = 500
        AI_MISS_RANGE = 70

    elif level == "medium":
        COMPUTER_SPEED = 4
        AI_REACTION_DELAY = 300
        AI_MISS_RANGE = 40

    elif level == "hard":
        COMPUTER_SPEED = 10
        AI_REACTION_DELAY = 140
        AI_MISS_RANGE = 15


# Reset the match
def reset_game():

    global player1_score, player2_score
    global ball_speed_x, ball_speed_y
    global game_over, winner, paused
    global computer_target_y, last_ai_update

    player1_score = 0
    player2_score = 0

    player1.y = 200
    player2.y = 200

    ball.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    ball_speed_x = BALL_START_SPEED
    ball_speed_y = 5

    computer_target_y = SCREEN_HEIGHT // 2
    last_ai_update = pygame.time.get_ticks()

    game_over = False
    winner = ""
    paused = False


# Draw a button with a hover effect
def draw_button(button, label, mouse_position):

    button_colour = (
        BLUE if button.collidepoint(mouse_position)
        else DARK_BLUE
    )

    pygame.draw.rect(
        game_surface,
        button_colour,
        button,
        border_radius=10
    )

    button_text = button_font.render(label, True, WHITE)

    game_surface.blit(
        button_text,
        button_text.get_rect(center=button.center)
    )


# Convert mouse coordinates from the window to the game area
def get_game_position(position):

    window_width, window_height = screen.get_size()

    scale_factor = min(
        window_width / SCREEN_WIDTH,
        window_height / SCREEN_HEIGHT
    )

    scaled_width = SCREEN_WIDTH * scale_factor
    scaled_height = SCREEN_HEIGHT * scale_factor

    offset_x = (window_width - scaled_width) / 2
    offset_y = (window_height - scaled_height) / 2

    game_x = (position[0] - offset_x) / scale_factor
    game_y = (position[1] - offset_y) / scale_factor

    return (game_x, game_y)


# Main game loop
running = True

while running:

    mouse_position = get_game_position(pygame.mouse.get_pos())

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Update the window when it is resized
        if event.type == pygame.VIDEORESIZE:
            screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)

        # Handle keyboard actions
        if event.type == pygame.KEYDOWN:

            # Toggle sound on or off
            if event.key == pygame.K_m:
                sound_enabled = not sound_enabled

            # Pause or resume during an active match
            if game_state == "playing" and not game_over:

                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    paused = not paused

            # Restart after winning
            if game_over and event.key == pygame.K_r:
                reset_game()

            # Go back from selection screens
            if event.key == pygame.K_ESCAPE:

                if game_state == "mode_select":
                    game_state = "menu"

                elif game_state == "difficulty_select":
                    game_state = "mode_select"

        # Handle mouse clicks
        if event.type == pygame.MOUSEBUTTONDOWN:

            click_position = get_game_position(event.pos)

            # Main menu
            if game_state == "menu":

                if start_button.collidepoint(click_position):
                    game_state = "mode_select"

                elif quit_button.collidepoint(click_position):
                    running = False

            # Game mode selection
            elif game_state == "mode_select":

                if two_player_button.collidepoint(click_position):
                    game_mode = "two_player"
                    reset_game()
                    game_state = "playing"

                elif single_player_button.collidepoint(click_position):
                    game_mode = "single_player"
                    game_state = "difficulty_select"

                elif mode_back_button.collidepoint(click_position):
                    game_state = "menu"

            # Difficulty selection
            elif game_state == "difficulty_select":

                if easy_button.collidepoint(click_position):
                    set_difficulty("easy")
                    reset_game()
                    game_state = "playing"

                elif medium_button.collidepoint(click_position):
                    set_difficulty("medium")
                    reset_game()
                    game_state = "playing"

                elif hard_button.collidepoint(click_position):
                    set_difficulty("hard")
                    reset_game()
                    game_state = "playing"

                elif difficulty_back_button.collidepoint(click_position):
                    game_state = "mode_select"

            # Pause menu
            elif game_state == "playing" and paused:

                if resume_button.collidepoint(click_position):
                    paused = False

                elif main_menu_button.collidepoint(click_position):
                    reset_game()
                    game_state = "menu"

                elif pause_quit_button.collidepoint(click_position):
                    running = False

            # Game-over menu
            elif game_state == "playing" and game_over:

                if play_again_button.collidepoint(click_position):
                    reset_game()

                elif game_over_menu_button.collidepoint(click_position):
                    reset_game()
                    game_state = "menu"

                elif game_over_quit_button.collidepoint(click_position):
                    running = False

    # MAIN MENU SCREEN
    if game_state == "menu":

        game_surface.fill(BLACK)

        title_text = title_font.render("PONG", True, WHITE)
        game_surface.blit(title_text, title_text.get_rect(center=(400, 120)))

        draw_button(start_button, "START GAME", mouse_position)
        draw_button(quit_button, "QUIT GAME", mouse_position)

    # GAME MODE SELECTION SCREEN
    elif game_state == "mode_select":

        game_surface.fill(BLACK)

        title_text = button_font.render(
            "CHOOSE YOUR GAME MODE", True, WHITE
        )

        game_surface.blit(title_text, title_text.get_rect(center=(400, 120)))

        draw_button(two_player_button, "TWO PLAYER", mouse_position)
        draw_button(single_player_button, "SINGLE PLAYER", mouse_position)
        draw_button(mode_back_button, "BACK", mouse_position)

    # DIFFICULTY SELECTION SCREEN
    elif game_state == "difficulty_select":

        game_surface.fill(BLACK)

        title_text = button_font.render(
            "CHOOSE YOUR DIFFICULTY", True, WHITE
        )

        game_surface.blit(title_text, title_text.get_rect(center=(400, 110)))

        draw_button(easy_button, "EASY", mouse_position)
        draw_button(medium_button, "MEDIUM", mouse_position)
        draw_button(hard_button, "HARD", mouse_position)
        draw_button(difficulty_back_button, "BACK", mouse_position)

    # GAME SCREEN
    elif game_state == "playing":

        # Update gameplay only when active
        if not game_over and not paused:

            keys = pygame.key.get_pressed()

            # Player 1 movement
            if keys[pygame.K_w]:
                player1.y -= PADDLE_SPEED

            if keys[pygame.K_s]:
                player1.y += PADDLE_SPEED

            # Player 2 movement in two-player mode
            if game_mode == "two_player":

                if keys[pygame.K_UP]:
                    player2.y -= PADDLE_SPEED

                if keys[pygame.K_DOWN]:
                    player2.y += PADDLE_SPEED

            # Computer movement in single-player mode
            elif game_mode == "single_player":

                current_time = pygame.time.get_ticks()

                # Computer chooses a new target after its reaction delay
                if current_time - last_ai_update >= AI_REACTION_DELAY:

                    random_offset = random.randint(
                        -AI_MISS_RANGE,
                        AI_MISS_RANGE
                    )

                    computer_target_y = ball.centery + random_offset

                    # Keep the target inside the playable area
                    computer_target_y = max(
                        PADDLE_HEIGHT // 2,
                        min(
                            computer_target_y,
                            SCREEN_HEIGHT - PADDLE_HEIGHT // 2
                        )
                    )

                    last_ai_update = current_time

                # Move the computer paddle towards its target
                target_paddle_y = (
                    computer_target_y - PADDLE_HEIGHT // 2
                )

                movement = target_paddle_y - player2.y

                # Stop exactly at the target instead of overshooting
                if abs(movement) <= COMPUTER_SPEED:
                    player2.y = target_paddle_y

                elif movement > 0:
                    player2.y += COMPUTER_SPEED

                else:
                    player2.y -= COMPUTER_SPEED

            # Keep paddles inside the screen
            player1.y = max(
                0,
                min(player1.y, SCREEN_HEIGHT - PADDLE_HEIGHT)
            )

            player2.y = max(
                0,
                min(player2.y, SCREEN_HEIGHT - PADDLE_HEIGHT)
            )

            # Move the ball
            ball.x += ball_speed_x
            ball.y += ball_speed_y

            # Wall collision
            if ball.top <= 0 or ball.bottom >= SCREEN_HEIGHT:
                ball_speed_y *= -1
                play_sound(wall_sound)

            # Player 1 collision
            if ball.colliderect(player1):
                ball.left = player1.right

                if game_mode == "two_player" or difficulty == "hard":
                    ball_speed_x = min(
                        abs(ball_speed_x) + BALL_SPEED_INCREASE,
                        BALL_MAX_SPEED
                    )

                ball_speed_x = abs(ball_speed_x)
                play_sound(paddle_sound)

            # Player 2 collision
            if ball.colliderect(player2):
                ball.right = player2.left

                if game_mode == "two_player" or difficulty == "hard":
                    ball_speed_x = min(
                        abs(ball_speed_x) + BALL_SPEED_INCREASE,
                        BALL_MAX_SPEED
                    )

                ball_speed_x = -abs(ball_speed_x)
                play_sound(paddle_sound)

            # Player 2 scores
            if ball.right < 0:

                player2_score += 1

                ball.center = (400, 250)
                ball_speed_x = -BALL_START_SPEED
                ball_speed_y = 5

                play_sound(score_sound)

            # Player 1 scores
            if ball.left > SCREEN_WIDTH:

                player1_score += 1

                ball.center = (400, 250)
                ball_speed_x = BALL_START_SPEED
                ball_speed_y = 5

                play_sound(score_sound)

            # Check winning condition
            if player1_score >= WINNING_SCORE:

                winner = "Player 1"
                game_over = True
                play_sound(victory_sound)

            elif player2_score >= WINNING_SCORE:

                winner = (
                    "Computer" if game_mode == "single_player"
                    else "Player 2"
                )

                game_over = True
                play_sound(victory_sound)

        # Draw the game
        game_surface.fill(BLACK)

        pygame.draw.line(game_surface, WHITE, (400, 0), (400, 500), 2)

        pygame.draw.rect(game_surface, WHITE, player1)
        pygame.draw.rect(game_surface, WHITE, player2)
        pygame.draw.ellipse(game_surface, WHITE, ball)

        # Draw scores
        player1_text = score_font.render(
            str(player1_score), True, WHITE
        )

        player2_text = score_font.render(
            str(player2_score), True, WHITE
        )

        game_surface.blit(player1_text, (300, 20))
        game_surface.blit(player2_text, (470, 20))

        # Show game mode and difficulty
        if game_mode == "single_player":
            mode_label = f"SINGLE PLAYER - {difficulty.upper()}"
        else:
            mode_label = "TWO PLAYER"

        mode_text = message_font.render(mode_label, True, BLUE)

        game_surface.blit(
            mode_text,
            mode_text.get_rect(center=(400, 480))
        )

        # Show sound status
        sound_label = (
            "SOUND: ON" if sound_enabled else "SOUND: OFF"
        )

        sound_text = pygame.font.Font(None, 28).render(
            sound_label, True, WHITE
        )

        game_surface.blit(sound_text, (650, 20))

        # Pause menu overlay
        if paused:

            overlay = pygame.Surface(
                (SCREEN_WIDTH, SCREEN_HEIGHT)
            )

            overlay.set_alpha(190)
            overlay.fill(BLACK)

            game_surface.blit(overlay, (0, 0))

            pause_title = winner_font.render(
                "PAUSED", True, WHITE
            )

            game_surface.blit(
                pause_title,
                pause_title.get_rect(center=(400, 115))
            )

            draw_button(resume_button, "RESUME GAME", mouse_position)
            draw_button(main_menu_button, "MAIN MENU", mouse_position)
            draw_button(pause_quit_button, "QUIT GAME", mouse_position)

        # Game-over screen
        elif game_over:

            overlay = pygame.Surface(
                (SCREEN_WIDTH, SCREEN_HEIGHT)
            )

            overlay.set_alpha(190)
            overlay.fill(BLACK)

            game_surface.blit(overlay, (0, 0))

            winner_text = winner_font.render(
                f"{winner} Wins!", True, WHITE
            )

            game_surface.blit(
                winner_text,
                winner_text.get_rect(center=(400, 135))
            )

            draw_button(play_again_button, "PLAY AGAIN", mouse_position)
            draw_button(game_over_menu_button, "MAIN MENU", mouse_position)
            draw_button(game_over_quit_button, "QUIT GAME", mouse_position)

            restart_text = message_font.render(
                "Or press R to restart", True, WHITE
            )

            game_surface.blit(
                restart_text,
                restart_text.get_rect(center=(400, 430))
            )

    # Scale the game to fit the resized window.
    window_width, window_height = screen.get_size()

    scale_factor = min(
        window_width / SCREEN_WIDTH,
        window_height / SCREEN_HEIGHT
    )

    scaled_width = max(1, int(SCREEN_WIDTH * scale_factor))
    scaled_height = max(1, int(SCREEN_HEIGHT * scale_factor))

    scaled_surface = pygame.transform.scale(
        game_surface,
        (scaled_width, scaled_height)
    )

    # Keep the original game proportions with black space if needed.
    screen.fill(BLACK)

    screen.blit(
        scaled_surface,
        (
            (window_width - scaled_width) // 2,
            (window_height - scaled_height) // 2
        )
    )

    # Display everything drawn during this frame.
    pygame.display.flip()

    # Keep the game running at a steady 60 frames per second.
    clock.tick(60)

# Close Pygame
pygame.quit()
