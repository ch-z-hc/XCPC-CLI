# 代码打印指南

Windows 上用 `submit print` 把源码排成 A4 竖版灰度 PDF。导出只需 Playwright Chromium 和 WSL Ghostscript，预览和打印还需 SumatraPDF。

## 安装

1. 在仓库根目录运行 `.\scripts\install.ps1 -InstallBrowser`，按[安装说明](submit-guide.md#安装)设置用户 `Path`。
2. 在 WSL 的 `Ubuntu-24.04` 中运行 `sudo apt install ghostscript`。使用其他发行版时，在 PowerShell 中把 `XCPC_WSL_DISTRO` 设为相应名称。若盘符挂载目录不是 `/mnt`，还需设置 `XCPC_WSL_MOUNT_ROOT`。
3. 需要预览或打印时，把便携版 `SumatraPDF-3.6.1-64.exe` 放进 `print/vendor/`，或将 `XCPC_SUMATRA_PDF` 设为可执行文件路径。也可以把名为 `SumatraPDF.exe` 的程序放到 `Path` 中。

## 常用命令

```powershell
submit print a.cpp --output a.pdf  # 导出到新文件，不打开查看器
submit print a.cpp -Preview        # 预览
submit print a.cpp                 # 发送到默认打印机
submit print a.cpp -Printer "HP LaserJet MFP M28-M31"
```

`--output` 不覆盖已有文件。预览和导出都不会发送打印任务。直接打印按 A4、纵向、缩放适配、黑白、单面发送，命令成功表示任务已进入 Windows 打印队列。

也可以运行 `printfile.exe a.cpp -Preview`。若想在 PowerShell 中用 `print`，把下面的函数加入 `$PROFILE`，再打开新窗口。安装器不会自动修改 `$PROFILE`，直接输入 `print` 可能调用 Windows 自带的 `print.exe`。

```powershell
function global:print {
    & "$env:USERPROFILE\.local\bin\printfile.exe" @args
}
```

## 纸面效果

- 源码按带 BOM 的 UTF-16、UTF-8（可带 BOM）或 GB18030 读取。空文件和含非法控制字符的文件会被拒绝。
- [Highlight.js](../print/assets/HighlightJS-LICENSE) 在本地高亮，未知扩展名按 C++ 处理。关键词加粗，注释用浅灰斜体，左侧标行号，长行自动折行。正文优先使用 Maple Mono NF CN，缺失时回退到 Consolas 或等宽字体。
- Chromium 按 8 pt、1.20 倍行距排版，页边距为上 13.5 mm、下 9 mm、左右各 10 mm。页眉显示文件名、北京时间和页码。Ghostscript 将结果转为灰度 PDF。
- 打印结束后清理临时 PDF。下次预览时清理超过 24 小时的旧预览目录。

打印排版与渲染衍生自 [VS Code Print](https://github.com/PDConSec/vsc-print)（© 2019–2022 PD Consulting and Security），采用 [Modified MIT License](../print/assets/VSCodePrint-LICENSE.md)。Chromium、Ghostscript 和 SumatraPDF 均需另行安装。

[常见问题](troubleshooting.md) · [返回 README](../README.md)
