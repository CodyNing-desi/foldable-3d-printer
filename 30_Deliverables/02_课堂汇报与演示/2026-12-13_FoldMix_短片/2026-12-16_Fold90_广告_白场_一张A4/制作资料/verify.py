"""《一张 A4》落盘验收。python verify.py <交付目录> <含 master.wav 的工作目录>

需要 FFmpeg / FFprobe 9、Pillow、Playwright 与已安装的 Google Chrome
或 Microsoft Edge。仅本地解码，浏览器离线静音播放，结果不代表人工听审。
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

from PIL import Image
from playwright.sync_api import sync_playwright, Error as PlaywrightError

FPS, SECONDS, HZ = 24, 30, 48000
N = FPS * SECONDS
VF = 'blackdetect=d=0.10:pix_th=0.03:pic_th=0.996,freezedetect=n=-55dB:d=0.30'
AF = 'ebur128=peak=true:framelog=verbose,silencedetect=n=-53dB:d=0.40'
# 零起算，右端不含。检测容差仅用于临近边界的亚像素缓入缓出及压缩噪声。
HOLDS = [(0, 15, '展开静置'), (582, 601, '收折高度对比'), (622, 632, '主文案定格'), (657, 720, '落版停留')]
# 精确复用与低于检测阈值的缓动分别记载。
NEAR_STILL = [(0, 37, '镜头由静置缓入，F15 后有亚像素运动'),
              (574, 720, '终锁减速后机位固定，局部淡入由 outro 分区逐帧另测')]
TOLERANCE = 3
QUIET = [(0, 0.8, '首音前'), (29, 30.02, '钢琴尾音衰减')]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jpeg(path):
    with Image.open(path) as im:
        im.load()
        if im.format != 'JPEG':
            raise ValueError('Expected JPEG')
        return list(im.size)


def probe(file, entries):
    cmd = ['ffprobe', '-v', 'error', '-show_entries', entries, '-of', 'json', file]
    return json.loads(subprocess.check_output(cmd))


def play(file, work):
    """Play the delivered file from start to ended in an isolated offline context."""
    with sync_playwright() as api, tempfile.TemporaryDirectory(dir=work) as tmp:
        for channel in ('chrome', 'msedge'):
            try:
                browser = api.chromium.launch(channel=channel, headless=True,
                                              args=['--mute-audio', '--disable-background-networking'])
                break
            except PlaywrightError:
                if channel == 'msedge':
                    raise
        try:
            stub = Path(tmp) / 'check.html'
            stub.write_text('<!doctype html><video muted playsinline></video>', encoding='utf-8')
            page = browser.new_page(offline=True)
            page.goto(stub.resolve().as_uri())
            data = page.evaluate("""src => new Promise(resolve => {
                const v = document.querySelector("video");
                let seeks = 0;
                const finish = why => {
                    const q = v.getVideoPlaybackQuality();
                    resolve({reason:why, end:v.ended, time:v.currentTime,
                        duration:v.duration, width:v.videoWidth, height:v.videoHeight,
                        decoded:v.webkitDecodedFrameCount, total:q.totalVideoFrames,
                        dropped:q.droppedVideoFrames, seeks, muted:v.muted,
                        offline:!navigator.onLine, error:v.error?.code || 0});
                };
                v.addEventListener("seeking", () => {seeks++});
                v.onended = () => finish("ended");
                v.onerror = () => finish("error");
                setTimeout(() => finish("timeout"), 60000);
                v.muted = true;
                v.preload = "auto";
                v.oncanplaythrough = () => {
                    v.oncanplaythrough = null;
                    setTimeout(() => v.play().catch(() => finish("rejected")), 250);
                };
                v.src = src;
            })""", file.resolve().as_uri())
            data.update(engine=channel, version=browser.version,
                        mode='headless offline file URI, muted, 1x, entire playback')
            ok = (data['end'] and data['time'] == data['duration'] == SECONDS
                  and data['decoded'] == N and data['muted'] and data['offline']
                  and not data['seeks'] and not data['error']
                  and not data['dropped'] and data['total'] == N)
            data['status'] = 'PASS' if ok else 'FAIL'
            return data
        finally:
            browser.close()


def classify(start, end, windows, tolerance=0):
    return next((name for lo, hi, name in windows
                 if lo - tolerance <= start and end <= hi + tolerance), None)


def events(log, kind):
    """Pair intervals, closing an unpaired EOF freeze at exactly 30 s."""
    result = []
    start = None
    for side, time in re.findall(kind + r'_(start|end):\s*([0-9.e+-]+)', log):
        if side == 'start':
            start = float(time)
        else:
            if start is None:
                raise ValueError('Missing start for ' + kind)
            result.append((start, float(time)))
            start = None
    if start is not None:
        result.append((start, SECONDS))
    data = []
    for lo, hi in result:
        label = None
        if kind == 'freeze':
            label = classify(lo * FPS, hi * FPS, NEAR_STILL, TOLERANCE + 1e-4)
        elif kind == 'silence':
            label = classify(lo, hi, QUIET)
        data.append(dict(type=kind, start_s=lo, end_s=hi, intentional=label))
    return data


def signals(file):
    # An unresampled 24 fps stream goes through both detectors before reduction.
    cmd = ['ffmpeg', '-hide_banner', '-nostats', '-xerror', '-i', file,
           '-map', '0:v:0', '-vf', VF + ',scale=320:180:flags=area,format=gray',
           '-fps_mode', 'passthrough', '-f', 'rawvideo', 'pipe:1',
           '-map', '0:a:0', '-af', AF, '-f', 'null', '-']
    result = subprocess.run(cmd, capture_output=True, check=True)
    log = result.stderr.decode('utf-8', errors='replace')
    lufs = float(re.findall(r'I:\s*(-?[\d.]+)\s*LUFS', log)[-1])
    peak = float(re.findall(r'Peak:\s*(-?[\d.]+)\s*dBFS', log)[-1])
    visual = events(log, 'black') + events(log, 'freeze')
    quiet = events(log, 'silence')
    dark, same, blank = [], [], []
    size = 320 * 180
    raw = result.stdout
    if len(raw) % size:
        raise ValueError('Incomplete decoded frame')
    prev = None
    for i in range(len(raw) // size):
        thumb = raw[i*size:(i+1)*size]
        if max(thumb) < 8:
            dark.append(i)
        if min(thumb) > 240:
            blank.append(i)
        if prev == thumb:
            same.append(i)
        prev = thumb
    return dict(filters=[VF, AF], LUFS=lufs, true_peak_dbfs=peak, true_peak_unit='dBTP',
                black_or_freeze=visual, silence_events=quiet,
                unexpected_visual=[x for x in visual if not x['intentional']],
                unexpected_silence=[x for x in quiet if not x['intentional']],
                thumbnail_count=len(raw) // size, black_thumbnails=dark,
                white_thumbnails=blank, identical_consecutive_thumbnails=same,
                intentional_holds_frames_half_open=HOLDS, near_still_frames_half_open=NEAR_STILL,
                freeze_tolerance_frames=TOLERANCE,
                intentional_quiet_seconds=QUIET)


def outro(file):
    """复查全屏冻结检测不敏感的局部淡入，并实测编码后纸顶与机身上沿。"""
    import numpy as np
    cmd = ['ffmpeg','-v','error','-ss','24','-i',file,'-an','-vf','format=gray',
           '-f','rawvideo','pipe:1']
    regions = {'claim':(140,270,600,1320,600,622,26),
               'logo':(297,350,805,1110,631,651,36),
               'footnote':(962,1022,738,1182,631,657,5)}
    levels = {k:[] for k in regions}
    gaps = []
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        for f in range(576,720):
            frame = np.frombuffer(proc.stdout.read(1080*1920),np.uint8).reshape(1080,1920)
            for name,(y,z,x,w,*_) in regions.items():
                levels[name].append(round(float(frame[y:z,x:w].mean()),3))
            if f>=582:
                paper = int(np.flatnonzero(frame[410:670,200:550].mean(1)<232)[0])+410
                top = int(np.flatnonzero((frame[410:670,790:1610]<150).sum(axis=1)>5)[0])+410
                gaps.append(top-paper)
        if proc.wait()!=0:
            raise RuntimeError('Cannot decode end card')
    data = {'first_frame':576, 'paper_top_y_last':paper, 'product_top_y_last':top,
            'min_encoded_gap_px_from_F582':min(gaps),'max_encoded_gap_px_from_F582':max(gaps)}
    ok = min(gaps)>30
    for name,(y,z,x,w,start,end,minimum) in regions.items():
        vec=np.array(levels[name])
        ramp=vec[start-576:end-575]
        change=float(ramp[0]-ramp[-1])
        passed = (change>minimum and np.diff(ramp).max()<0.35 and
                  np.count_nonzero(np.diff(ramp)<-.05)>len(ramp)*.60 and
                  np.ptp(vec[:start-575])<.40 and np.ptp(vec[end-576:])<.40)
        data[name] = dict(rect_xyxy=[x,y,w,z],fade_frames=[start,end],gray=levels[name],
                          pass_fade=bool(passed))
        ok = ok and passed
    data['status']='PASS' if ok else 'FAIL'
    return data


def timeline(file):
    info = probe(file, 'format=duration:stream=codec_type,codec_name,width,height,pix_fmt,'
                 'r_frame_rate,avg_frame_rate,duration,time_base,color_space,color_transfer,'
                 'color_primaries,nb_frames,sample_rate,channels,start_pts:'
                 'frame=media_type,pts,duration,nb_samples')
    streams = info['streams']
    (v,) = [t for t in streams if t['codec_type'] == 'video']
    (a,) = [t for t in streams if t['codec_type'] == 'audio']
    vf = [f for f in info['frames'] if f['media_type'] == 'video']
    af = [f for f in info['frames'] if f['media_type'] == 'audio']
    vt, at = Fraction(v['time_base']), Fraction(a['time_base'])
    video_bad = [i for i, f in enumerate(vf) if f['pts'] * vt != Fraction(i, FPS)
                 or f['duration'] * vt != Fraction(1, FPS)]
    audio_bad, samples = [], 0
    for i, f in enumerate(af):
        if f['pts'] * at != Fraction(samples, HZ) or f['duration'] * at != Fraction(f['nb_samples'], HZ):
            audio_bad.append(i)
        samples += f['nb_samples']
    return dict(video=v, audio=a, stream_count=len(streams), duration=info['format']['duration'],
                decoded_frames=len(vf), pts_discontinuities=video_bad,
                decoded_video_pts_ticks=[f['pts'] for f in vf],
                decoded_audio_pts_ticks=[f['pts'] for f in af],
                decoded_audio_samples=samples, audio_pts_discontinuities=audio_bad)


def check(delivery, work):
    (film,) = delivery.glob('*.mp4')
    (cover,) = delivery.glob('*.jpg')
    assets = delivery / '制作资料'
    contact = assets / '关键帧.jpg'
    geo = assets / '几何核验.json'
    wav = work / 'master.wav'
    (pcm,) = probe(wav, 'stream=duration_ts,time_base,bits_per_sample,channels,sample_rate,codec_name')['streams']
    frames = Fraction(pcm['time_base']) * pcm['duration_ts'] * int(pcm['sample_rate'])
    master = [int(frames), int(pcm['sample_rate']), pcm['bits_per_sample'] // 8, pcm['channels']]
    data = dict(stage='on-disk', file=film.name, bytes=film.stat().st_size, sha256=sha(film),
                cover_sha256=sha(cover), cover_size=jpeg(cover), contact_sha256=sha(contact),
                contact_size=jpeg(contact), geometry_sha256=sha(geo),
                geometry=json.loads(geo.read_text(encoding='utf-8-sig')),
                wav_sha256=sha(wav), master_wav_frames_hz_bytes_channels=master,
                listening='未人工听审。音频仅作本地信号检查，浏览器静音。',
                ffmpeg=subprocess.check_output(['ffmpeg', '-version']).decode().splitlines()[0])
    sweep = json.loads((assets/'动作筛查.json').read_text(encoding='utf-8-sig'))
    data['sweep_sha256'] = sha(assets/'动作筛查.json')
    data['keyframes'] = [0,66,99,144,192,226,249,287,306,331,377,399,432,462,506,538,564,582,622,685]
    data['motif_seconds'] = [25.0,25.61,26.32]
    data['manual_boundary'] = '演示为离散帧。未校验连续螺钉退出、夹紧力或实际装配。'
    data.update(timeline(film))
    data.update(signals(film))
    data['outro'] = outro(film)
    v, a = data['video'], data['audio']
    checks = {
        'end_card': data['outro']['status']=='PASS',
        'motion': not sweep['unexpected'] and sweep['max_vertex_deviation_mm']<.001,
        'A4': data['geometry']['paper_gap_mm']>15 and data['geometry']['stowed']['paper_over_product_px_1080p']>30,
        'framing': min(data['geometry']['min_LTRB_px'])>48 and data['geometry']['frames_checked']==N,
        'strict_size': data['bytes'] < 50_000_000,
        'cover_4k': data['cover_size'] == [3840, 2160],
        'duration': all(Fraction(s['duration']) == SECONDS for s in (v, a, data)),
        'streams': data['stream_count'] == 2 and v['codec_name'] == 'h264' and a['codec_name'] == 'aac',
        'picture': v['width'] >= 1920 and v['height'] * 16 == v['width'] * 9 and v['pix_fmt'] == 'yuv420p',
        'cadence': Fraction(v['r_frame_rate']) == Fraction(v['avg_frame_rate']) == FPS,
        'frames': data['thumbnail_count'] == data['decoded_frames'] == int(v['nb_frames']) == N,
        'video_pts': not data['pts_discontinuities'],
        'audio_pts': not data['audio_pts_discontinuities'] and data['decoded_audio_samples'] == HZ * SECONDS,
        'audio_format': int(a['sample_rate']) == HZ and a['channels'] == 2,
        'master': pcm['codec_name'] == 'pcm_s24le' and master == [HZ * SECONDS, HZ, 3, 2],
        'loudness': abs(data['LUFS'] + 16) <= 0.5,
        'true_peak': data['true_peak_dbfs'] <= -2,
        'black_freeze': not data['unexpected_visual'] and not data['black_thumbnails'] and not data['white_thumbnails'],
        'quiet': not data['unexpected_silence'],
    }
    data['signal_checks'] = 'PASS' if all(checks.values()) else 'FAIL'
    b = data['browser'] = play(film, work)
    checks['offline'] = b['status'] == 'PASS' and (b['width'], b['height']) == (v['width'], v['height'])
    checks['same_file'] = data['sha256'] == sha(film)
    data['checks'] = checks
    data['status'] = 'PASS' if all(checks.values()) else 'FAIL'
    text = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    if re.search(r'(?<!\w)[a-zA-Z]:[\\/]|/(?:Users|home)/', text):
        raise ValueError('Unexpected local path in report')
    (assets / '成片核验.json').write_bytes(text.encode('utf-8'))
    for name in ('status', 'LUFS', 'true_peak_dbfs', 'black_or_freeze', 'silence_events', 'browser'):
        print(name, data[name])
    print('Failed checks', [k for k, ok in checks.items() if not ok])
    return int(data['status'] != 'PASS')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('delivery', type=Path)
    parser.add_argument('work', type=Path)
    args = parser.parse_args()
    raise SystemExit(check(args.delivery, args.work))
