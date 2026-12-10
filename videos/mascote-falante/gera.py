"""Mascote falante do deputado: voz -> boca/piscar por quadro -> rostos + legenda + render.sh.
Uso: python3 gera.py "texto da fala" [nome]"""
import json, os, re, subprocess, sys
import numpy as np
from rosto import rosto

AQUI = os.path.dirname(os.path.abspath(__file__))
TEXTO = sys.argv[1]
NOME = sys.argv[2] if len(sys.argv) > 2 else 'fala'
FPS, INICIO = 30, 0.6
D = os.path.join(AQUI, NOME); os.makedirs(D + '/rostos', exist_ok=True); os.chdir(D)
open('texto.txt', 'w').write(TEXTO)
if not os.path.exists('voz.mp3'):
    subprocess.run(['edge-tts', '--proxy', os.environ['HTTPS_PROXY'], '--voice', 'pt-BR-AntonioNeural',
                    '--rate', '+5%', '--text', TEXTO, '--write-media', 'voz.mp3'], check=True)
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voz.mp3', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                 capture_output=True, check=True).stdout, np.float32)
hop = 16000 // FPS
rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
T = INICIO + len(a) / 16000 + 1.2; N = int(np.ceil(T * FPS))
boca = np.zeros(N); o = int(INICIO * FPS); boca[o:o + len(rms)] = rms[:N - o]
boca = np.clip(boca / np.percentile(rms[rms > 0.01], 90), 0, 1)
sm = np.zeros(N); v = 0
for i in range(N):  # abre rápido, fecha um pouco mais devagar (como o bico dos guarás)
    v = boca[i] if boca[i] > v else v * 0.5 + boca[i] * 0.5; sm[i] = v
sm = np.where(sm < 0.08, 0, sm)
rng = np.random.default_rng(7); pisca = np.zeros(N); f = 25
while f < N - 4:
    for k, p in enumerate((0.5, 1, 1, 0.5)): pisca[f + k] = p
    f += int(rng.integers(70, 130))
for i in range(N):
    rosto(float(sm[i]), float(pisca[i])).save('rostos/%04d.png' % i)
json.dump({'rostos': os.path.join(D, 'rostos/%04d.png'), 'boca': [round(float(x), 3) for x in sm]}, open('fala.json', 'w'))
# legenda: pedaços de ~4 palavras, tempo proporcional às letras
nz = np.where(rms > 0.01)[0]; a0 = INICIO + nz[0] / FPS; a1 = INICIO + nz[-1] / FPS
ch, cur = [], []
for x in TEXTO.split():
    cur.append(x)
    if len(' '.join(cur)) >= 22 or re.search(r'[,.!?]$', x) and len(' '.join(cur)) >= 10: ch.append(' '.join(cur)); cur = []
if cur: ch.append(' '.join(cur))
tot = sum(map(len, ch)); s = a0; srt = []
for c in ch:
    e = s + (a1 - a0) * len(c) / tot; srt.append((s, e, c)); s = e
fmt = lambda x: '%02d:%02d:%02d,%03d' % (x // 3600, x % 3600 // 60, x % 60, round((x % 1) * 1000) % 1000)
open('legenda.srt', 'w').write('\n'.join(f'{i + 1}\n{fmt(s)} --> {fmt(e)}\n{c}\n' for i, (s, e, c) in enumerate(srt)))
open('render.sh', 'w').write(f'''cd "$(dirname "$0")"
mkdir -p quadros
PHOTO=$PWD/rostos/0000.png OUTFIT=camiseta ANIM={N} FALA=$PWD/fala.json F0=${{F0:-0}} \\
  python3 ../../mascote-deputado/mascote3d.py $PWD/quadros/ 540 960 ${{AMOSTRAS:-24}} > render.log 2>&1
ffmpeg -v error -y -framerate 30 -i quadros/%04d.png -i voz.mp3 -filter_complex "[0]scale=1080:1920:flags=lanczos,format=yuv420p,subtitles=legenda.srt:force_style='FontName=DejaVu Sans,Fontsize=11,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=30',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='Conteúdo gerado com IA':fontsize=26:fontcolor=white@0.85:shadowcolor=black@0.5:shadowx=1:shadowy=1:x=w-tw-30:y=40[v];[1]adelay={int(INICIO * 1000)}|{int(INICIO * 1000)},apad,loudnorm=I=-14:TP=-1.5,aresample=48000[a]" -map "[v]" -map "[a]" -t {T:.2f} -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {NOME}.mp4
echo FIM
''')
print('quadros', N, 'duracao', round(T, 2))
