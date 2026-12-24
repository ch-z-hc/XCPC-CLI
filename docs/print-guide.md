# 代码打印指南

`print` / `printfile` / `submit print` 用于在赛场或日常训练中把源码排版为黑白 A4 竖版 PDF 并发送到 Windows 打印队列。预览和 `--output` 导出不会提交打印任务。

## 常用命令

```powershell
print x.cpp
print x.cpp -Preview
print x.cpp -Printer "HP LaserJet MFP M28-M31"
printfile.exe x.cpp --output x.pdf
submit print x.cpp --output x.pdf
```

- 在 PowerShell 中，`print` 与 `printfile` 均指向 `%USERPROFILE%\.local\bin\printfile.exe`；在 CMD 或其他程序里可直接调用 `printfile.exe` 或 `submit print`。
- 由于 Windows 自带 `C:\Windows\System32\print.exe`，PowerShell 需在 profile 中配置覆盖函数：

```powershell
function global:print {
    & "$env:USERPROFILE\.local\bin\printfile.exe" @args
}
Set-Alias -Scope Global printfile print
```

## 排版与渲染管线

1. **编码与纯文本校验**：自动识别 UTF-16、UTF-8（含 BOM）与 GB18030，拒绝空文件或二进制文件。
2. **HTML / CSS 高亮渲染**：衍生自 [VS Code Print](https://github.com/PDConSec/vsc-print)，使用本地 Highlight.js 语法解析与针对黑白激光打印优化的灰度层次样式（关键字加粗、注释浅灰斜体、淡灰行号栏），保留 `Maple Mono NF CN` 原生连字（未识别扩展名默认按 C++ 高亮），纯 CSS 折行且不插入多余连字符或末尾空行。所有静态资源位于 `print/assets/`，渲染阶段拦截一切外部网络请求。
3. **A4 紧凑排版与页眉**：通过统一 `.venv` 中的 Python Playwright 和本机 Chromium 生成 A4 竖版紧凑 PDF（8pt、1.20 行距，页边距上 13.5mm、下 9mm、左右 10mm），单页可排约 80 行代码；页眉带细分割线，左侧显示文件名、右侧显示生成时间（`Asia/Shanghai`，`YYYY-MM-DD HH:mm:ss`）与页码（`当前页 / 总页数`）。
4. **纯灰度转换**：调用 WSL（默认 `Ubuntu-24.04`，可用环境变量 `XCPC_WSL_DISTRO` 覆盖）中的 Ghostscript（`gs`）将 PDF 转为 `/DeviceGray`。
5. **静默打印或预览**：通过便携版 SumatraPDF 静默发送至默认打印机或 `-Printer` 指定打印机（参数 `paper=A4,portrait,fit,monochrome,simplex`），不修改系统默认打印机或 PDF 文件关联。直接打印完成后会自动清理临时 PDF；`-Preview` 模式会在启动时自动清理超过 24 小时的旧预览临时目录。

## 本机运行依赖准备

- **Playwright Chromium**：运行 `.\scripts\install.ps1` 时可加上 `-InstallBrowser` 自动安装 Chromium，或手动执行：

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

- **WSL Ghostscript**：在 `Ubuntu-24.04` 中安装 `ghostscript`（`sudo apt install ghostscript`）。
- **便携版 SumatraPDF**（仅预览与真实打印需要，`--output` 导出 PDF 不需要）：下载官方便携版 `SumatraPDF-3.6.1-64.exe` 放到 `print/vendor/` 目录（该目录已加入 `.gitignore`），或通过环境变量 `XCPC_SUMATRA_PDF` 指定路径，或加入系统 `Path`。
- **字体**：建议本机安装 `Maple Mono NF CN` 与 `PingFang Maple`（未安装时代码正文退回 `Consolas` / `monospace`，页眉退回 `sans-serif`）。
