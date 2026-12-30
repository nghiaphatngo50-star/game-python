# Kimberly Todd
# CSE 142 Autumn 2008

# Whack-a-mole game using pygame
import sys
from pygame import *
from pygame.sprite import *
from random import *

DELAY = 1000

# MỚI: cấu hình cho các tính năng mở rộng
MIN_DELAY = 250
LEVEL_UP_HITS = 5
GRID_SIZE = 4
BASE_CELL = 120
MOLE_COLORS = [
    (255, 0, 0), (0, 200, 0), (0, 0, 255),
    (255, 200, 0), (255, 0, 255), (0, 200, 200),
    (255, 128, 0), (128, 0, 255), (0, 128, 255),
    (255, 0, 128), (128, 255, 0), (0, 255, 128)
]

class Mole(Sprite):
    # MỚI: nhận thêm color và grid_size
    def __init__(self, color, grid_size):
        Sprite.__init__(self)

        # MỚI: convert_alpha() để giữ nền trong suốt của mole
        self.image = image.load("mole.gif").convert_alpha()

        # MỚI: scale mole cho vừa ô
        target = int(BASE_CELL * 0.7)
        self.image = transform.smoothscale(self.image, (target, target))

        # MỚI: tô màu riêng cho từng mole (chỉ tô phần mole, không tô nền)
        tinted = self.image.copy()
        tinted.fill(color, special_flags=BLEND_MULT)
        self.image = tinted

        self.rect = self.image.get_rect()

        # MỚI: lưu color và grid_size
        self.color = color
        self.grid_size = grid_size
        self.flee()

    # move mole to a new random location
    # after it is hit
    def flee(self):
        # MỚI: random trong 1 ô của grid thay vì toàn màn hình
        gx = randint(0, self.grid_size - 1)
        gy = randint(0, self.grid_size - 1)

        cell = BASE_CELL
        left, top = gx * cell, gy * cell
        mw, mh = self.rect.width, self.rect.height

        self.rect.center = (left + randint(mw // 2, cell - mw // 2),
                            top  + randint(mh // 2, cell - mh // 2))

class Shovel(Sprite):
    def __init__(self):
        Sprite.__init__(self)
        # MỚI: convert_alpha() để giữ nền trong suốt của shovel
        self.image = image.load("shovel.gif").convert_alpha()
        # MỚI: scale shovel
        self.image = transform.smoothscale(self.image, (70, 70))
        self.rect = self.image.get_rect()

    # did the shovel hit the mole?
    def hit(self, target):
        return self.rect.colliderect(target.rect)

    # follows the mouse cursor
    def update(self):
        self.rect.center = mouse.get_pos()

# MỚI: lớp Flash — hiệu ứng lóe khi đánh trúng mole
class Flash:
    def __init__(self):
        self.frames = 0
        self.pos = None
        self.color = (255, 255, 0)

    def trigger(self, pos, color=None):
        self.frames = 8
        self.pos = pos
        self.color = color or (255, 255, 0)

    def update(self):
        if self.frames > 0:
            self.frames -= 1

    def draw(self, surface):
        if self.frames > 0 and self.pos:
            radius = 20 + (8 - self.frames) * 6
            alpha = int(255 * self.frames / 8)
            s = Surface((radius * 2, radius * 2), SRCALPHA)
            draw.circle(s, (*self.color, alpha), (radius, radius), radius)
            surface.blit(s, (self.pos[0] - radius, self.pos[1] - radius))


#main
init()

# MỚI: khởi tạo mixer — bỏ qua nếu máy không có âm thanh
try:
    mixer.init()
    AUDIO_OK = True
except error:
    AUDIO_OK = False
    print("Không có thiết bị âm thanh — chạy không tiếng.")

# MỚI: cửa sổ tính theo grid
screen = display.set_mode((GRID_SIZE * BASE_CELL, GRID_SIZE * BASE_CELL))
display.set_caption('Whack-a-mole')

# hide the mouse cursor
mouse.set_visible(False)

f = font.Font(None, 30)
# MỚI: clock để giới hạn FPS
clock = time.Clock()

# MỚI: tạo nhiều mole với màu khác nhau (chỉ 3 con ban đầu)
grid_size = GRID_SIZE
shovel = Shovel()
moles = Group()
used_colors = []
for _ in range(3):
    available = [c for c in MOLE_COLORS if c not in used_colors]
    if not available:
        available = MOLE_COLORS
    color = choice(available)
    used_colors.append(color)
    moles.add(Mole(color, grid_size))

# creates a group of sprites so all can be updated at once
sprites = RenderPlain(moles, shovel)

hits = 0
# MỚI: level, delay, flash
level = 1
delay = DELAY
flash = Flash()
time.set_timer(USEREVENT + 1, delay)

# loop until user quits
while True:
    # MỚI: dùng event.get() để lấy hết event mỗi frame
    for e in event.get():
        if e.type == QUIT:
            quit()
            sys.exit()
        elif e.type == MOUSEBUTTONDOWN:
            # MỚI: chỉ xử lý chuột trái
            if e.button != 1:
                continue
            # MỚI: duyệt nhiều mole
            for mole in moles:
                if shovel.hit(mole):
                    # MỚI: chỉ phát âm thanh nếu có thiết bị
                    if AUDIO_OK:
                        try:
                            mixer.Sound("hit.wav").play()
                        except error:
                            pass

                    # MỚI: kích hoạt hiệu ứng lóe
                    flash.trigger(mole.rect.center, mole.color)
                    mole.flee()
                    hits += 1

                    # reset timer
                    time.set_timer(USEREVENT + 1, delay)

                    # MỚI: lên level mỗi LEVEL_UP_HITS hit
                    if hits % LEVEL_UP_HITS == 0:
                        level += 1

                        # MỚI: tăng tốc độ
                        delay = max(MIN_DELAY, delay - 100)
                        time.set_timer(USEREVENT + 1, delay)

                        # MỚI: chỉ thêm mole mỗi 2 level, tối đa = 1/3 số ô
                        max_moles = max(3, grid_size * grid_size // 3)
                        if level % 2 == 0 and len(moles) < max_moles:
                            available = [c for c in MOLE_COLORS
                                         if c not in [m.color for m in moles]]
                            if not available:
                                available = MOLE_COLORS
                            moles.add(Mole(choice(available), grid_size))
                            sprites = RenderPlain(moles, shovel)

                        # MỚI: mở rộng grid mỗi 3 level
                        if level % 3 == 0 and grid_size < 8:
                            grid_size += 1
                            screen = display.set_mode(
                                (grid_size * BASE_CELL, grid_size * BASE_CELL))
                            for m in moles:
                                m.grid_size = grid_size
                                m.flee()
                            shovel.update()
                    # MỚI: mỗi click chỉ đập 1 mole
                    break

        elif e.type == USEREVENT + 1: # TIME has passed
            # MỚI: cho tất cả mole flee
            for mole in moles:
                mole.flee()

    # cover everything in white so that we can paint sprites in new locations
    screen.fill(Color("white"))

    # update and redraw sprites
    sprites.update()
    sprites.draw(screen)

    # MỚI: vẽ hiệu ứng lóe
    flash.update()
    flash.draw(screen)

    # MỚI: HUD hiển thị thêm level và số mole
    t = f.render(f"Hits: {hits}  |  Level: {level}  |  Moles: {len(moles)}",
                 False, (0,0,0))
    screen.blit(t, (10, 10)) # draw text to screen

    # MỚI: giới hạn 60 FPS
    display.update()
    clock.tick(60)