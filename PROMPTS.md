# 用 AI 创作静止系 MAD

## 能读仓库并运行命令的 AI

在项目根目录启动。支持仓库 Skill 的客户端可直接调用 `$chainsawman-mad`。其他客户端可将开头替换为「请先读取 .agents/skills/chainsawman-mad/SKILL.md」。

**一句话出片**

> 用 $chainsawman-mad 制作《残光》，12 秒，24 fps。朝在窗前等，夜与她隔着画面中线对视，万花筒短暂打断，门合上，人物消散，黑底留题。使用仓库素材。请直接生成并检查 1080p 无声 MP4、分镜图和可编辑 JSON，放进新目录。

**按歌词设计**

> 用 $chainsawman-mad 根据我附的歌词、音频和时间码做 20 秒试剪。主歌让人物先于文字出现，副歌用一次画格破碎。按实唱分配文字时段，在镜头表中标出落点，先给分镜图。没有音频就按给定时间码，不声称听过音频。

**修改已有配方**

> 用 $chainsawman-mad 读取 examples/afterglow.json。保持 288 帧，将第三镜换为夜的眼睛特写。用末帧和下一镜首帧核对视线。保留原文件，另存配方和新片。

**原工程复用**

> 用 $chainsawman-mad 从 keyframes/shots.csv 选择合门段，按真实入帧与出帧生成 original 镜头。关闭中文字幕，保留日文设计字。用原始帧率 24000/1001 调用 mad.py，另存无声 MP4 和 JSON。

## 聊天 AI 和在线工作台

打开[在线工作台](https://hanajd.github.io/chainsawman/)，点击「AI 分镜」。复制内置提示词，在自己的 AI 对话里补充主题和时长。将返回的 JSON 数组粘回工作台，添加到当前序列末尾。若希望完全替换示例，勾选替换选项，先保存未完成的工程。浏览器只解析数据，不运行 AI 输出的代码。

也可以直接复制这段提示词。

> 为静止系 MAD 设计 12 秒、24 fps 的《窗外》。只返回 JSON 数组，不写说明。每镜含 mode、assets、frames，正整数帧数合计 288。light 用 window，split 用 ["direct","face"]，kaleido 用 pair，door 用 room，dissolve 用 mirror，card 用空数组。单图也写成数组。请选择合适的组合，避免机械等长。末镜用 card，paper 设为 #171523，effects 写成 [{"name":"text","text":"窗外","size":160,"color":"#fff7e7"}]。不要返回代码、外链或本地路径。

## 网页与本地通用字段

以 [示例数组](examples/afterglow.json) 为准。进入工作台后仍能改图、改字、手工勾轮廓、调整时长和叠加效果。网页的渲染算法与 Python 版有差异，保留相同的镜头顺序和节奏，构图与色彩可能不同。

| 字段 | 可用值 |
|---|---|
| mode | panel、split、light、door、kaleido、figure、dissolve、card |
| assets | 素材名数组。card 为 []，split 为左右两张，其余一张。见[选图表](assets/gallery.jpg) |
| frames | 每镜 1 至 1440 帧，一次最多 1000 镜。24 帧为 1 秒 |
| paper、ink | 六位十六进制颜色，带 # |
| split | 固定分界比例 0.1 至 0.9，仅用于分屏 |
| effects | 按顺序叠加 text、break、invert、sand。start、end 取 0 至 1，前者小于后者，省略表示整镜 |
| text 效果 | text 为 1 至 100 字，size 为 18 至 500，color 为六位颜色，vertical 为布尔值。x、y 是 1920 × 1080 画布的像素坐标。短标题优先居中，竖排另核对起笔位置 |

只需本地渲染时，可使用 [README](README.md) 的关键帧、original 和其他扩展字段。网页保存的完整工程用「打开工程」恢复，不能直接传给 create.py。

## 网页专用整卡示例

以下数组直接粘贴到「AI 分镜」。整卡是网页专用扩展，本地命令行请用通用 text 效果。分镜图与人物选图的创作手法可参考 [monogatari-cuts](https://github.com/hanajd/monogatari-cuts)。

```json
[
  {"mode":"card","frames":48,"card":{"layout":"输入转换","title":"朝と夜","reading":"あさとよる"}},
  {"mode":"split","assets":["direct","face"],"frames":42},
  {"mode":"card","frames":72,"card":{"layout":"汉字索引","title":"朝と夜のあいだ","sub":"朝与夜之间"}},
  {"mode":"card","frames":42,"card":{"layout":"句末空场","title":"残光"}}
]
```

把片中相邻的一到三镜交给 AI 修改时，可要求「保持总帧数和主文，横竖换轴后留出停顿，汉字编号不要压住相邻列，只返回改好的完整数组」。网页会校验素材名、时长和效果范围，复杂构图仍需要人工看片。
