import sys
import os
import pygame
from random import randint
from math import sqrt, sin
from time import sleep


def res(path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, path)
    return path

pygame.init()
screen = pygame.display.set_mode((600, 400))
pygame.display.set_caption("Game")
clock = pygame.time.Clock()
fps = 30

animspeed = 4
coinsize = 40
margin = 55
maxhp = 3
invframes = fps * 2
basespeed = 5

levels = [
    {"monsters": 10, "min_spd": 2, "max_spd": 3, "crazy_min": 40, "crazy_max": 80, "coins": 3},
    {"monsters": 15, "min_spd": 3, "max_spd": 5, "crazy_min": 30, "crazy_max": 60, "coins": 4},
    {"monsters": 20, "min_spd": 4, "max_spd": 6, "crazy_min": 20, "crazy_max": 40, "coins": 5},
    {"monsters": 25, "min_spd": 5, "max_spd": 7, "crazy_min": 10, "crazy_max": 30, "coins": 6},
]

upgrades = [
    {"label": "Скорость I",   "cost": 2,  "desc": "Небольшое ускорение"},
    {"label": "Скорость II",  "cost": 4,  "desc": "Чуть быстрее"},
    {"label": "Скорость III", "cost": 7,  "desc": "Заметный прирост"},
    {"label": "Скорость IV",  "cost": 11, "desc": "Значительное ускорение"},
    {"label": "Скорость V",   "cost": 16, "desc": "Максимальная скорость"},
]


def distance(x1, y1, x2, y2):
    return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


class Character:
    def __init__(self, path, speed, x, y):
        self.img = pygame.image.load(res(path))
        self.speed = speed
        self.x = x
        self.y = y

    def show(self):
        screen.blit(self.img, (self.x, self.y))

    def move_up(self):
        if self.y > 35:
            self.y -= self.speed

    def move_down(self):
        if self.y < 360:
            self.y += self.speed

    def move_left(self):
        if self.x > 0:
            self.x -= self.speed

    def move_right(self):
        if self.x < 550:
            self.x += self.speed


class Monster(Character):
    def __init__(self, path, speed, x, y, crazy=50):
        super().__init__(path, speed, x, y)
        self.direction = randint(1, 4)
        self.crazy = crazy

    def move(self, tick):
        if tick % self.crazy == 0:
            self.direction = randint(1, 4)
        if self.direction == 1:
            self.move_up()
        elif self.direction == 2:
            self.move_down()
        elif self.direction == 3:
            self.move_left()
        else:
            self.move_right()


