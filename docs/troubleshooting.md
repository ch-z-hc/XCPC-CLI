# 常见问题与排查

## 交题模块（`submit`）

### 被 Cloudflare 拦截

重新运行 `submit login`（或 `submit login cf`）。建议确认统一 `.venv` 已安装 `curl_cffi`，并在弹出的普通浏览器窗口中完成验证，不要关闭窗口直到脚本提示成功。

### 浏览器能访问，但命令行报网络异常

- QOJ 和 Codeforces 均优先使用 `curl_cffi`，未安装时退回标准库连接；可重新运行 `.\scripts\install.ps1` 或 `./scripts/install.sh` 更新依赖。
- 命令行读取 `https_proxy`、`http_proxy`、`all_proxy` 和 `no_proxy`；浏览器内部单独设置的代理不会自动导入，需在终端配置相同代理。标准库仅支持 HTTP CONNECT 代理，SOCKS / HTTPS 代理需安装 `curl_cffi`。
- 运行 `submit --debug check --timeout 30` 可查看脚本路径、版本、连接后端及错误细节。
- 比赛目录若存在旧版独立复制的 `submit` 副本，更新仓库不会自动同步旧副本；在 Windows 建议直接调用 PATH 中的全局 `submit`。

### 提交时出现 request deadline 或未确认提交号

这表示某个 HTTP 阶段耗尽时间预算。脚本会依次提示「打开提交页」「读取提交前记录」「正在提交」「核对新提交记录」，用于区分请求尚未发送还是响应丢失。

- 公共 HTTP 请求的重试与跳转共用超时预算，慢速响应读取也会检查剩余时间（系统 DNS 解析耗时仍受操作系统控制）。
- GET 会为重试保留预算；QOJ 获取表单失败可在 30 秒总预算内尝试下一候选页面。
- 提交前会尝试读取当前账号已有记录（读取失败不会阻止提交，但不会根据旧列表猜测本次提交号）。POST 超时或断连不会自动重发代码，而是核对更大的提交号。
- Codeforces 仅跳转到 `/my` 不视为提交成功；在已读到提交前记录且未关闭等待时，最多用 12 秒核对新增提交号，未查到则标记为未确认且不重发。请先用 `submit status` 或网页核对。

### 评测状态解析

状态解析兼容纯文本、嵌套标签及状态提示属性：`Pending` / `Waiting` 显示为 `PENDING`，`Accept` / `Accepted` 显示为 `AC`，评测中显示为 `JUDGING`，其余结果使用 `WA`、`TLE`、`MLE`、`RE`、`CE` 等简写；无法识别的状态保留 `UNKNOWN`，不会按题名或耗时猜测结果。

## 代码打印模块（`print` / `printfile`）

### `print` 调用了 Windows 自带的 `print.exe`

Windows 的 `C:\Windows\System32\print.exe` 优先级可能高于 PATH 中的命令。请在 PowerShell profile 中定义 `function global:print { & "$env:USERPROFILE\.local\bin\printfile.exe" @args }`，或在 CMD 中直接使用 `printfile.exe` / `submit print`。

### 提示找不到 SumatraPDF

仅直接打印和 `-Preview` 预览需要 SumatraPDF（`--output` 导出 PDF 不依赖它）。请将便携版 `SumatraPDF-3.6.1-64.exe` 放入 `print/vendor/`，或设置环境变量 `XCPC_SUMATRA_PDF` 指向可执行文件路径。

### 提示 WSL / Ghostscript 调用失败

确认 WSL 发行版可用且已安装 `gs`：

```powershell
wsl -d Ubuntu-24.04 --exec which gs
```

如使用其他发行版名称，可通过环境变量 `XCPC_WSL_DISTRO` 指定。

### 提示 Playwright Chromium 缺失

在仓库目录安装与当前 `.venv` 匹配的 Chromium：

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```
