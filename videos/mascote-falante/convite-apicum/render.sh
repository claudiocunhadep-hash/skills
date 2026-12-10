cd "$(dirname "$0")"
mkdir -p quadros
PHOTO=$PWD/rostos/0000.png OUTFIT=camiseta ANIM=965 FALA=$PWD/fala.json F0=${F0:-0} \
  python3 ../../mascote-deputado/mascote3d.py $PWD/quadros/ 540 960 ${AMOSTRAS:-24} > render.log 2>&1
ffmpeg -v error -y -framerate 30 -i quadros/%04d.png -i voz.mp3 -filter_complex "[0]scale=1080:1920:flags=lanczos,format=yuv420p,subtitles=legenda.srt:force_style='FontName=DejaVu Sans,Fontsize=11,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=30',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='Conteúdo gerado com IA':fontsize=26:fontcolor=white@0.85:shadowcolor=black@0.5:shadowx=1:shadowy=1:x=w-tw-30:y=40[v];[1]adelay=600|600,apad,loudnorm=I=-14:TP=-1.5,aresample=48000[a]" -map "[v]" -map "[a]" -t 32.16 -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart convite-apicum.mp4
echo FIM
