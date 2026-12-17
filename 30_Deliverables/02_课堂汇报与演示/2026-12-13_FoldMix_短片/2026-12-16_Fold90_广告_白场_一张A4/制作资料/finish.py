"""白场调色后输出。python finish.py work-dir font-file [--preview]"""
import argparse
import json
import subprocess
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
LOGO = (HERE.parents[2] / '2026-12-13_FoldMix_品牌主视觉' /
        '第四轮_LayerSpring3D_Fold90' / '01_双语标志' / 'PNG' / '07_折印_Fold90_Ink.png')
FRAMES = [0,66,99,144,192,226,249,287,306,331,377,399,432,462,506,538,564,582,622,685]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('work', type=Path)
ap.add_argument('font', type=Path, help='Noto Sans SC variable TrueType')
ap.add_argument('--preview', action='store_true')
ap.add_argument('--output', type=Path, help='Directory for a fresh reconstruction')
args = ap.parse_args()
OUT = (args.output or HERE.parent).resolve()
ASSETS = OUT / '制作资料'
ASSETS.mkdir(exist_ok=True,parents=True)
MASTER = OUT / '01_折印_一张A4_30s_横版.mp4'
COVER = OUT / '02_一张A4_3840x2160.jpg'
CONTACT = ASSETS / '关键帧.jpg'
work = args.work.resolve()

def font(size, weight):
    f = ImageFont.truetype(str(args.font),size)
    f.set_variation_by_axes([weight])
    return f

def line(txt, size, weight, color, scale, track):
    # 超采样后缩至目标像素；按实际墨迹框居中。
    a = 3*scale
    f = font(size*a,weight)
    tile = Image.new('RGBA',(size*a*(len(txt)+2),size*a*2))
    canvas = ImageDraw.Draw(tile)
    x = a
    for c in txt:
        canvas.text((x,0),c,font=f,fill=color)
        x += f.getlength(c)+track*a
    tile = tile.crop(tile.getbbox())
    return tile.resize((round(tile.width/3),round(tile.height/3)),Image.Resampling.LANCZOS)

@lru_cache(None)
def lettering(scale):
    claim = line('比一张 A4 纸还矮。',78,535,'#141819',scale,.5)
    logo = Image.open(LOGO).convert('RGBA')
    logo = logo.resize((248*scale,round(248*scale*logo.height/logo.width)),Image.Resampling.LANCZOS)
    note = line('产品设计示意 · 手动折展',25,410,'#676b6e',scale,1.)
    return [(claim,966,208,600,622),(logo,960,323,631,651),(note,960,993,631,657)]

def title(pic,frame):
    scale = pic.width//1920
    out = pic.copy()
    for tile,x,y,start,end in lettering(scale):
        if frame<=start:
            continue
        t = min(1,(frame-start)/(end-start))
        opacity = t*t*(3-2*t)
        alpha = tile.getchannel('A').point(lambda v: round(v*opacity))
        out.paste(tile, (round(x*scale-tile.width/2),round(y*scale-tile.height/2)), alpha)
    return out

def load(f,kind='film'):
    with Image.open(work/kind/f'{f:04d}.png') as im:
        assert im.size == ((1920,1080) if kind=='film' else (3840,2160))
        return im.convert('RGB')

def master():
    # 视觉只来自一个三维镜头。仅在静止段复用两端姿态。
    first,last = load(14),load(582)
    cmd = ['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo',
           '-pix_fmt','rgb24','-s','1920x1080','-framerate','24','-i','pipe:0',
           '-i',str(work/'music'/'sound.m4a'),'-map','0:v:0','-map','1:a:0',
           '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p',
           '-c:v','libx264','-preset','slow','-crf','13','-maxrate','11500k',
           '-bufsize','14000k','-g','48','-threads','8','-profile:v','high',
           '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
           '-video_track_timescale','24000','-c:a','copy','-movflags','+faststart',str(MASTER)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for f in range(720):
            pic = first if f<=14 else load(f) if f<582 else last
            if f>600:
                pic = title(pic,f)
            proc.stdin.write(pic.tobytes())
        proc.stdin.close()
        if proc.wait()!=0:
            raise RuntimeError('FFmpeg did not finish')
    assert MASTER.stat().st_size < 50_000_000
    title(load(582,'cover'),719).save(COVER,quality=97,subsampling=0,optimize=True)
    geometry = json.loads((work/'geometry.json').read_text(encoding='utf8'))
    def clean(x):
        if isinstance(x, list):
            return [clean(v) for v in x]
        if isinstance(x, dict):
            return {k:clean(v) for k,v in x.items()}
        return round(x,5) if isinstance(x,float) else x
    text = json.dumps(clean(geometry),ensure_ascii=False,indent=2)+'\n'
    (ASSETS/'几何核验.json').write_bytes(text.encode('utf8'))
    sweep = (work/'sweep.json').read_text(encoding='utf8')
    (ASSETS/'动作筛查.json').write_bytes(sweep.encode('utf8'))

def contact():
    # 从最终 MP4 解码指定帧，避免误用试拍图或干净版。
    expr = '+'.join(f'eq(n\\,{i})' for i in FRAMES)
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(MASTER),'-an',
            '-vf',f'select={expr},scale=592:333:flags=lanczos:in_color_matrix=bt709',
            '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
    stride = 592*333*3
    assert len(raw)==stride*len(FRAMES)
    board = Image.new('RGB',(2496,2052),'white')
    pen = ImageDraw.Draw(board)
    dark = '#141819'
    pen.text((40,36),'一张 A4',font=font(50,585),fill=dark)
    pen.text((2456,66),'FOLD90     /     00:30     /     24 FPS',font=font(25,540),fill=dark,anchor='rm')
    for i,f in enumerate(FRAMES):
        thumb = Image.frombytes('RGB',(592,333),raw[i*stride:(i+1)*stride])
        x,y = 40+i%4*608,134+i//4*380
        board.paste(thumb,(x,y))
        pen.text((x,y+338),f'F{f:03d}',font=font(19,550),fill=dark)
        pen.text((x+592,y+338),f'{f//24:02d}  +  {f%24:02d}',font=font(19,410),
                 fill='#626769',anchor='ra')
    board.save(CONTACT,quality=94,subsampling=0,optimize=True)

if __name__=='__main__':
    if args.preview:
        title(load(582),719).save(work/'title.png')
    else:
        master()
        contact()
