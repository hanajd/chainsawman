# 朝与夜 · chainsawman

**[打开朝与夜在线工作台](https://hanajd.github.io/chainsawman/)** · 桌面 Chrome 或 Edge 推荐，无需下载仓库。

### 用 AI 做第一支短片

**[复制创作提示词](PROMPTS.md)** · [仓库 Skill](.agents/skills/chainsawman-mad/SKILL.md) · [12 秒示例](examples/afterglow.json)

- 网页版点击「AI 分镜 → 载入示例 → 追加镜头」即可试剪。换成自己的主题时，复制提示词给聊天 AI，粘贴返回的 JSON。默认保留当前序列。只想导出新分镜时先保存原工程，再选择替换。工作台无需密钥，不会自动发送素材。
- 在仓库根目录打开支持项目 Skill 的 AI 编程工具，发送下面这句。若客户端无法发现 Skill，直接让它读取上面的 SKILL.md。

> 用 $chainsawman-mad 做一支 12 秒的《残光》。朝等待，夜回望，门合上，留题。用仓库素材，生成可编辑镜头清单、分镜图和 1080p 无声 MP4，检查后给我文件。

按下文安装依赖和 FFmpeg 后，也可以运行 `python create.py` 直接渲染示例。每次生成独立的 `out/mad-*` 目录。用 `python create.py my.json --preview` 只生成配方和分镜图，去掉 `--preview` 会另建目录并输出视频。镜头清单使用 24 fps。命令行渲染器不调用 AI。

### 工作台

选中下方镜头，从左侧素材库换图，或点击「选择本地文件夹」导入自己的图片。在右侧调整构图、调色、抠图和效果起止时间。默认显示人物。切换到「场景与细节」可找空镜、道具和局部特写，「全部素材」共 178 张。也可以从「原镜头」选择 120 张参考静帧再加工。右侧「中文字幕」开关只影响当前镜头，关闭时保留日文歌词和设计字。

- 本地图片在浏览器中处理，不会自动上传。关闭前请「保存工程」，工程文件包含用到的本地图片，分享前请确认内容。网页工程与命令行配方格式不同。
- 可导出 PNG 和 1080p、24 帧每秒的无声视频。优先使用 H.264 MP4，回退到 WebM 时请保持页面在前台。
- 离线可直接双击仓库里的 `index.html`，保留旁边的 `studio` 文件夹。此模式提供 12 张示例，支持导入本地图片。
- 要使用完整图库和原版专用动画，请按下文安装 Python 依赖，在仓库目录运行 `python studio.py`。浏览器会打开本机工作台，原镜头可逐帧渲染。

### 双人分屏的字印

首镜直接编辑「左字」「右字」与各自的底色，留空隐藏单侧。「互换字印」只交换文字和样式，图片保持原位。新建分屏可点「＋ 左侧字印」「＋ 右侧字印」。在「叠加效果」展开左右字设置，可调字号、竖排、位置和出现时段。水平位置相对于所在半幅，跨屏歌词请另加「文字演出」。替换图片后请自己核对人名。

### 文字排版

「双字排版」提供 10 套成对位置和字印样式。需要跨屏标题或歌词，在「叠加效果 → 新建文字」选用 24 种横排、竖排和大字演出预设。用已有图层的「文字排版」换样式时保留原文、逐字设置和起止时间。多行按字数自动分配，竖排从右到左。长句会自动缩小以适应画面。

### 物语字卡和配色

「新建物语字卡」在当前镜头后插入整张卡。16 套版式包括横竖交读、汉字索引、密排纵列、巨字出框、清单标记、终章署名等。切换整卡版式保留文案，恢复该版式默认的编号、反色和累加设置。副文留空即可隐藏。编号只统计汉字，起始值可跨卡手动衔接。

- 「输入转换」需填写转换前的拼写。它按镜头时长切换到主文，不自动转写或对齐音频。
- 「横竖换轴」同句换向。「图解拆句」以中间字作关系节点，适用于奇数字数的短句。「句末空场」最后约 10% 留空，适合器乐停顿。
- 「调色」有 12 组配色。展开「配色公式与整段应用」，可选单色、同类色、互补色、分裂互补或三等分色，拖动色相与饱和度，切换深浅纸底。按需联动文字与字印。整段应用跳过原镜头，撤销可还原上一次配色操作。

### 检查透明边缘

先点选左图或右图，打开「抠图与修边」。透明棋盘可检查漏抠，黑白蒙版中白色保留、黑色去除。没有内置蒙版的普通图片可去除边缘连通的白底或黑底，复杂背景请手工修蒙版。收边与羽化按素材像素计算。收起面板返回合成画面。「透明 PNG」导出所选一侧，「保存当前帧」和视频导出始终使用合成画面。

「手工修蒙版」里可选「轮廓 · 只保留内部」，沿人物点选至少三个点，点击红色起点或「闭合轮廓」。再用「补回内部」添加不相连的区域，用「挖空内部」去掉发丝、手臂之间的背景。撤销会依次退回节点或笔迹。点「应用」后保存工程即可保留轮廓。

## 命令行创作

用《电锯人》第二部三鹰朝和夜的漫画素材，组合物语风静止系 MAD 镜头。改 JSON 就能换图、调节奏、叠效果。默认输出 1920 × 1080 的静帧或无声 MP4。

![朝与夜的双联、推拉门、画格破碎、目字遮瞳、砂字沙漏与光环](keyframes/duet.jpg)

[178 个素材名与缩略图](assets/gallery.jpg) · [有中文字幕版 ZIP](keyframes/reference.zip) · [无中文字幕版 ZIP](keyframes/clean.zip) · [按时间找镜头](keyframes/shots.csv) · [查看组合示例](examples/remix.json)

## 先出一张图

建议 Python 3.12。系统需有中日文字体，导出视频还需 FFmpeg（含 libx264）。Ubuntu 可安装 fonts-noto-cjk 和 ffmpeg。macOS 会尝试读取冬青明朝体，Windows 会尝试日文明朝或微软雅黑。缺字时把环境变量 MAD_FONT 设为支持中日文的字体文件路径。

```sh
git clone https://github.com/hanajd/chainsawman.git
cd chainsawman
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python mad.py examples/original.json --frame 26 -o out/duet.png
python mad.py examples/remix.json -o out/remix.mp4
```

Windows PowerShell 用 `py -3.12 -m venv .venv` 和 `.venv\Scripts\Activate.ps1` 创建、激活环境。示例自带压缩漫画裁切和蒙版，可离线渲染，无需原片、歌曲、云盘或 Git LFS。

## 换图、换动画

把以下内容保存为 my.json，运行 `python mad.py my.json -o out/my.mp4`。第一镜让窗影扫过人物，最后三分之一碎裂。第二镜用两张脸做分屏，中缝停在中央后出现文字。

```json
[
  {
    "mode": "light", "assets": ["window"], "frames": 48,
    "effects": [{"name": "break", "start": 0.67, "seed": 97}]
  },
  {
    "mode": "split", "assets": ["direct", "face"], "frames": 48,
    "split": [[0, 0.40], [0.35, 0.50], [1, 0.50]],
    "effects": [{"name": "text", "text": "夜", "start": 0.35,
                 "x": 160, "y": 870, "size": 180, "color": "#ba1232"}]
  }
]
```

- 在[选图表](assets/gallery.jpg)查名字。将 window 换成 mirror、把 light 改为 kaleido，后面的破碎效果仍会生效。使用 figure 或 dissolve 时优先选 [index.json](assets/index.json) 中 mask 为 true 的图。
- frames 为帧数，默认每秒 24000/1001 帧。用 `--fps 24` 改播放速度。例子中的 `--frame 26` 是组合后从零计数的第 26 帧。
- 效果按数组顺序叠加。start、end 是本镜头 0 到 1 的比例，默认覆盖整镜。split、zoom、close 和文字的 x、y、size 支持常数或时间递增的 [进度, 数值] 列表，节点间用余弦缓入缓出。文字位置相对于 1920 × 1080，竖排以首字中心定位。
- [remix](examples/remix.json) 演示分屏、窗影、破碎、万花筒、关门、沙漏和消蚀。[portrait](examples/portrait.json) 演示推近、反相和人物蒙版。[original](examples/original.json) 用原工程时间轴重放指定镜头。

| mode | 画面 | 主要参数 |
| --- | --- | --- |
| panel / split | 单幅 / 双联 | 一张图与 zoom ≥ 1，或两张图与 split |
| light / kaleido | 窗影 / 三角万花筒 | 一张图，light 的 day 切换冷暖 |
| figure / dissolve | 抠图 / 消蚀 | 一张图，tone 控制亮部 |
| door | 门缝与透视投影 | 一张图，close 从 0 开到 1 合 |
| card | 纯色卡 | paper 背景色，可叠字和砂 |
| original | 原工程时间片段 | range 为左闭右开帧区间，captions 控制中文字幕 |

可叠加 text（text、size、color、x、y、vertical）、sand（100 个红色「砂」的轨迹，可调 x、y）、break（seed）、invert。添加新模式或效果时在 [mad.py](mad.py) 的 compose 中实现，返回 RGB 图像。角色裁切框、眼睛锚点和轮廓在 [art.py](engine/art.py)，原作镜头调度和特殊演出在 [cast.py](engine/cast.py)，沙漏运动在 [physics.py](engine/physics.py)。

## 对照原镜头

![镜头细节](keyframes/light.jpg)

查 [shots.csv](keyframes/shots.csv) 的入帧和出帧，例如第二段关门用 `{"mode":"original","range":[999,1076],"frames":77}`，放在 JSON 数组内即可。改 frames 可重定时。原工程支持第 0 至 6331 帧，不含后续暮色片尾、歌曲和最终压片噪点。字体和裁切精度会影响结果。

[时间轴](keyframes/timeline.json) 以入帧为键，记录原始调度。个别特写、遮瞳和神明造型由 cast.py 中的专用分支覆盖。参考帧 ZIP 内文件名为「入帧-取样帧.webp」，尺寸 960 × 540。运行 `python gallery.py` 更新选图表、时间轴和两张九宫格，`python archive.py` 重建两套参考帧。简体字缺失时用 `MAD_CN_FONT` 指定支持简体中文的字体路径。运行 `python -m unittest discover -s tests` 测试。

## 可选高清原图

持有配套原图包时运行以下命令，也可以只传其中一个或传原始合包。程序逐张核对 [SHA-256](assets/sha256.txt)，安装到被 Git 忽略的 assets/originals/。缺图自动使用随仓库提供的裁切。两包分别收录朝的 42 张图，以及夜、双人同框和官方封面共 61 张。完整安装后可用 `python pack.py` 重建压缩素材。

```sh
python import_hd.py Asa_Yoru_HD_1.zip Asa_Yoru_HD_2.zip
```

非官方同人剪辑工程。漫画与官图来自藤本树《电锯人》，详见[出处表](assets/sources.csv)。原演示曲为チャットモンチー《世界が終わる夜に》。漫画、封面、歌词等权利归各自权利人所有。公开仓库不授予第三方素材的再发行或商用许可。
