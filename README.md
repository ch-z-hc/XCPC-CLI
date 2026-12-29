# XCPC-CLI

在终端向 [Codeforces](https://codeforces.com)（含 Gym）或 [QOJ](https://qoj.ac) 交题、查评测结果。Windows 还支持预览、打印代码和导出 A4 灰度 PDF。

[安装与登录](docs/submit-guide.md#安装) · [配置打印](docs/print-guide.md) · [常见问题](docs/troubleshooting.md)

<picture>
  <source media="(max-width: 960px)" srcset="docs/showcase-mobile.png">
  <img src="docs/showcase.png" alt="XCPC-CLI 命令示例。选择 Codeforces 比赛，查看提交状态，另将 sum.cpp 排版为灰度 PDF。">
</picture>

## 交题

安装后，在存放 `a.cpp` 的目录里绑定比赛。以 Codeforces 比赛 2044 为例，`a.cpp` 对应 A 题。

```sh
submit login cf
submit cf 2044
submit a.cpp --dry-run
```

核对比赛、题号和语言后，运行 `submit a.cpp` 确认提交并等待评测。用 `submit status` 查看本场记录。换到 QOJ 时，先运行 `submit login qoj`，再用 `submit qoj 1234` 绑定相应场次。

## 预览与导出

```powershell
submit print a.cpp -Preview
submit print a.cpp --output a.pdf
```

这两条命令都不会打印。要发送到 Windows 默认打印机，运行 `submit print a.cpp`。

## 来源与许可

- 交题模块衍生自 Junlin Ye 的 [qoj-submit](https://github.com/ushg8877/qoj-submit)，版权归原作者。详见[上游说明](docs/submit-guide.md#上游说明)。
- 打印模块衍生自 [VS Code Print](https://github.com/PDConSec/vsc-print)（© 2019–2022 PD Consulting and Security），按 [Modified MIT License](print/assets/VSCodePrint-LICENSE.md) 免费使用。语法高亮使用 [Highlight.js](https://highlightjs.org/)（[BSD-3-Clause](print/assets/HighlightJS-LICENSE)）。
