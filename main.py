import cv2
import numpy as np
import pygame
import sys
import os

# --- Constants ---
MAZE_IMAGE = "maze.png"
CELL_SIZE = 5  # Pixels per grid cell
BOT_COLOR = (0, 0, 255)
START_COLOR = (0, 255, 0)
END_COLOR = (255, 0, 0)
FPS = 30

# Bot
BOT_SIZE = CELL_SIZE
start_pos = [10, 490]  # x, y
end_pos = (490, 10)

# --- Functions ---

def load_maze(image_path):
    if not os.path.exists(image_path):
        print(f"Error: '{image_path}' not found!")
        sys.exit(1)

    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    h, w = img.shape
    img = cv2.resize(img, ((w // CELL_SIZE) * CELL_SIZE, (h // CELL_SIZE) * CELL_SIZE))  # enforce divisible
    return img

def create_grid(maze_img):
    """Create grid: 0 = free space, 1 = wall"""
    return np.where(maze_img < 128, 1, 0)  # threshold

def is_valid_move(x, y, grid):
    h, w = grid.shape
    px, py = x // CELL_SIZE, y // CELL_SIZE
    bot_w, bot_h = BOT_SIZE // CELL_SIZE, BOT_SIZE // CELL_SIZE

    for i in range(bot_w + 1):
        for j in range(bot_h + 1):
            xi, yj = px + i, py + j
            if xi < 0 or yj < 0 or xi >= w or yj >= h:
                return False
            if grid[yj][xi] == 1:
                return False
    return True

def draw_bot(surface, pos):
    pygame.draw.rect(surface, BOT_COLOR, (*pos, BOT_SIZE, BOT_SIZE))

def move_bot(keys, pos, grid):
    dx, dy = 0, 0
    speed = CELL_SIZE

    if keys[pygame.K_LEFT]:
        dx = -speed
    elif keys[pygame.K_RIGHT]:
        dx = speed
    elif keys[pygame.K_UP]:
        dy = -speed
    elif keys[pygame.K_DOWN]:
        dy = speed

    new_x, new_y = pos[0] + dx, pos[1] + dy
    if is_valid_move(new_x, new_y, grid):
        pos[0], pos[1] = new_x, new_y

def main():
    # Load and process maze
    maze_img = load_maze(MAZE_IMAGE)
    grid = create_grid(maze_img)
    height, width = maze_img.shape
    window_size = (width, height)

    # Init Pygame
    pygame.init()
    screen = pygame.display.set_mode(window_size)
    pygame.display.set_caption("Maze Bot Simulator")

    # Convert maze to RGB for Pygame
    maze_rgb = cv2.cvtColor(maze_img, cv2.COLOR_GRAY2RGB)
    maze_surface = pygame.surfarray.make_surface(np.transpose(maze_rgb, (1, 0, 2)))

    clock = pygame.time.Clock()
    running = True

    while running:
        screen.blit(maze_surface, (0, 0))

        pygame.draw.circle(screen, START_COLOR, start_pos, 5)
        pygame.draw.circle(screen, END_COLOR, end_pos, 5)
        draw_bot(screen, start_pos)

        keys = pygame.key.get_pressed()
        move_bot(keys, start_pos, grid)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

# --- Entry Point ---
if __name__ == "__main__":
    main()
