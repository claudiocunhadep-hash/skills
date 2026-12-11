import json, subprocess, os, sys
d = sys.argv[1]; os.chdir(d)
falas = json.load(open("falas.json"))
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
inputs, filt = [], []
for i,(a,b,t) in enumerate(falas):
    mp3 = f"vozes/{i:02d}.mp3"
    subprocess.run(["edge-tts","--proxy",os.environ["HTTPS_PROXY"],"--voice","pt-BR-AntonioNeural","--rate","+8%","--text",t,"--write-media",mp3],check=True,capture_output=True)
    slot = (b-a) - 0.5 - (0.3 if i>0 else 0.2)
    L = dur(mp3); tempo = max(1.0, L/slot)
    print(f"{i:02d} slot={slot:.1f}s voz={L:.1f}s tempo={tempo:.2f}")
    inputs += ["-i", mp3]
    start = a + (0.3 if i>0 else 0.2)
    filt.append(f"[{i+1}:a]atempo={tempo:.3f},adelay={int(start*1000)}|{int(start*1000)}[v{i}]")
n=len(falas)
filt.append("".join(f"[v{i}]" for i in range(n))+f"amix=inputs={n}:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
subprocess.run(["ffmpeg","-y","-v","error","-i","src.mp4",*inputs,"-filter_complex",";".join(filt),"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-t","91","Lei_Ferry_na_Hora_Certa_narrado.mp4"],check=True)
print("ok")
