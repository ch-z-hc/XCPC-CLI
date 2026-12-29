# XCPC-CLI

在终端向 [Codeforces](https://codeforces.com)（含 Gym）或 [QOJ](https://qoj.ac) 交题、查评测结果。Windows 还支持预览、打印代码和导出 A4 灰度 PDF。

[安装与登录](docs/submit-guide.md#安装) · [配置打印](docs/print-guide.md) · [常见问题](docs/troubleshooting.md)

## 交题

以 Codeforces 比赛 2044 为例，在比赛目录里运行以下命令。`a.cpp` 对应 A 题，最后一条命令只预演提交。

```sh
submit login cf
submit cf 2044
submit a.cpp --dry-run
```

核对比赛、题号和语言后，运行 `submit a.cpp` 确认提交并等待评测。用 `submit status` 查看本场记录。

Gym 用 `submit gym 105505`。QOJ 先运行 `submit login qoj`，再用 `submit qoj 1234`。将示例编号换成[本场比赛的编号](docs/submit-guide.md#2-绑定比赛)。

## 预览与导出（Windows）

```powershell
submit print a.cpp -Preview
submit print a.cpp --output a.pdf
```

预览和导出都不会发送打印任务。要直接打印，运行 `submit print a.cpp`。

## 来源与许可

- 交题模块衍生自 Junlin Ye 的 [qoj-submit](https://github.com/ushg8877/qoj-submit)，版权归原作者。详见[上游说明](docs/submit-guide.md#上游说明)。
- 打印模块衍生自 [VS Code Print](https://github.com/PDConSec/vsc-print)（© 2019–2022 PD Consulting and Security），按 [Modified MIT License](print/assets/VSCodePrint-LICENSE.md) 免费使用。语法高亮使用 [Highlight.js](https://highlightjs.org/)（[BSD-3-Clause](print/assets/HighlightJS-LICENSE)）。