class Player(Character):
    def __init__(self, path, speed, x, y):
        super().__init__(path, speed, x, y)
        self.score = 0
        self.wallet = 0
        self.hp = maxhp
        self.inv = 0
        self.speedups = 0

    def hit(self):
        if self.inv <= 0:
            self.hp -= 1
            self.inv = invframes

    def update(self):
        if self.inv > 0:
            self.inv -= 1

    def show(self):
        if self.inv > 0 and (self.inv // 4) % 2 == 0:
            return
        screen.blit(self.img, (self.x, self.y))


class Particle:
    def __init__(self, x, y):
        self.x = float(x + randint(-8, 8))
        self.y = float(y + randint(-8, 8))
        self.vx = randint(-3, 3) * 0.8
        self.vy = randint(-5, -1) * 0.9
        self.life = randint(18, 32)
        self.maxlife = self.life
        self.color = (255, randint(180, 255), randint(0, 80))
        self.size = randint(3, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.25
        self.life -= 1

    def draw(self):
        alpha = int(255 * self.life / self.maxlife)
        r, g, b = self.color
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (r, g, b, alpha), (self.size, self.size), self.size)
        screen.blit(s, (int(self.x) - self.size, int(self.y) - self.size))


class FloatingText:
    def __init__(self, x, y, text, color=(255, 230, 0)):
        self.x = float(x)
        self.y = float(y)
        self.text = text
        self.color = color
        self.life = 45
        self.maxlife = 45
        self.font = pygame.font.SysFont(None, 28)

    def update(self):
        self.y -= 1.2
        self.life -= 1

    def draw(self):
        alpha = int(255 * self.life / self.maxlife)
        surf = self.font.render(self.text, True, self.color)
        surf.set_alpha(alpha)
        screen.blit(surf, (int(self.x), int(self.y)))


class AnimatedCoin:
    frames = None
    glowsurf = None

    def __init__(self, x, y):
        if AnimatedCoin.frames is None:
            AnimatedCoin.frames = [
                pygame.transform.scale(pygame.image.load(res(f'{i}.png')), (coinsize, coinsize))
                for i in range(1, 11)
            ]
            g = coinsize + 24
            AnimatedCoin.glowsurf = pygame.Surface((g, g), pygame.SRCALPHA)
        self.x = x
        self.y = y
        self.visible = True
        self.fidx = randint(0, 9)
        self.fcounter = 0

    def show(self, tick):
        if not self.visible:
            return
        pulse = int(40 + 25 * sin(tick * 0.12))
        g = coinsize + 24
        self.glowsurf.fill((0, 0, 0, 0))
        pygame.draw.circle(self.glowsurf, (255, 200, 0, pulse), (g // 2, g // 2), g // 2)
        screen.blit(self.glowsurf, (self.x - 12, self.y - 12))
        self.fcounter += 1
        if self.fcounter >= animspeed:
            self.fcounter = 0
            self.fidx = (self.fidx + 1) % len(self.frames)
        screen.blit(self.frames[self.fidx], (self.x, self.y))


class Shop:
    pw = 460
    ph = 340
    px = (600 - pw) // 2
    py = (400 - ph) // 2
    hdrh = 74
    rowh = 42
    rowgap = 4
    rowstep = rowh + rowgap
    btnw = 138
    btnh = 26

    def __init__(self):
        self.open = False

    def rowrect(self, i):
        rx = self.px + 10
        ry = self.py + self.hdrh + i * self.rowstep
        return pygame.Rect(rx, ry, self.pw - 20, self.rowh)

    def btnrect(self, i):
        rr = self.rowrect(i)
        bx = rr.right - self.btnw - 6
        by = rr.y + (self.rowh - self.btnh) // 2
        return pygame.Rect(bx, by, self.btnw, self.btnh)

    def click(self, pos, player):
        if not self.open:
            return
        for i, upg in enumerate(upgrades):
            if player.speedups == i:
                rect = self.btnrect(i)
                if rect.collidepoint(pos) and player.wallet >= upg["cost"]:
                    player.wallet -= upg["cost"]
                    player.speedups += 1
                    player.speed = basespeed + player.speedups
                break

    def draw(self, player):
        overlay = pygame.Surface((600, 400), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))

        panel = pygame.Surface((self.pw, self.ph), pygame.SRCALPHA)
        panel.fill((15, 13, 26, 245))
        screen.blit(panel, (self.px, self.py))
        pygame.draw.rect(screen, (100, 78, 175),
                         (self.px, self.py, self.pw, self.ph), 2, border_radius=10)

        title = fontbig.render("МАГАЗИН УЛУЧШЕНИЙ", True, (210, 190, 255))
        screen.blit(title, (self.px + self.pw // 2 - title.get_width() // 2, self.py + 8))

        pygame.draw.line(screen, (70, 54, 130),
                         (self.px + 14, self.py + 40),
                         (self.px + self.pw - 14, self.py + 40), 1)

        wsurf = fonts.render(f"Монеты: {player.wallet}", True, (255, 215, 0))
        spsurf = fonts.render(f"Скорость: {player.speed}  (+{player.speedups})", True, (160, 220, 255))
        screen.blit(wsurf,  (self.px + 16, self.py + 48))
        screen.blit(spsurf, (self.px + self.pw // 2 + 4, self.py + 48))

        for i, upg in enumerate(upgrades):
            bought = player.speedups > i
            available = player.speedups == i
            locked = player.speedups < i

            rr = self.rowrect(i)
            bgcol = (22, 18, 38) if locked else (36, 30, 60)
            bdrcol = (55, 180, 85) if bought else (95, 75, 165) if available else (45, 42, 68)
            pygame.draw.rect(screen, bgcol, rr, border_radius=6)
            pygame.draw.rect(screen, bdrcol, rr, 1, border_radius=6)

            namecol = (140, 240, 150) if bought else (220, 212, 255) if available else (85, 78, 115)
            namesurf = fonts.render(upg["label"], True, namecol)
            screen.blit(namesurf, (rr.x + 10, rr.y + 5))

            sx = rr.x + 10 + namesurf.get_width() + 10
            sy = rr.y + 13
            for s in range(len(upgrades)):
                filled = s <= i and not locked
                col = (255, 205, 0) if filled else (45, 42, 68)
                pygame.draw.circle(screen, col, (sx + s * 13, sy), 4)
                pygame.draw.circle(screen, (120, 95, 0) if filled else (38, 36, 58),
                                   (sx + s * 13, sy), 4, 1)

            desccol = (90, 85, 115) if locked else (165, 158, 195)
            descsurf = fontxs.render(upg["desc"], True, desccol)
            screen.blit(descsurf, (rr.x + 10, rr.y + 25))

            if bought:
                ok = fonts.render("✓ Куплено", True, (75, 195, 100))
                screen.blit(ok, (rr.right - ok.get_width() - 12,
                                 rr.y + (self.rowh - ok.get_height()) // 2))
            elif locked:
                lk = fontxs.render("Купите предыдущее", True, (72, 68, 98))
                screen.blit(lk, (rr.right - lk.get_width() - 10,
                                 rr.y + (self.rowh - lk.get_height()) // 2))
            else:
                btn = self.btnrect(i)
                can = player.wallet >= upg["cost"]
                mx, my = pygame.mouse.get_pos()
                hover = btn.collidepoint(mx, my) and can
                fillc = (65, 185, 95) if (can and hover) else (48, 155, 72) if can else (52, 48, 72)
                bdrc = (110, 255, 140) if can else (75, 70, 105)
                pygame.draw.rect(screen, fillc, btn, border_radius=5)
                pygame.draw.rect(screen, bdrc, btn, 1, border_radius=5)
                label = fontxs.render(f"Купить  {upg['cost']} монет", True,
                                      (225, 255, 225) if can else (95, 90, 118))
                screen.blit(label, (btn.x + btn.w // 2 - label.get_width() // 2,
                                    btn.y + btn.h // 2 - label.get_height() // 2))

        hinty = self.py + self.hdrh + len(upgrades) * self.rowstep + 6
        pygame.draw.line(screen, (60, 50, 110),
                         (self.px + 14, hinty), (self.px + self.pw - 14, hinty), 1)
        hint = fontxs.render("Tab — закрыть магазин", True, (95, 88, 130))
        screen.blit(hint, (self.px + self.pw // 2 - hint.get_width() // 2, hinty + 5))


def safespawn(px=300, py=200):
    while True:
        x = randint(margin, 600 - margin * 2)
        y = randint(margin + 10, 400 - margin)
        if distance(x, y, px, py) > 120:
            return x, y


def buildlevel(idx):
    cfg = levels[idx]
    monsters = [
        Monster('паук1.png',
                randint(cfg["min_spd"], cfg["max_spd"]),
                *safespawn(),
                randint(cfg["crazy_min"], cfg["crazy_max"]))
        for _ in range(cfg["monsters"])
    ]
    coins = [AnimatedCoin(*safespawn()) for _ in range(cfg["coins"])]
    return monsters, coins, cfg["coins"]


def drawhud(player, lvl, need, gamesec):
    panel = pygame.Surface((600, 34), pygame.SRCALPHA)
    panel.fill((0, 0, 0, 160))
    screen.blit(panel, (0, 0))

    screen.blit(fonts.render("HP", True, (220, 220, 220)), (8, 9))
    bx, by, bw, bh = 32, 10, 90, 14
    pygame.draw.rect(screen, (60, 10, 10), (bx, by, bw, bh), border_radius=4)
    fw = int(bw * player.hp / maxhp)
    if fw > 0:
        ratio = player.hp / maxhp
        r = int(255 * (1 - ratio) + 80 * ratio)
        g = int(50 * (1 - ratio) + 220 * ratio)
        pygame.draw.rect(screen, (r, g, 40), (bx, by, fw, bh), border_radius=4)
    pygame.draw.rect(screen, (180, 180, 180), (bx, by, bw, bh), 1, border_radius=4)
    for i in range(1, maxhp):
        tx = bx + int(bw * i / maxhp)
        pygame.draw.line(screen, (30, 30, 30), (tx, by), (tx, by + bh), 1)

    screen.blit(fonts.render("Монеты:", True, (255, 210, 0)), (132, 9))
    for i in range(need):
        cx = 228 + i * 18
        col = (255, 200, 0) if i < player.score else (80, 70, 20)
        pygame.draw.circle(screen, col, (cx, 17), 7)
        pygame.draw.circle(screen, (200, 150, 0), (cx, 17), 7, 1)

    screen.blit(fonts.render(f"Всего: {player.wallet}", True, (200, 180, 255)), (355, 9))

    mins = gamesec // 60
    secs = gamesec % 60
    screen.blit(fonts.render(f"{mins}:{secs:02d}", True, (200, 255, 200)), (462, 9))
    screen.blit(fontxs.render("Tab-магазин", True, (140, 130, 170)), (536, 11))
    pygame.draw.line(screen, (100, 100, 100), (0, 34), (600, 34), 1)


def drawtransition(lvl):
    overlay = pygame.Surface((600, 400), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))
    t1 = fontbig.render(f"Уровень {lvl + 1} пройден!", True, (100, 255, 120))
    t2 = fonts.render(f"Следующий: {lvl + 2} / {len(levels)}", True, (200, 200, 255))
    screen.blit(t1, (300 - t1.get_width() // 2, 160))
    screen.blit(t2, (300 - t2.get_width() // 2, 215))


bg = pygame.image.load(res('bg2.jpg'))
bgend = pygame.image.load(res('end.jpg'))
bgwin = pygame.image.load(res('win.jpg'))
fontbig = pygame.font.SysFont(None, 44)
fonts = pygame.font.SysFont(None, 26)
fontxs = pygame.font.SysFont(None, 20)

shop = Shop()

lvl = 0
monsters, coins, need = buildlevel(lvl)
player = Player('ron.png', basespeed, 300, 200)

particles = []
floats = []

tick = 0
ticker = 0
gamesec = 0
gameover = False
victory = False
transit = False
transtime = 0

running = True
while running:
    clock.tick(fps)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB and not gameover and not victory:
                shop.open = not shop.open
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            shop.click(event.pos, player)

    keys = pygame.key.get_pressed()
    active = not gameover and not victory and not transit and not shop.open

    if active:
        player.update()
        if keys[pygame.K_w]:
            player.move_up()
        if keys[pygame.K_s]:
            player.move_down()
        if keys[pygame.K_a]:
            player.move_left()
        if keys[pygame.K_d]:
            player.move_right()

        for m in monsters:
            m.move(tick)

        for coin in coins:
            if coin.visible and distance(player.x, player.y, coin.x, coin.y) < 45:
                coin.visible = False
                player.score += 1
                player.wallet += 1
                for _ in range(18):
                    particles.append(Particle(coin.x + coinsize // 2, coin.y + coinsize // 2))
                floats.append(FloatingText(coin.x + 5, coin.y - 10, "+1"))

        for m in monsters:
            if distance(player.x, player.y, m.x, m.y) < 48:
                player.hit()
                if player.hp <= 0:
                    gameover = True

        if player.score >= need:
            if lvl + 1 < len(levels):
                transit = True
                transtime = fps * 2
            else:
                victory = True

        ticker += 1
        if ticker >= fps:
            ticker = 0
            gamesec += 1

    for p in particles:
        p.update()
    particles = [p for p in particles if p.life > 0]
    for f in floats:
        f.update()
    floats = [f for f in floats if f.life > 0]

    if transit:
        transtime -= 1
        if transtime <= 0:
            lvl += 1
            monsters, coins, need = buildlevel(lvl)
            player.score = 0
            player.hp = maxhp
            player.x, player.y = 300, 200
            transit = False

    if gameover:
        screen.blit(bgend, (0, 0))
        t = fontbig.render(f'Вы продержались: {gamesec} сек', True, (255, 80, 80))
        screen.blit(t, (300 - t.get_width() // 2, 330))
    elif victory:
        screen.blit(bgwin, (0, 0))
        t = fontbig.render(f'Время: {gamesec} сек', True, (255, 230, 0))
        screen.blit(t, (300 - t.get_width() // 2, 330))
    else:
        screen.blit(bg, (0, 0))
        for coin in coins:
            coin.show(tick)
        for m in monsters:
            m.show()
        player.show()
        for p in particles:
            p.draw()
        for f in floats:
            f.draw()
        drawhud(player, lvl, need, gamesec)
        if transit:
            drawtransition(lvl)
        if shop.open:
            shop.draw(player)

    tick = (tick + 1) % 150
    pygame.display.flip()

print("Вы продержались:", gamesec, "сек")
sleep(2)
pygame.quit()
