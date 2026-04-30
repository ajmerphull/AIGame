import pygame
import random
import pymongo


# Connect to MongoDB
def connect_to_mongo():
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    db = client["ai_game"]
    return db


# Load configuration from MongoDB
def load_config(db):
    config = db["game_config"].find_one()
    if config:
        return config
    else:
        default_config = {"grid_size": 5}
        db["game_config"].insert_one(default_config)
        return default_config


# Save configuration to MongoDB
def save_config(db, config):
    db["game_config"].update_one({}, {"$set": config}, upsert=True)


# Initialize Pygame
def initialize_pygame(grid_size):
    pygame.init()
    cell_size = 100
    screen_size = grid_size * cell_size
    screen = pygame.display.set_mode((screen_size, screen_size))
    pygame.display.set_caption("AI Learning Game")
    return screen, cell_size


# Draw grid
def draw_grid(screen, grid_size, cell_size):
    screen.fill((255, 255, 255))
    for x in range(0, grid_size * cell_size, cell_size):
        for y in range(0, grid_size * cell_size, cell_size):
            rect = pygame.Rect(x, y, cell_size, cell_size)
            pygame.draw.rect(screen, (200, 200, 200), rect, 1)


# Place objects randomly
def place_objects(grid_size):
    positions = set()
    while len(positions) < 3:
        x, y = random.randint(0, grid_size - 1), random.randint(0, grid_size - 1)
        positions.add((x, y))
    return list(positions)


# Draw objects
def draw_objects(screen, cell_size, positions):
    colors = [(0, 0, 255), (255, 0, 0), (0, 255, 0)]  # Robot, Red, Green
    for i, (x, y) in enumerate(positions):
        rect = pygame.Rect(x * cell_size, y * cell_size, cell_size, cell_size)
        pygame.draw.rect(screen, colors[i], rect)


# Main function
def main():
    # MongoDB setup
    db = connect_to_mongo()
    config = load_config(db)
    grid_size = config["grid_size"]

    # Pygame setup
    screen, cell_size = initialize_pygame(grid_size)

    # Object placement
    positions = place_objects(grid_size)

    # Main game loop
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    grid_size = min(100, grid_size + 1)
                elif event.key == pygame.K_DOWN:
                    grid_size = max(3, grid_size - 1)
                save_config(db, {"grid_size": grid_size})
                positions = place_objects(grid_size)
                screen, cell_size = initialize_pygame(grid_size)

        # Draw grid and objects
        draw_grid(screen, grid_size, cell_size)
        draw_objects(screen, cell_size, positions)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
