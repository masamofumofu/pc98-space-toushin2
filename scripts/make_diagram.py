from PIL import Image, ImageDraw, ImageFont

S = 2  # scale
W = 900 * S
BG = (250, 248, 245)
INK = (40, 38, 50)
ACCENT = (110, 80, 200)
MUTED = (110, 105, 120)
BOX_BG = (255, 255, 255)
INNER_BG = (244, 241, 250)
BORDER = (200, 190, 220)

REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

def font(path, size):
    return ImageFont.truetype(path, size * S, index=0)

F_TITLE = font(BOLD, 26)
F_HEAD = font(BOLD, 18)
F_BODY = font(REG, 16)
F_SMALL = font(REG, 14)
F_BOLD16 = font(BOLD, 16)

img = Image.new("RGB", (W, 1400 * S), BG)
d = ImageDraw.Draw(img)

def text(x, y, s, f, color=INK):
    d.text((x * S, y * S), s, font=f, fill=color)

def tw(s, f):
    return d.textlength(s, font=f) / S

def rbox(x, y, w, h, fill, outline=BORDER, width=2, radius=14):
    d.rounded_rectangle([x*S, y*S, (x+w)*S, (y+h)*S], radius=radius*S,
                        fill=fill, outline=outline, width=width*S)

def arrow(cx, y):
    text(cx - tw("▼", F_BODY)/2, y, "▼", F_BODY, ACCENT)
    return y + 26

M = 40
CW = 900 - M*2
y = 36
text(M, y, "闘神都市Ⅱを Muse のスペースで遊ぶ仕組み", F_TITLE)
y += 52
text(M, y, "PC-9801版（アリスソフト配布フリー）をブラウザでそのまま起動する構成", F_SMALL, MUTED)
y += 40

# outer space box
outer_y = y
# inner content measured manually
iy = outer_y + 54

def inner_box(x, y, w, title, lines):
    h = 34 + len(lines) * 22 + 12
    rbox(x, y, w, h, INNER_BG)
    text(x + 16, y + 12, title, F_BOLD16, ACCENT)
    ly = y + 40
    for ln in lines:
        text(x + 16, ly, ln, F_SMALL, MUTED)
        ly += 22
    return y + h

# placeholder outer, drawn later via second pass: draw inner first on temp? simpler: compute heights
# heights: index 34+2*22+12=90, arrow26, np2 90, arrow26, row max(34+3*22+12=112, 90)=112, arrow26, freedos 90
inner_total = 90 + 26 + 90 + 26 + 112 + 26 + 90
outer_h = 54 + inner_total + 20
rbox(M, outer_y, CW, outer_h, BOX_BG, width=2, radius=16)
text(M + 18, outer_y + 14, "スペース（静的ページ、合計約20MB）", F_HEAD)

ix = M + 18
iw = CW - 36
iy = inner_box(ix, iy, iw, "index.html — 起動ページ",
               ["開くと自動起動。スマホ用画面パッド（十字キー／決定／取消／スペース）付き",
                "キーボード・マウス操作も可能"])
iy = arrow(450, iy + 2)
iy = inner_box(ix, iy, iw, "NP2kai WASM — PC-98エミュレータ本体",
               ["Emscriptenでブラウザ用に変換（emnp21kai_sdl2.wasm / .js）",
                "実機BIOS/ROMは不要（内蔵クリーンルームBIOSで起動）"])
iy = arrow(450, iy + 2)
# row
half = (iw - 12) // 2
h1 = inner_box(ix, iy, half, "font.bmp",
               ["東雲フォント（PD）から自作した",
                "PC-98用漢字フォント",
                "これがないと漢字が白い箱になる"])
h2 = inner_box(ix + half + 12, iy, half, "work.hdi.gz（16MB）",
               ["HDDイメージ。ブラウザ内で",
                "自動展開（251MB）"])
iy = max(h1, h2)
iy = arrow(450, iy + 2)
iy = inner_box(ix, iy, iw, "FreeDOS(98) ＋ 闘神都市Ⅱ（インストール済み）",
               ["AUTOEXEC.BATで自動起動。開いて20〜30秒でタイトル画面",
                "漢字表示・音楽・操作を実機確認済み"])

y = outer_y + outer_h + 24
rbox(M, y, CW, 96, BOX_BG)
text(M + 18, y + 14, "材料は全部公式・フリー", F_HEAD, ACCENT)
text(M + 18, y + 48, "ゲーム：アリスソフト アーカイブズ（配布フリー宣言）／ OS：FreeDOS(98)公式", F_SMALL, MUTED)
text(M + 18, y + 70, "エミュレータ：NP2kai（AZO234）／ フォント：東雲フォント（パブリックドメイン）", F_SMALL, MUTED)
y += 96 + 18
text(M, y, "セーブは差分（64KBブロック単位）だけIndexedDBに自動保存。タブを閉じても続きから（端末ごと）。", F_SMALL, MUTED)
y += 26
text(M, y, "2026-12-18 実装・実機確認済み／セーブ永続化は同日夜に追加", F_SMALL, MUTED)
y += 40

img = img.crop((0, 0, W, y * S))
out = "/home/hatch/workspace/your_files/toushin2-space-howto/diagram.png"
img.save(out)
print(out, img.size)
