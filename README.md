# 泉盛 UV-K5 V3 主板设计分析

对泉盛（Quansheng）UV-K5 V3 双频手持对讲机主板（原理图编号 **CF2608234**，BK4829 + PY32F071）的电路设计思路分析，重点是**射频前端**：收发与频段切换、接收链路、发射链路、APC 功率控制，以及用开源固件对这些推断的验证。

所有结论来自对 Altium 原理图的网表重建和计算，并用开源固件交叉核对。标注"推断""估算"的数值需要实测确认。

## 一句话概括这块板的设计思路

射频前端没有专门的射频开关芯片。BK4829 的 4 个 GPIO 先切出几条电源轨（RX 总轨、发射轨 VC3、四条频段轨），每条轨再去正偏对应的 PIN 二极管，射频走哪条路是电源开关的副产品。频段轨在硬件上是"总轨 AND 频段选择"，但收发之间、频段之间没有硬件互锁，互斥完全靠固件的写入顺序。发射功率由一个稳定功放漏极电流的运放环（APC）控制，功率一致性靠逐频点校准。

## 目录

| 文档 | 内容 |
|---|---|
| [00 系统概览](docs/00-系统概览.md) | 主要器件、电源结构、MCU 外设与总线、控制架构 |
| [01 BK4829 引脚与 GPIO](docs/01-BK4829引脚与GPIO.md) | 引脚表、GPIO 编号易错点、五种工作状态 |
| [02 电源开关层](docs/02-电源开关层.md) | UMC4N 高边开关、RX 总轨、发射轨 VC3、频段轨 |
| [03 PIN 管收发与频段切换](docs/03-PIN管收发与频段切换.md) | 三层控制、PIN 管开关原理、真值表、RX/TX 切换细节、PTT 时序 |
| [04 接收链路](docs/04-接收链路.md) | UHF / VHF 低噪放、匹配与合路 |
| [05 发射链路](docs/05-发射链路.md) | 三级放大、Q12 按频段调谐、级间匹配、两套椭圆低通 |
| [06 APC 发射功率控制](docs/06-APC功率控制.md) | 电流取样、误差放大、栅偏置执行、动态特性、关发射放电 |
| [07 固件验证](docs/07-固件验证.md) | 用开源固件验证 GPIO 映射、互斥、PTT 时序、VRAMP 与功率校准 |
| [08 实测要点](docs/08-实测要点.md) | 测点与期望值 |
| [09 勘误与图纸问题](docs/09-勘误与图纸问题.md) | 对早期分析的更正、原理图符号与注释问题 |
| [10 复刻与改板注意事项](docs/10-复刻与改板注意事项.md) | 换主控、改板、重写固件时的注意点 |

建议阅读顺序：00 → 01 → 02 → 03，再按兴趣看 04–06；07 是对前面推断的验证。

## 仓库结构

```
.
├── README.md
├── docs/          设计分析文档（中文）
├── schematic/     PDF 原理图（待放入）
└── tools/         网表重建与估算脚本
```

## 依据

- 原理图：CF2608234.SchDoc（Altium）。本仓库不包含 Altium 源文件，PDF 原理图放在 `schematic/`。
- BK4829 原厂手册（引脚定义）。
- Mitsubishi RD02LUS2 数据手册：https://www.mitsubishielectric.co.jp/semiconductors/hf/products/datasheet/rd02lus2.pdf
- UMC4NTR（DTA114Y + DTC114E）：https://www.lcsc.com/product-detail/C122978.html
- 开源固件（只引用函数名与行为描述，未复制代码）：
  - armel/uv-k1-k5v3-firmware-custom（K1/K5 V3，BK4829）：https://github.com/armel/uv-k1-k5v3-firmware-custom
  - egzumer/uv-k5-firmware-custom（K5 V1，BK4819，提交 7607f0a）：https://github.com/egzumer/uv-k5-firmware-custom

## 免责声明

本仓库是个人学习与分析笔记，与泉盛公司无关。"Quansheng""UV-K5" 等名称归其各自所有者。分析中的数值多为按原理图计算的估算值，改动射频与发射电路前请以实测为准，并遵守当地无线电管理规定。
