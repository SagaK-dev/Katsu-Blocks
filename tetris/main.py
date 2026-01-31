import pygame
from settings import *
from tetromino import Tetromino, BagGenerator
from board import Board

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tetris")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 20)

board = Board()
bag = BagGenerator()

def new_tetromino():
    return Tetromino(bag.next_piece_type())

current = new_tetromino()
hold_piece = None
can_hold = True
next_queue = [new_tetromino() for _ in range(5)]

fall_time = 0
level = 1
score = 0
lines_cleared_total = 0
running = True
paused = False
down_pressed = False

def fall_delay():
    return max(100, 800 - (level - 1) * 60)

def draw_grid():
    for y in range(ROWS):
        for x in range(COLS):
            rect = (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, GRAY, rect, 1)

def draw_board():
    for y in range(ROWS):
        for x in range(COLS):
            color = board.grid[y][x]
            if color:
                pygame.draw.rect(
                    screen, color,
                    (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE)
                )

def draw_tetromino(t, ghost=False):
    color = COLORS['GHOST'] if ghost else t.color
    for y, row in enumerate(t.shape):
        for x, cell in enumerate(row):
            if cell:
                rx = (t.x + x) * CELL_SIZE
                ry = (t.y + y) * CELL_SIZE
                pygame.draw.rect(screen, color, (rx, ry, CELL_SIZE, CELL_SIZE))

def draw_next():
    x0 = COLS * CELL_SIZE + 20
    y0 = 20
    label = font.render("NEXT", True, WHITE)
    screen.blit(label, (x0, y0))
    y = y0 + 30
    for i, t in enumerate(next_queue[:4]):
        for yy, row in enumerate(t.shape):
            for xx, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(
                        screen, t.color,
                        (x0 + xx*15, y + yy*15, 15, 15)
                    )
        y += 60

def draw_hold():
    x0 = COLS * CELL_SIZE + 20
    y0 = 300
    label = font.render("HOLD", True, WHITE)
    screen.blit(label, (x0, y0))
    if hold_piece:
        for yy, row in enumerate(hold_piece.shape):
            for xx, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(
                        screen, hold_piece.color,
                        (x0 + xx*15, y0 + 30 + yy*15, 15, 15)
                    )

def draw_info():
    x0 = COLS * CELL_SIZE + 20
    y0 = 450
    texts = [
        f"Score: {score}",
        f"Level: {level}",
        f"Lines: {lines_cleared_total}",
        "[P] Pause",
        "[Space] Hard drop",
        "[C] Hold",
    ]
    for i, t in enumerate(texts):
        surf = font.render(t, True, WHITE)
        screen.blit(surf, (x0, y0 + i*24))

def hard_drop():
    global score
    dist = 0
    while board.valid(current, dy=1):
        current.y += 1
        dist += 1
    score += dist * 2

def spawn_next():
    global current, next_queue, can_hold
    current = next_queue.pop(0)
    next_queue.append(new_tetromino())
    can_hold = True

def hold():
    global current, hold_piece, can_hold
    if not can_hold:
        return
    if hold_piece is None:
        hold_piece = Tetromino(current.type)
        spawn_next()
    else:
        hold_piece.type, current.type = current.type, hold_piece.type
        hold_piece = Tetromino(hold_piece.type)
        current = Tetromino(current.type)
    can_hold = False

while running:
    dt = clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                paused = not paused
            if paused:
                continue
            if event.key == pygame.K_LEFT and board.valid(current, dx=-1):
                current.x -= 1
            elif event.key == pygame.K_RIGHT and board.valid(current, dx=1):
                current.x += 1
            elif event.key == pygame.K_DOWN:
                down_pressed = True
            elif event.key == pygame.K_UP:
                # 簡易回転（SRS 風の壁蹴り）
                new_shape = [list(row) for row in zip(*current.shape[::-1])]
                kicked = False
                for dx in [0, -1, 1, -2, 2]:
                    if board.valid(current, dx=dx, dy=0, test_shape=new_shape):
                        current.shape = new_shape
                        current.x += dx
                        kicked = True
                        break
            elif event.key == pygame.K_SPACE:
                if not paused:
                    hard_drop()
                    board.lock(current)
                    cleared = board.clear_lines()
                    if cleared:
                        lines_cleared_total += cleared
                        base = {1: 100, 2: 300, 3: 500, 4: 800}.get(cleared, 0)
                        score += base * level
                        level = 1 + lines_cleared_total // 10
                    if board.is_game_over():
                        running = False
                    else:
                        spawn_next()
            elif event.key == pygame.K_c:
                hold()

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_DOWN:
                down_pressed = False

    if paused:
        screen.fill(BLACK)
        txt = font.render("PAUSED", True, WHITE)
        screen.blit(txt, (WIDTH//2 - 40, HEIGHT//2))
        pygame.display.flip()
        continue

    fall_time += dt
    speed = fall_delay()
    if down_pressed:
        speed //= 5

    if fall_time > speed:
        if board.valid(current, dy=1):
            current.y += 1
        else:
            board.lock(current)
            cleared = board.clear_lines()
            if cleared:
                lines_cleared_total += cleared
                base = {1: 100, 2: 300, 3: 500, 4: 800}.get(cleared, 0)
                score += base * level
                level = 1 + lines_cleared_total // 10
            if board.is_game_over():
                running = False
            else:
                spawn_next()
        fall_time = 0

    screen.fill(BLACK)
    draw_grid()
    draw_board()

    # ゴースト
    ghost_y = board.ghost_y(current)
    ghost = Tetromino(current.type)
    ghost.shape = [row[:] for row in current.shape]
    ghost.x = current.x
    ghost.y = ghost_y
    draw_tetromino(ghost, ghost=True)

    draw_tetromino(current)
    draw_next()
    draw_hold()
    draw_info()

    pygame.display.flip()

pygame.quit()
