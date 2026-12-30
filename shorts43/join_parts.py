# render/part/seg_SS_a-b.mp4 조각들이 다 오면 이어서 render/fix/seg_SS.mp4 로.  usage: python join_parts.py
import glob, os, re, subprocess, collections, shutil
R = glob.glob('/mnt/project-files/43편*/render')[0]
want = collections.defaultdict(list)
for l in open(glob.glob('/mnt/project-files/43편*/work/렌더팩/order_main.txt')[0]):
    m = re.match(r'(\d+)_(\d+)-(\d+)\.', l)
    if m: want[int(m[1])].append((int(m[2]), int(m[3])))
for s, L in sorted(want.items()):
    ps = [f'{R}/part/seg_{s:02d}_{a}-{b}.mp4' for a, b in sorted(L)]
    miss = [os.path.basename(p) for p in ps if not os.path.exists(p)]
    if miss: print(s, '기다림', miss); continue
    o = f'/tmp/join_{s}.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y'] + sum((['-i', p] for p in ps), []) + ['-filter_complex', f'concat=n={len(ps)}:v=1', '-r', '24', '-c:v', 'libx264', '-crf', '8', '-preset', 'fast', '-pix_fmt', 'yuv444p', o]
    subprocess.run(cmd, check=True)
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', o], capture_output=True, text=True).stdout)
    assert n == max(b for a, b in L), (s, n)
    shutil.copy(o, f'{R}/fix/seg_{s:02d}.mp4'); print(s, '이음', n)
