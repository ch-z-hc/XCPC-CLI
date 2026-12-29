# 常见问题与排查

## 交题

### 找不到 submit 或仍在使用旧版本

- Windows 上运行 `Get-Command submit -All` 查看实际入口。确认 `%USERPROFILE%\.local\bin` 已加入用户 `Path`，移动仓库后需重新运行 `.\scripts\install.ps1`。
- Linux / macOS 的 `./scripts/install.sh` 只安装依赖。按[安装说明](submit-guide.md#安装)设置 `PATH`。比赛目录里的 `./submit` 是绑定时复制的脚本，更新仓库后旧副本不会自动变化。

### 浏览器能访问，命令行登录或验证失败

执行 `submit check` 核对登录状态。若网页需要验证，重新运行 `submit login`，在弹出的浏览器中完成验证，等终端提示成功再关闭窗口。

- 运行 `submit --debug check --timeout 30` 查看脚本路径、版本、连接方式和报错。分享输出前删去账号信息及凭据。
- QOJ 和 Codeforces 优先使用 `curl_cffi`，缺失时回退到标准库。可在仓库根目录重新运行 `.\scripts\install.ps1` 或 `./scripts/install.sh` 更新依赖。
- 浏览器内单独配置的代理不会自动导入。检查终端的 `https_proxy`、`http_proxy`、`all_proxy` 和 `no_proxy`。标准库后端只支持 HTTP CONNECT 代理，SOCKS 或 HTTPS 代理需要 `curl_cffi`。

### 提交超时或没有提交号

先运行 `submit status` 或打开比赛网页核对。已有提交号时，运行 `submit watch 123456` 继续等待。没有确认结果前，避免重复提交。

- 若提示「获取提交表单失败，尚未发送代码」，请求停在打开提交页这一步。`request deadline` 表示当前请求的时间预算已耗尽。
- 提示「正在提交」后发生超时或断连，服务器可能已经收到代码。程序不会自动重发。提交前的记录可读时，会用更大的提交号确认新记录。
- Codeforces 仅跳转到 `/my` 不能确认提交成功。若已读到提交前的记录且未用 `--no-wait`，程序最多再花 12 秒核对新增提交号。

### 看不懂评测状态

`PENDING` 表示等待，`JUDGING` 表示评测中。`AC`、`WA`、`TLE`、`MLE`、`RE`、`CE` 分别表示通过、答案错误、超时、超内存、运行错误和编译错误。无法识别时显示 `UNKNOWN`，请查看网页上的原始结果。

## 打印

### print 调用了 Windows 自带的 print.exe

改用 `submit print a.cpp -Preview` 或 `printfile.exe a.cpp -Preview`。需要 `print` 简写时见[配置 PowerShell 函数](print-guide.md#常用命令)。

### 导出 PDF 失败

`--output` 不覆盖旧文件。先换一个不存在的输出路径。若提示缺少 Playwright Chromium，在仓库根目录运行以下命令。

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

若 WSL 或 Ghostscript 调用失败，运行 `wsl -d Ubuntu-24.04 --exec which gs`。使用其他发行版时，将命令中的名称和环境变量 `XCPC_WSL_DISTRO` 设为同一个值。

### 能导出，但找不到 SumatraPDF

只有打印和预览依赖 SumatraPDF。按[打印指南](print-guide.md#安装)放置便携版或设置 `XCPC_SUMATRA_PDF`。

[返回 README](../README.md)
