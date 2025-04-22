import pygame
import random
import psycopg2
import sys

DB_NAME = "snake_game"
DB_USER = "postgres"
DB_PASSWORD = "qwe123QWE"
DB_HOST = "localhost"

def connect_db():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST
    )

def get_or_create_user(username):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = %s", (username,))
    user = cur.fetchone()
    if user:
        user_id = user[0]
    else:
        cur.execute("INSERT INTO users (username) VALUES (%s) RETURNING id", (username,))
        user_id = cur.fetchone()[0]
        conn.commit()

    cur.execute("SELECT score, level FROM user_scores WHERE user_id = %s ORDER BY id DESC LIMIT 1", (user_id,))
    score_data = cur.fetchone()
    if score_data:
        score, level = score_data
    else:
        cur.execute("INSERT INTO user_scores (user_id) VALUES (%s)", (user_id,))
        conn.commit()
        score, level = 0, 1

    cur.close()
    conn.close()
    return user_id, score, level

def save_game(user_id, score, level):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO user_scores (user_id, score, level, saved) VALUES (%s, %s, %s, TRUE)", (user_id, score, level))
    conn.commit()
    cur.close()
    conn.close()

WIDTH, HEIGHT = 600, 400
BLOCK_SIZE = 20
SPEED_BY_LEVEL = {1: 10, 2: 15, 3: 20}

pygame.init()
font = pygame.font.SysFont(None, 35)
screen = pygame.display.set_mode((WIDTH, HEIGHT))

def draw_snake(snake_list):
    for block in snake_list:
        pygame.draw.rect(screen, (0, 255, 0), [block[0], block[1], BLOCK_SIZE, BLOCK_SIZE])

def game_loop(username):
    user_id, saved_score, level = get_or_create_user(username)
    clock = pygame.time.Clock()
    speed = SPEED_BY_LEVEL.get(level, 10)

    snake = [[100, 50]]
    dx, dy = BLOCK_SIZE, 0
    food = [random.randrange(0, WIDTH, BLOCK_SIZE), random.randrange(0, HEIGHT, BLOCK_SIZE)]
    score = saved_score

    running = True
    paused = False

    while running:
        screen.fill((0, 0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and dx == 0:
                    dx, dy = -BLOCK_SIZE, 0
                elif event.key == pygame.K_RIGHT and dx == 0:
                    dx, dy = BLOCK_SIZE, 0
                elif event.key == pygame.K_UP and dy == 0:
                    dx, dy = 0, -BLOCK_SIZE
                elif event.key == pygame.K_DOWN and dy == 0:
                    dx, dy = 0, BLOCK_SIZE
                elif event.key == pygame.K_p:
                    paused = not paused
                    if paused:
                        save_game(user_id, score, level)
                        print("Game paused & saved.")

        if paused:
            continue

        head = [snake[0][0] + dx, snake[0][1] + dy]
        snake.insert(0, head)

        if head == food:
            score += 10
            food = [random.randrange(0, WIDTH, BLOCK_SIZE), random.randrange(0, HEIGHT, BLOCK_SIZE)]
        else:
            snake.pop()

        if (head in snake[1:]) or head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT:
            print("Game over! Final score:", score)
            save_game(user_id, score, level)
            break

        draw_snake(snake)
        pygame.draw.rect(screen, (255, 0, 0), [food[0], food[1], BLOCK_SIZE, BLOCK_SIZE])
        score_text = font.render(f"Score: {score}  Level: {level}", True, (255, 255, 255))
        screen.blit(score_text, [10, 10])
        pygame.display.update()
        clock.tick(speed)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    username = input("username: ")
    game_loop(username)
