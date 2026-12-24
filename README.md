# XCPC-CLI

面向算法竞赛的命令行工具集，合并了 **QOJ / Codeforces 命令行交题**（`submit`）与 **代码排版打印**（`print` / `printfile` / `submit print`）。

```powershell
# 交题与查状态
submit cf 2044
submit a.cpp
submit status
submit check

# 代码打印 / 预览 / 导出灰度 PDF
print a.cpp
print a.cpp -Preview
submit print a.cpp --output a.pdf
```

## 功能

- **OJ 命令行交题（`submit`）**：支持 [Codeforces](https://codeforces.com)（含 Gym）和 [QOJ](https://qoj.ac)，按文件名前缀自动识别题号（含 `c1` / `c2` 分题），`.cpp` / `.cc` 默认 C++20，`.py` 默认 PyPy3。
- **登录与状态回读**：支持 Windows Chrome / Edge 与 Linux Firefox 弹窗登录、手动粘贴 Cookie、`submit check` 联网核验、`submit status` / `submit watch`（Codeforces 公开场次优先走官方 API，支持 `--handle`），并兼容 QOJ 新版 `__Host-UOJ*` Cookie 与 Codeforces 提交前表单校验。
- **代码排版打印（`print` / `printfile` / `submit print`）**：基于本地 Highlight.js 与 Chromium 渲染 A4 竖版黑白紧凑代码（8pt / 1.20 行距、细线页眉含文件名/时间戳/页码、淡灰行号与粗体关键字层次），经 WSL Ghostscript 转为纯灰度 PDF，再由便携版 SumatraPDF 静默发送到 Windows 打印队列或打开预览。

## 安装（Windows）

在仓库目录运行一键安装脚本，将创建统一 `.venv`，并把 `submit.cmd` 与原生编译的 `printfile.exe` 安装到 `%USERPROFILE%\.local\bin`：

```powershell
.\scripts\install.ps1
```

Linux / macOS 仅使用 `submit` 时可运行 `./scripts/install.sh`。登录凭据和 `.qoj.json` 均保存在本地，请勿提交到 Git。

## 文档

[交题使用指南](docs/submit-guide.md) · [代码打印指南](docs/print-guide.md) · [常见问题与排查](docs/troubleshooting.md)

## 上游参考与协议说明

- **提交模块（`submit`、`tests/test_submit.py`）**：衍生自 [ushg8877/qoj-submit](https://github.com/ushg8877/qoj-submit)（Junlin Ye，基线提交 `652b344`），并参考了上游 [PR #1](https://github.com/ushg8877/qoj-submit/pull/1) / [PR #2](https://github.com/ushg8877/qoj-submit/pull/2)（`nuo0930`）对 QOJ `__Host-UOJSESSID` / `__Host-UOJREMEMBER` Cookie 的兼容方案；本仓库在此基础上整合了 Windows Chrome 登录、`submit check`、Codeforces 公开 API 回读与提交前表单校验、以及与代码打印模块的统一入口。原仓库目前未附带开源许可证文件，原上游代码版权仍归原作者所有。
- **代码打印模块（`print/`）**：排版样式与代码渲染衍生自 [PDConSec/vsc-print](https://github.com/PDConSec/vsc-print)（VS Code Print，Copyright 2019-2022 PD Consulting and Security），此处为独立本地命令行衍生实现、非 VS Code 扩展本身且免费使用，完整 Modified MIT License 保留在 [print/assets/VSCodePrint-LICENSE.md](print/assets/VSCodePrint-LICENSE.md)；语法高亮使用 [highlight.js](https://highlightjs.org/)（Visual Studio 主题），BSD-3-Clause 协议保留在 [print/assets/HighlightJS-LICENSE](print/assets/HighlightJS-LICENSE)。
- **本地运行依赖（未随仓库分发）**：Playwright Chromium、WSL Ghostscript（`gs`）以及便携版 SumatraPDF。
