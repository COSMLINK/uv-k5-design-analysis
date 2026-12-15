# 分析脚本

从 Altium 原理图重建网表、估算偏置电流时用过的一次性脚本，保留下来便于复核。它们不是完整工具，路径写死在脚本里，使用前请按需修改。

| 文件 | 作用 |
|---|---|
| `altium_parse.py` | 用 `olefile` 读取 `.SchDoc` 的 FileHeader 流，把所有记录导出为 JSON。用法：`python altium_parse.py CF2608234.SchDoc recs.json` |
| `altium_net.py` | 读取上一步的 JSON（脚本内路径为 `/tmp/work/recs.json`），按引脚电气端点、导线、结点和网络标号做并查集，重建网表 |
| `op.py` | 联立求解发射频段轨电压与各 PIN 管偏置电流（VC3 = 6.8 / 7.4 / 8.4V，Q12 hFE = 80 / 120 / 180），结果见 `docs/09-勘误与图纸问题.md` 第 9.3 节 |

依赖：Python 3，`pip install olefile`。

方法要点：

- Altium 引脚坐标是图纸绝对坐标，不涉及 KiCad 导入后的镜像/旋转换算问题。
- 元件值取 Comment 字段；二极管方向同时核对引脚名（A/K）和符号图形。
- 重建结果：273 个网络，33 个单端网络（基本是标 NC 的测试焊盘和未装位置）。
