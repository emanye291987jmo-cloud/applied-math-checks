# 图像分块、充电调度与请求排序

三篇应用数学短稿，附推导、可复现的数值结果和待研究问题。欢迎独立复核，也欢迎在 [Issues](https://github.com/emanye291987jmo-cloud/applied-math-checks/issues) 提交反例或相关文献。

| 问题 | 主要结果 | 复核程序 |
| --- | --- | --- |
| [大图至少要切几块？](tiles.md) | 3840 × 2160 图像，每侧保留 48 像素上下文。若输入宽高各不超过 1024，最少 15 块。放宽为面积不超过 1024²，整数尺寸最少 9 块，要求尺寸为 8 的倍数时最少 10 块。 | [布局与覆盖下界](check_tiles.py) |
| [不预告停电需要多大充电容量？](charging.md) | 五辆车的例子中，预知停电需要容量 2，当下才知道需 2.5。推广到一族停车窗口后，容量比可从下方趋近 2。一般情形的上界仍待研究。 | [两种充电策略](check_charging.py) |
| [请求前后挪几位，能多复用多少前缀？](prefix.md) | 给出达到最大复用所需位移的上下界和取等构造。每条请求最多移动两位时，工具调用记录中新算的完整块减少 11.87%，对话记录无变化。 | [位移界](check_order.cjs) · [调序与回放](replay.cjs) |

请求排序按相同时间戳分组，只复用上一条请求的完整前缀块。表中降幅只衡量该模型下的计算块数，实际延迟和显存占用需另行测量。

## 复现

下载并解压 [仓库 ZIP](https://github.com/emanye291987jmo-cloud/applied-math-checks/archive/refs/heads/main.zip)，进入含有 `verify.py` 的目录。使用 Python 3.10+ 和 Node.js 22，无需安装第三方依赖。若 Python 命令为 `python3`，相应替换即可。

**完整复核**会运行本地检查，从 Mooncake 官方仓库读取两份固定版本的匿名记录，核对文件的 SHA-256，再逐项比较请求数、组数、完整块总数以及六种调序条件下的新算块数。下载量约 7.45 MB，数据只保留在内存中。

~~~sh
python verify.py --fetch
~~~

**离线复核**可直接运行 `python verify.py`，跳过公开记录回放。若已保存本文使用的[对话记录](https://raw.githubusercontent.com/kvcache-ai/Mooncake/3cca71daccf2a7afb8fe3f0295358f70e3a69fdb/FAST25-release/traces/conversation_trace.jsonl)和[工具调用记录](https://raw.githubusercontent.com/kvcache-ai/Mooncake/3cca71daccf2a7afb8fe3f0295358f70e3a69fdb/FAST25-release/traces/toolagent_trace.jsonl)，保留原文件名和换行格式，放进 `data` 目录，运行 `python verify.py --data data` 即可完整复核。[数据格式说明](https://github.com/kvcache-ai/Mooncake/blob/1d0e4c7587b57b78a1997be370b349b79828c5dd/FAST25-release/README.md)和[预期数值及校验值](verify.py)可随时查阅。

## 应该得到什么结果

| 检查 | 可核对的结果 |
| --- | --- |
| 图像 | 三种布局覆盖全部像素。排除 9 块对齐覆盖时，两侧覆盖面积上界之和为 120,671，距目标还差 73 个 8 × 8 单元。 |
| 充电 | 5,250 种停电组合，每种各运行两种策略，共 10,500 份计划。 |
| 排序 | 120 组短序列穷举排列、80 个取等构造，以及 480 次动态规划与穷举结果的比较。 |
| 公开记录 | 两份记录各分为 1,180 组。位移上限为 2 时，工具调用记录新算 295,142 块，对话记录新算 265,640 块。 |

检查失败会以非零状态退出。完整复核通过时，最后一行是 `PASS: local checks and both pinned traces.`。有限计算核对文中的枚举和示例，一般命题的论证见各篇正文。

## 单独运行

~~~sh
python check_tiles.py
python check_charging.py
node check_order.cjs
node replay.cjs
~~~

也可以给 `node replay.cjs` 传入任意一份同格式的本地 JSONL 文件。程序会打印各个位移限制下的新算块数。提交复核结果时，请注明文章、具体公式或输入、复现命令和观察到的差异，避免上传含私人内容的请求记录。
