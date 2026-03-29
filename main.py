import random
import sys
from pygame.locals import *
from Tool import *
from Player import *
from Mob import *
from Lava import *
from Pow import *

# 读取历史最高分
def get_high_score():
    try:
        with open('score.txt', 'r') as f:
            return int(f.read())
    except:
        return 0

# 保存最高分
def save_high_score(score):
    with open('score.txt', 'w') as f:
        f.write(str(score))

# 绘制文本
def draw_text(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surf.blit(text_surface, text_rect)

# 生成新敌机
def newmob():
    mob_element = Mob()
    all_sprites.add(mob_element)
    mobs.add(mob_element)

# 生成新火山石
def newlava():
    lava_element = Lava()
    all_sprites.add(lava_element)
    lavas.add(lava_element)

# 绘制血量条
def draw_shield_bar(surf, x, y, pct):
    if pct < 0:
        pct = 0
    fill = (pct / 100) * BAR_LENGTH
    outline_rect = pygame.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
    fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)
    pygame.draw.rect(surf, GREEN, fill_rect)
    pygame.draw.rect(surf, WHITE, outline_rect, 2)

# 绘制生命数
def draw_lives(surf, x, y, lives, img):
    for i in range(lives):
        img_rect = img.get_rect()
        img_rect.x = x + 30 * i
        img_rect.y = y
        surf.blit(img, img_rect)

# 开始界面
def show_go_screen():
    screen.blit(background, (0, height))
    draw_text(screen, "决战长空", 64, WIDTH / 2, HEIGHT / 4)
    draw_text(screen, "WASD 控制移动，空格 发射子弹", 22, WIDTH / 2, HEIGHT / 2)
    draw_text(screen, "按任意键开始", 18, WIDTH / 2, HEIGHT * 3 / 4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYUP:
                waiting = False

# 游戏结束界面
def show_go_over_screen(score):
    screen.blit(background, (0, height))
    draw_text(screen, "游戏结束", 64, WIDTH / 2, HEIGHT / 4)
    draw_text(screen, "得分: " + str(score), 22, WIDTH / 2, HEIGHT / 2)
    draw_text(screen, "按任意键重新开始", 18, WIDTH / 2, HEIGHT * 3 / 4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYUP:
                waiting = False

# 爆炸类
class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, size):
        pygame.sprite.Sprite.__init__(self)
        self.size = size
        self.image = explosion_anim[self.size][0]
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        self.last_update = pygame.time.get_ticks()
        self.frame_rate = 75

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.last_update > self.frame_rate:
            self.last_update = now
            self.frame += 1
            if self.frame == len(explosion_anim[self.size]):
                self.kill()
            else:
                center = self.rect.center
                self.image = explosion_anim[self.size][self.frame]
                self.rect = self.image.get_rect()
                self.rect.center = center

# 初始化游戏
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("决战长空")
clock = pygame.time.Clock()

# 加载背景音乐
pygame.mixer.music.load(path.join(sound_folder, 'tgfcoder-FrozenJam-SeamlessLoop.ogg'))
pygame.mixer.music.play(loops=-1)

high_score = get_high_score()
game_over = True
running = True

# 游戏主循环
while running:
    if game_over:
        show_go_screen()
        game_over = False
        all_sprites = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        enemies_bullets = pygame.sprite.Group()
        mobs = pygame.sprite.Group()
        powerups = pygame.sprite.Group()
        lavas = pygame.sprite.Group()
        player = Player()
        all_sprites.add(player)
        # 初始敌机和障碍物数量较少
        for i in range(3):
            newmob()
        for i in range(4):
            newlava()
        score = 0
        all_sprites.add(player)

    # 控制游戏速度
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # 更新所有精灵
    all_sprites.update()
    screen.blit(background, (0, height))
    height += 2
    if height >= -168:
        height = -936

    # 玩家子弹击中敌机
    hits = pygame.sprite.groupcollide(mobs, bullets, True, True)
    for hit in hits:
        score += 50 - hit.radius
        random.choice(expl_sounds).play()
        expl = Explosion(hit.rect.center, 'lg')
        all_sprites.add(expl)
        if random.random() > 0.9:
            pow = Pow(hit.rect.center)
            all_sprites.add(pow)
            powerups.add(pow)
        newmob()

    # 玩家子弹击中火山石
    hits = pygame.sprite.groupcollide(lavas, bullets, True, True)
    for hit in hits:
        score += 50 - hit.radius
        random.choice(expl_sounds).play()
        expl = Explosion(hit.rect.center, 'sm')
        all_sprites.add(expl)
        newlava()

    # 敌机撞击玩家
    hits = pygame.sprite.spritecollide(player, mobs, True, pygame.sprite.collide_circle)
    for hit in hits:
        player.shield -= hit.radius * 2
        random.choice(expl_sounds).play()
        expl = Explosion(hit.rect.center, 'sm')
        all_sprites.add(expl)
        newmob()
        if player.shield <= 0:
            player_die_sound.play()
            death_explosion = Explosion(player.rect.center, 'player')
            all_sprites.add(death_explosion)
            player.hide()
            player.lives -= 1
            player.shield = 100

    # 火山石撞击玩家
    hits = pygame.sprite.spritecollide(player, lavas, True, pygame.sprite.collide_circle)
    for hit in hits:
        player.shield -= hit.radius * 2
        random.choice(expl_sounds).play()
        expl = Explosion(hit.rect.center, 'sm')
        all_sprites.add(expl)
        newlava()
        if player.shield <= 0:
            player_die_sound.play()
            death_explosion = Explosion(player.rect.center, 'player')
            all_sprites.add(death_explosion)
            player.hide()
            player.lives -= 1
            player.shield = 100

    # 敌机子弹击中玩家
    hits = pygame.sprite.spritecollide(player, enemies_bullets, True)
    for hit in hits:
        player.shield -= 20
        if player.shield <= 0:
            player_die_sound.play()
            death_explosion = Explosion(player.rect.center, 'player')
            all_sprites.add(death_explosion)
            player.hide()
            player.lives -= 1
            player.shield = 100

    # 玩家获得道具
    hits = pygame.sprite.spritecollide(player, powerups, True)
    for hit in hits:
        if hit.type == 'shield':
            player.shield += random.randrange(10, 30)
            if player.shield >= 100:
                player.shield = 100
        if hit.type == 'gun':
            player.powerup()

    # 根据得分动态调整难度 - 逐渐增加敌机和障碍物数量
    target_mobs = min(3 + int(score / 200), 12)  # 敌机数量从3开始，每200分增加1个，最多12个
    target_lavas = min(4 + int(score / 250), 15)  # 障碍物数量从4开始，每250分增加1个，最多15个
    
    # 动态生成敌机
    while len(mobs) < target_mobs:
        newmob()
    
    # 动态生成障碍物
    while len(lavas) < target_lavas:
        newlava()

    # 玩家生命结束
    if player.lives <= 0 and death_explosion.alive():
        if score > high_score:
            high_score = score
            save_high_score(score)
        show_go_over_screen(score)
        game_over = True

    # 绘制界面
    all_sprites.draw(screen)
    draw_text(screen, "得分: " + str(score), 18, WIDTH / 2, 10)
    draw_text(screen, "最高分: " + str(high_score), 16, WIDTH - 60, 30)
    draw_shield_bar(screen, 5, 5, player.shield)
    draw_lives(screen, WIDTH - 200, 5, player.lives, player_mini_img)
    
    pygame.display.flip()

pygame.quit()
