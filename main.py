# ファイル名: matoate_62/main.py
import pygame
import random
import sys
import math

WIDTH, HEIGHT = 640, 480
FPS = 60
GAME_TIME = 30  # 秒

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Target Shooting 62")
clock = pygame.time.Clock()
font_small = pygame.font.SysFont("meiryo", 20)
font_big = pygame.font.SysFont("meiryo", 36)

PASTEL_COLORS = [
    ((255, 255, 255), (210, 235, 255), (255, 200, 215)),
    ((255, 255, 255), (230, 210, 255), (255, 240, 205)),
    ((255, 255, 255), (220, 245, 220), (255, 210, 220)),
]


class Target:
    def __init__(self):
        self.outer_r = 30
        self.mid_r = 20
        self.inner_r = 10
        self.spawn_time = 0
        self.lifetime = 1600
        self.colors = random.choice(PASTEL_COLORS)
        self.respawn(0)

    def respawn(self, now_ms):
        margin = 40
        self.x = random.randint(margin, WIDTH - margin)
        self.y = random.randint(margin, HEIGHT - margin)
        self.colors = random.choice(PASTEL_COLORS)
        self.spawn_time = now_ms
        self.lifetime = 1600  # 初期値はゆっくりめ

    def draw(self, surface):
        c_outer, c_mid, c_inner = self.colors
        pygame.draw.circle(surface, c_outer, (self.x, self.y), self.outer_r)
        pygame.draw.circle(surface, c_mid, (self.x, self.y), self.mid_r)
        pygame.draw.circle(surface, c_inner, (self.x, self.y), self.inner_r)
        pygame.draw.circle(surface, (80, 80, 80), (self.x, self.y), 3)

    def check_hit(self, mx, my):
        dist = math.hypot(mx - self.x, my - self.y)
        if dist <= self.inner_r:
            return 10
        elif dist <= self.mid_r:
            return 5
        elif dist <= self.outer_r:
            return 2
        else:
            return 0

    def should_despawn(self, now_ms):
        return (now_ms - self.spawn_time) >= self.lifetime


def draw_background(surface):
    for i in range(HEIGHT):
        c = 215 - int(80 * (i / HEIGHT))
        surface.fill((c, 240, 255), rect=pygame.Rect(0, i, WIDTH, 1))


def main():
    targets = []
    score = 0
    hit_count = 0
    start_ticks = pygame.time.get_ticks()
    game_over = False

    while True:
        dt = clock.tick(FPS)
        now_ms = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if not game_over:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    for t in targets:
                        got = t.check_hit(mx, my)
                        if got > 0:
                            score += got
                            hit_count += 1
                            t.respawn(now_ms)
                            break
            else:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    return main()

        if not game_over:
            elapsed_sec = (now_ms - start_ticks) / 1000
            remain = max(0, GAME_TIME - elapsed_sec)
            if remain <= 0:
                remain = 0
                game_over = True
        else:
            remain = 0

        progress = 1.0 - (remain / GAME_TIME) if GAME_TIME > 0 else 1.0
        desired_count = 2 + int(progress * 4)  # 2～6個
        while len(targets) < desired_count:
            t = Target()
            t.respawn(now_ms)
            targets.append(t)
        if len(targets) > desired_count:
            targets = targets[:desired_count]

        # ここをゆっくりめに変更：序盤1.6秒、終盤0.9秒くらいで消える
        for t in targets:
            t.lifetime = int(1600 - progress * 700)  # 1600ms → 900ms
            if t.should_despawn(now_ms):
                t.respawn(now_ms)

        draw_background(screen)

        if not game_over:
            for t in targets:
                t.draw(screen)

        time_text = font_small.render(f"TIME: {int(remain):02d}", True, (0, 0, 0))
        score_text = font_small.render(f"SCORE: {score}", True, (0, 0, 0))
        hit_text = font_small.render(f"HIT: {hit_count}", True, (0, 0, 0))
        screen.blit(time_text, (10, 10))
        screen.blit(score_text, (10, 35))
        screen.blit(hit_text, (10, 60))

        if game_over:
            over_text = font_big.render("TIME UP!", True, (0, 0, 0))
            result_text = font_small.render(f"Hits: {hit_count}  Score: {score}", True, (0, 0, 0))
            guide_text = font_small.render("Press R to restart", True, (0, 0, 0))
            screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 70))
            screen.blit(result_text, (WIDTH // 2 - result_text.get_width() // 2, HEIGHT // 2 - 30))
            screen.blit(guide_text, (WIDTH // 2 - guide_text.get_width() // 2, HEIGHT // 2 + 5))

        pygame.display.flip()


if __name__ == "__main__":
    main()
