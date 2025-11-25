import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数: こうかとんrectまたは爆弾rect
    戻り値: 判定結果タプル(横方向、縦方向)
    画面内ならtrue、画面外ならfalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみ出しチェック
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみ出しチェック
        tate = False
    return yoko, tate

def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する関数
    引数：スクリーンSurface
    戻り値：None
    """
    # 黒いSurfaceを作成して塗りつぶす
    blackout = pg.Surface((WIDTH, HEIGHT))
    blackout.set_alpha(200)  # 透明度
    screen.blit(blackout, (0, 0))

    # Game Over文字を作成
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("GAME OVER", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH//2, HEIGHT//2))
    screen.blit(txt, txt_rct)

    # 泣いているこうかとん画像
    sad_img = pg.image.load("fig/8.png")
    sad_rct = sad_img.get_rect(center=(WIDTH//2 + 220, HEIGHT//2))
    screen.blit(sad_img, sad_rct)  # 右側のこうかとん
    sad_rct = sad_img.get_rect(center=(WIDTH//2 - 220, HEIGHT//2))
    screen.blit(sad_img, sad_rct)  # 左側のこうかとん

    pg.display.update()
    time.sleep(5)  # 5秒停止

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    爆弾Surfaceのリストと加速度リストを返す関数
    戻り値: bb_imgs・・・サイズの違う爆弾Surfaceのリスト
            bb_accs・・・加速度(1〜10)のリスト
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img= pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量タプルとこうかとん画像を対応づけた辞書を返す関数
    """
    kk_img = pg.image.load("fig/3.png")  # 元の画像
    kk_right = pg.transform.flip(kk_img, True, False)
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # 正面（停止）
        (5, 0): pg.transform.rotozoom(kk_right, 0, 0.9),  # 右
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),  # 左
        (0, -5): pg.transform.rotozoom(kk_right, 90, 0.9),  # 上
        (0, 5): pg.transform.rotozoom(kk_right, -90, 0.9),  # 下
        (5, -5): pg.transform.rotozoom(kk_right, 45, 0.9),  # 右上
        (5, 5): pg.transform.rotozoom(kk_right, -45, 0.9),  # 右下
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 0.9),  # 左上
        (-5, 5): pg.transform.rotozoom(kk_img, 45, 0.9),  # 左下
    }
    return kk_dict


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")

    bb_imgs, bb_accs = init_bb_imgs()

    kk_imgs = get_kk_imgs()

    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_img = pg.Surface((20, 20))  # 空のsurface
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 半径10の赤い円
    bb_img.set_colorkey((0, 0, 0))  # 黒色を透過色に設定
    bb_rct = bb_img.get_rect()  # 爆弾rect
    bb_rct.centerx = random.randint(0, WIDTH)  # 爆弾横座標
    bb_rct.centery = random.randint(0, HEIGHT)  # 爆弾縦座標
    vx, vy = 5, 5  # 爆弾の縦横速度

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
            
        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾が衝突したら
            gameover(screen)
            return

        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横方向の移動量
                sum_mv[1] += mv[1]  # 縦方向の移動量
        
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 画面外なら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 移動をなかったことに
        kk_img= kk_imgs[tuple(sum_mv)]  # 飛ぶ向きで画像を切り替える
        screen.blit(kk_img, kk_rct)

        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横方向にはみ出ていたら
            vx *= -1
        if not tate:  # 縦方向にはみ出ていたら
            vy *= -1
        bb_rct.move_ip(vx, vy)
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)
     
        avx = vx * bb_accs[min(tmr//500, 9)]
        avy = vy * bb_accs[min(tmr//500, 9)]
        bb_rct.move_ip(avx, avy)  # 爆弾の速度を更新
        bb_img = bb_imgs[min(tmr//500, 9)]  # 爆弾の画像を更新
        bb_rct.width = bb_img.get_rect().width  # Rectのwidth属性を更新
        bb_rct.height = bb_img.get_rect().height  # Rectのheight属性を更新
        bb_img.set_colorkey((0, 0, 0))  # 黒色を透過色に設定
        screen.blit(bb_img, bb_rct)



if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
