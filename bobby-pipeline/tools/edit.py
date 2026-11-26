# python3 edit.py config.json
# Bobby reel edit: speed K + pitch P (one rubberband pass), tape slowdowns with white flash,
# white flashes at scene cuts, vine boom, chin subtitles, top caption, music bed, loudnorm.
import json, sys, os, subprocess
cfg = json.load(open(sys.argv[1]))
D = os.path.dirname(os.path.abspath(sys.argv[1]))
TOOLS = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(TOOLS, '..', 'assets')
K, P = cfg.get('K', 1.3), cfg.get('P', 1.5)
SLF = 0.6                                  # slowdown factor (tape)
talk = os.path.join(D, cfg['talk'])
TD = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', talk],
                          capture_output=True, text=True).stdout)
SL = sorted(cfg.get('SL', []))

# pieces in talk time: (start, end, slowed?)
pieces, t = [], 0.0
for a, b in SL:
    if a > t: pieces.append((t, a, 1.0))
    m = (a + b) / 2
    pieces.append((a, m, 0.6)); pieces.append((m, b, 0.4167)); t = b
if t < TD: pieces.append((t, TD, 1.0))

def out(x):
    o = 0.0
    for a, b, s in pieces:
        r = K * s
        if x >= b: o += (b - a) / r
        else: o += max(0, x - a) / r; break
    return o
DO = out(TD)

# render captions
spec = [{'kind': 'top', 'text': cfg['top'], 'file': 'top.png'}] + \
       [{'kind': 'sub', 'text': c[0], 'file': f's{i}.png'} for i, c in enumerate(cfg['caps'])]
cd = os.path.join(D, 'caps'); os.makedirs(cd, exist_ok=True)
json.dump(spec, open(os.path.join(cd, 'spec.json'), 'w'))
subprocess.run(['node', os.path.join(TOOLS, 'render.js'), os.path.join(cd, 'spec.json'), cd], check=True)

ins = ['-i', talk, '-stream_loop', '-1', '-i', os.path.join(A, cfg.get('music', 'inst_loop.wav')),
       '-i', os.path.join(A, 'vineboom.mp3'), '-i', os.path.join(cd, 'top.png')]
for i in range(len(cfg['caps'])): ins += ['-i', os.path.join(cd, f's{i}.png')]
fc = []
n = len(pieces)
fc.append(f"[0:v]split={n}" + ''.join(f'[vi{i}]' for i in range(n)))
fc.append(f"[0:a]asplit={n}" + ''.join(f'[ai{i}]' for i in range(n)))
for i, (a, b, s) in enumerate(pieces):
    r = K * s
    fc.append(f"[vi{i}]trim={a:.3f}:{b:.3f},setpts=(PTS-STARTPTS)/{r}[v{i}]")
    tape = f",asetrate={int(48000*s)},aresample=48000" if s != 1.0 else ""
    fc.append(f"[ai{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
              f"rubberband=tempo={K}:pitch={P}:formant=preserved:pitchq=quality:transients=smooth:window=standard{tape}[a{i}]")
fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][vo_a]")
last = 'vc'
flashes = [out(x) for x in cfg.get('flash', [])] + [out(b) for a, b in SL if out(b) < DO - 0.3]
for j, ft in enumerate(sorted(flashes)):
    fc.append(f"color=c=white:s=1080x1920:r=30:d=0.44,format=rgba,fade=t=out:st=0.26:d=0.18:alpha=1,setpts=PTS+{ft:.3f}/TB[f{j}]")
    fc.append(f"[{last}][f{j}]overlay=0:0:eof_action=pass[fl{j}]"); last = f'fl{j}'
tu = cfg.get('top_until')
en = f":enable='lt(t,{out(tu):.3f})'" if tu is not None else ""
fc.append(f"[{last}][3:v]overlay=0:0{en}[tp]"); last = 'tp'
for i, (txt, a, b) in enumerate(cfg['caps']):
    fc.append(f"[{last}][{4+i}:v]overlay=0:0:enable='between(t,{out(a):.3f},{out(b)-0.001:.3f})'[c{i}]"); last = f'c{i}'
fc.append(f"[{last}]format=yuv420p[vout]")
# audio: voice + music + boom
mv = cfg.get('music_vol', 0.32)
fc.append(f"[1:a]aresample=48000,atrim=0:{DO:.3f},asetpts=PTS-STARTPTS,volume={mv}[mus]")
parts = ['[vo_a]', '[mus]']
for j, bt in enumerate(cfg.get('boom', [])):
    ms = int(out(bt) * 1000)
    fc.append(f"[2:a]aresample=48000,volume=0.9,adelay={ms}|{ms}[bm{j}]"); parts.append(f'[bm{j}]')
fc.append(''.join(parts) + f"amix=inputs={len(parts)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[aout]")
o = os.path.join(D, cfg['out'])
subprocess.run(['ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-t', f'{DO:.3f}', o], check=True)
print('done', o, 'dur', round(DO, 2), 'flashes', [round(x, 2) for x in sorted(flashes)],
      'boom', [round(out(b), 2) for b in cfg.get('boom', [])])
