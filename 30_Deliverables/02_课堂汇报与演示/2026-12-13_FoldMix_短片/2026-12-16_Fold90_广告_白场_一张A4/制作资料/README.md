# 《一张 A4》制作与复现

[成片 20 帧](关键帧.jpg) · [几何核验](几何核验.json) · [动作筛查](动作筛查.json) · [成片核验](成片核验.json) · [放映说明](../放映说明.md)

## 工具与输入

基于 `d1df469`，使用 Git LFS 拉取第四版广告拼装文件。原件路径与哈希见 [studio.py](studio.py) 和几何核验。合装脚本哈希按 LF 换行计算。工程脚本路径均相对本目录解析。

- 本次在 Windows 上用 Blender 5.3.0、Cycles、NVIDIA OptiX。视频 20 采样，4K 封面 48 采样。首尾停顿复用对应姿态，主镜实际渲染 F014–582。显卡、驱动、降噪器和编码器版本可能改变输出字节。
- 本地 Python 3.9.12，NumPy 2.0.2、SciPy 1.13.1、Pillow 11.2.1、Playwright 1.52.0，系统已安装 Chrome 或 Edge。FFmpeg 与 FFprobe 9.0.2 需可从命令行调用。系统需有 Noto Sans SC 可变字重 TTF，文件不入库。本次字体 SHA-256 为 `763146584cf0710223441356b4395e279021b0806c196614377a7a0174ae074a`。
- 在仓库外选空工作目录，预留约 5 GB。中断后先校验已有 PNG，再沿用同一版参数和工作目录续跑。同名视频帧存在时渲染器会跳过该帧。换参数时请另开目录。

## 从本目录运行

以下 PowerShell 命令使用 PATH 中的 Blender 和系统字体。根据本机情况调整 `$font` 及 Blender 可执行文件位置。输出到临时目录中的新文件夹，保留仓库放映版。

```powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ("fold90-" + [guid]::NewGuid())
$font = Join-Path $env:WINDIR "Fonts/NotoSansSC-VF.ttf"
$zip = "../../2026-12-16_Fold90_广告第四版_下次叫我/R4C_钢琴与拟音审听版/03_配乐工程与采样.zip"
$render = @("-b","--factory-startup","--disable-autoexec","--python-exit-code","1","-P")
blender @render sweep.py -- $work gate
if ($LASTEXITCODE) { throw "请检查几何核验结果" }
blender @render studio.py -- $work test 0 226 399 462 582
```

先查看 `test` 下的白场试帧。折平时镜头仍在高位，视线沿机身斜向后方。判断纸顶差值用终锁后的低机位 F582。确认纸顶高于机身、挡片和背板清晰后，再运行下列命令。

```powershell
blender @render studio.py -- $work film
if ($LASTEXITCODE) { throw "请检查视频帧" }
blender @render studio.py -- $work cover
if ($LASTEXITCODE) { throw "请检查封面" }
python score.py $zip "$work/music"
if ($LASTEXITCODE) { throw "请检查采样" }
python finish.py $work $font --output "$work/放映版"
if ($LASTEXITCODE) { throw "请检查压制输出" }
python verify.py "$work/放映版" "$work/music"
```

## 动作与核验范围

| 帧，零起算，含两端 | 动作 |
|---|---|
| 000–047 | 纸和整机同台，镜头从静置缓入 |
| 048–144 | Sprite Pro 连同 06B 前移后向右放下，06_V2 留机 |
| 154–192 | 床沿 Y 前移 46 mm |
| 203–287 | 两片 20C_V3 错开 17 帧，各竖直上提 26 mm 后才外移 |
| 288–331 | 双侧 M6 退出，螺母留槽 |
| 336–462 | 绕 (0, 55, 95) 的 X 轴转 −90°，两柱下沿与垫顶同在 Z = 100 mm |
| 475–538 | 沿 Y 前移 196 mm，滑台与 11 卡扣名义间隙 0.20 mm |
| 544–582 | M6 回到源文件的收折锁位 |
| 583–719 | 低机位静置，25 秒起淡入主句，随后品牌与底注落版 |

[screw.py](screw.py) 给出手拧件离散姿态。[sweep.py](sweep.py) 对 495 个动作帧逐帧筛查，包围盒各轴交叠超过 0.001 mm 时才做 BVH 表面相交检查。4,724 次候选测试保留起始配合面和源网格重叠记录。未检查刚性组内部或帧间连续扫掠。[studio.py](studio.py) 另对 720 帧检查取景与地面高度。

[score.py](score.py) 提供全部音符和演奏时间，按采样互相关的偏移量对齐双声道，混响、过采样限幅后输出 48 kHz 双声道母带与 AAC。[finish.py](finish.py) 以 Noto Sans SC 和官方透明底 PNG 落版，封面使用原生 3840 × 2160 渲染。联系表取自编码后的成片。

[verify.py](verify.py) 解码全部音画时间戳，检查黑帧、静止、静音、综合响度与真峰值。静态复用与缓入缓出低于检测阈值的区间分别记录。片尾的主句、标志和底注仅占小部分像素，全屏检测可能报静止。另从 F576 开始逐帧记录三个区域的平均灰度，核对各自的渐变与保持，再从 F582 起逐帧核对纸顶和机身轮廓。另开隔离浏览器环境，禁用网络、静音、原速播完本地 MP4。实际听感和现场投影效果留待放映设备确认。
