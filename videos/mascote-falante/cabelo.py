"""Arruma o cabelo do recorte: tira o tufo de um lado só e põe o cabelo comprido
penteado pra trás, caindo dos dois lados até a nuca. Gera cabeca_cabelo.png."""
import numpy as np
from PIL import Image, ImageFilter

AQUI = __file__.rsplit('/', 1)[0]
im = Image.open(AQUI + '/../mascote-deputado/cabeca_foto5.png').convert('RGBA')
S = 4
big = im.resize((im.width * S, im.height * S), Image.LANCZOS)
A = np.asarray(big).astype(np.float32).copy()
H, W = A.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / S

# 1) apaga o tufo abaixo da orelha direita
lum = A[..., :3].mean(-1)
tufo = ((xx > 178) & (yy > 163) | (xx > 199) & (yy > 148)) & (lum < 75)
tufo |= (xx > 192) & (yy > 175) | (xx > 176) & (yy > 188) & (lum < 110) | (xx > 170) & (yy > 208)
A[..., 3] = np.where(tufo, 0, A[..., 3])

# 2) massa de cabelo atrás da cabeça, simétrica, mais larga embaixo (cai até a nuca)
cx = 120.0
def meia_larg(y):  # meia largura da massa em cada altura
    return np.interp(y, [40, 70, 110, 150, 180, 200, 214], [60, 90, 97, 98, 92, 78, 50])
fundo = np.interp(xx, [20, 60, 120, 180, 220], [214, 226, 228, 226, 214])
dx = np.abs(xx - cx) / meia_larg(yy)
rng = np.random.default_rng(3)
# fios: ruído só na horizontal, esticado na vertical, com leve ondulação
ruido = rng.random(W).astype(np.float32)
ruido = np.convolve(ruido, np.ones(5) / 5, 'same')
onda = 3 * S * np.sin(yy / 9.0 + xx / 25.0) + S * np.sign(xx - 120) * np.clip(yy - 140, 0, None) * 0.6
ix = np.clip((xx * S + onda).astype(int), 0, W - 1)
fio = ruido[ix]
base = np.array([16, 12, 11], np.float32)
brilho = np.array([70, 58, 52], np.float32)
cor = base + (brilho - base) * (np.clip((fio - 0.45) * 3, 0, 1) * 0.55)[..., None]
# pontas irregulares embaixo
# volume único e arredondado, penteado pra trás: afina embaixo, sem mechas soltas
alfa = np.clip((1.0 - dx) * 6, 0, 1) * np.clip((yy - 40) / 12, 0, 1) * np.clip((216 - yy) / 6, 0, 1)
sombra = 1 - 0.45 * np.clip((yy - 150) / 60, 0, 1)            # embaixo fica atrás da cabeça: mais escuro
cor = cor * sombra[..., None]
cab = np.dstack([cor, alfa[..., None] * 255])
cab_img = Image.fromarray(cab.clip(0, 255).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(0.8 * S))

# 3) cabelo atrás, rosto por cima
out = cab_img.copy()
out.alpha_composite(Image.fromarray(A.clip(0, 255).astype(np.uint8), 'RGBA'))
out = out.resize((im.width, im.height), Image.LANCZOS)
out.save(AQUI + '/cabeca_cabelo.png')
print('ok', out.size)
