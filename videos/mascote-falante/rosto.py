"""Rosto falante do mascote: abre a boca (queixo desce) e pisca, sobre o recorte da foto.
rosto(abre 0..1, pisca 0..1) -> imagem RGBA (2x a resolução do recorte)."""
import numpy as np
from PIL import Image

S = 2  # fator de ampliação
_src = Image.open(__file__.rsplit('/', 1)[0] + '/../mascote-deputado/cabeca_foto5.png').convert('RGBA')
_src = _src.resize((_src.width * S, _src.height * S), Image.LANCZOS)
BASE = np.asarray(_src).astype(np.float32)
from PIL import ImageFilter
BLUR = np.asarray(_src.filter(ImageFilter.GaussianBlur(3 * S))).astype(np.float32)
H, W = BASE.shape[:2]
# pontos no recorte original (240x235)
BOCA_X, BOCA_Y, BOCA_MEIA = 107 * S, 177 * S, 24 * S   # centro e meia largura da boca
QUEDA = 9 * S                                           # queda máxima do queixo
OLHOS = [(75 * S, 122 * S, 12 * S, 6 * S), (129 * S, 120 * S, 12 * S, 6 * S)]  # cx, cy, rx, ry

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def _bilinear(img, sx, sy):
    sx = np.clip(sx, 0, W - 1.001); sy = np.clip(sy, 0, H - 1.001)
    x0 = sx.astype(int); y0 = sy.astype(int); fx = (sx - x0)[..., None]; fy = (sy - y0)[..., None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy)
            + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)


def rosto(abre=0.0, pisca=0.0):
    img = BASE
    # ---- boca: tudo abaixo da linha dos lábios desce, mais no centro e nada nas bochechas
    u = np.clip(np.abs(xx - BOCA_X) / BOCA_MEIA, 0, 1)
    w = 0.5 + 0.5 * np.cos(np.pi * u)                    # 1 no centro, 0 nos cantos
    d = abre * QUEDA * w
    # abaixo do queixo a queda some devagar (para a silhueta acompanhar)
    linha = BOCA_Y - 2.5 * S * u ** 2                    # sorriso: cantos mais altos
    sy = np.where(yy > linha, yy - d, yy)
    out = _bilinear(img, xx, sy)
    # borda suave do interior (0..1)
    a_top = np.clip(yy - linha + 0.5, 0, 1); a_bot = np.clip(linha - sy + 0.5, 0, 1)
    alfa = (a_top * a_bot * np.clip(w * 6, 0, 1))
    dentro = alfa > 0
    if dentro.any():
        prof = np.clip((yy - linha) / np.maximum(d, 1e-3), 0, 1)       # 0 em cima, 1 embaixo
        cor = np.zeros((H, W, 4), np.float32)
        escuro = np.array([52, 16, 14, 255], np.float32); lingua = np.array([150, 60, 58, 255], np.float32)
        dente = np.array([205, 195, 182, 255], np.float32)
        c = escuro + (lingua - escuro) * np.clip((prof - 0.65) / 0.35, 0, 1)[..., None] * 0.7
        tem_dente = (yy - linha < 2.2 * S * w) & (u < 0.7)
        c = np.where(tem_dente[..., None], dente * 0.7 + c * 0.3, c)
        sombra = 1 - 0.35 * (1 - w)[..., None]
        cor = c * np.concatenate([sombra.repeat(3, -1), np.ones_like(sombra)], -1)
        cor[..., 3] = out[..., 3]
        out = out + (cor - out) * alfa[..., None]
    # ---- piscar: a pálpebra de cima (pele acima do olho) desce
    if pisca > 0:
        for cx, cy, rx, ry in OLHOS:
            topo = cy - ry
            y0, y1 = int(topo - 3 * S), int(cy + ry + 2)
            x0, x1 = int(cx - rx - 2), int(cx + rx + 2)
            sub_y = yy[y0:y1, x0:x1]; sub_x = xx[y0:y1, x0:x1]
            r2 = ((sub_x - cx) / rx) ** 2 + ((sub_y - cy) / ry) ** 2
            a_el = np.clip((1.25 - r2) / 0.35, 0, 1)
            borda = topo + pisca * 2 * ry * (1 - 0.3 * ((sub_x - cx) / rx) ** 2)
            a = a_el * np.clip(borda - sub_y + 0.5, 0, 1)
            pele = _bilinear(BLUR, sub_x, np.full_like(sub_y, topo - 2 * S)) * 0.92
            pele[..., 3] = 255
            reg = out[y0:y1, x0:x1]
            reg = reg + (pele - reg) * a[..., None]
            cil = a_el * np.clip(1 - np.abs(sub_y - borda) / (0.9 * S), 0, 1) * min(1, pisca * 1.5)
            reg = reg + (np.array([35, 22, 18, 255], np.float32) - reg) * (cil * 0.7)[..., None]
            out[y0:y1, x0:x1] = reg
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    import sys
    tiles = [rosto(a, p) for a, p in ((0, 0), (0.5, 0), (1, 0), (0, 1))]
    t = Image.new('RGBA', (W * 4, H), (255, 255, 255, 255))
    for i, im in enumerate(tiles):
        t.alpha_composite(im, (i * W, 0))
    t.save(sys.argv[1] if len(sys.argv) > 1 else 'teste_rosto.png')
