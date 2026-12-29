# 交题使用指南

`submit` 支持 Codeforces（含 Gym）和 QOJ。交题脚本可用 Python 3.8+ 标准库运行，安装脚本还会装上 `curl_cffi`。弹窗登录需要图形桌面和浏览器。

## 安装

### Windows（PowerShell）

建议用 Python 3.12+。在仓库根目录运行以下命令，只交题时可加 `-SkipPrintDeps`，需要[打印](print-guide.md)时可加 `-InstallBrowser` 一并安装 Playwright Chromium。

```powershell
.\scripts\install.ps1
```

脚本在仓库内创建 `.venv`，在 `%USERPROFILE%\.local\bin` 写入 `submit.cmd`、`printfile.exe` 和 `xcpc-cli.root`。把这个目录加入用户 `Path`，重新打开终端并运行 `submit --version`。要直接在当前窗口试用，可运行以下命令。

```powershell
$env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
submit --version
```

两个启动器都依赖原仓库。移动仓库后重新运行安装脚本。即使跳过打印依赖，安装器也会调用 .NET Framework 的 `csc.exe` 编译打印启动器。

### Linux / macOS

在仓库根目录运行以下命令。安装脚本只准备交题环境，下面的 `export` 让当前终端能在其他目录调用 `submit`。

```sh
./scripts/install.sh
export PATH="$PWD:$PATH"
submit --version
```

虚拟环境默认放在 `~/.local/share/qoj-xcpc/venv`，可通过 `XDG_DATA_HOME` 或 `QOJ_SUBMIT_VENV` 调整。Debian / Ubuntu 若缺少 `venv`，先安装 `python3-venv`。不需要 `sudo pip`。

## 1. 选择 OJ 并登录

```sh
submit login cf          # QOJ 用 submit login qoj
submit whoami            # 读取本地账号
submit check             # 联网验证登录状态
```

- Windows 依次查找 Chrome、Edge 和 Firefox。Chrome 和 Edge 使用独立配置目录 `%USERPROFILE%\.local\share\qoj-xcpc\chromium-profile`。Linux 优先尝试复用 Firefox 会话。
- macOS 默认桌面、无图形界面或找不到浏览器时，运行 `submit login cf --manual` 或 `submit login qoj --manual`，按提示粘贴自己的 Cookie。QOJ 支持新旧两种 Cookie 格式。
- 换账号时先在浏览器退出，再运行 `submit login`。`submit logout` 清除本地登录记录，日常浏览器可能仍保持登录。
- `submit check` 等同于 `submit whoami --check`，默认超时 15 秒，可用 `submit check --timeout 30` 调整。

登录配置保存在 Windows 的 `%APPDATA%\qoj-xcpc\config.json` 或 Linux / macOS 的 `~/.config/qoj-xcpc/config.json`（遵循 `XDG_CONFIG_HOME`）。不要分享登录配置或把它和比赛目录里的 `.qoj.json` 提交到 Git。

## 2. 绑定比赛

每场比赛用一个目录。进入比赛目录，按目标站点选一条命令，把示例编号换成本场编号。

```sh
submit cf 2044
submit gym 105505
submit qoj 1234
```

也可以用 `submit init` 或 `submit contest` 传完整 URL。不同域名分别登录，例如使用训练站时先运行 `submit login --site https://training.qoj.ac`，再运行 `submit init https://training.qoj.ac/contest/1234`。

- 加上 `--template` 可按题号生成 `a.cpp`、`b.cpp` 等文件，跳过已有文件。用 `submit problems` 查看题目列表。
- `submit cf` 或 `submit qoj` 选择默认站点，随后可直接用 `submit 2044` 绑定比赛。`submit oj` 只显示默认站点。
- 绑定时会写入当前目录的 `.qoj.json`，并缓存最近绑定的比赛。交题和查状态时先在当前目录及上级目录查找 `.qoj.json`，找不到时才回退到缓存。仅切换默认站点不会改变已有绑定。
- Linux / macOS 绑定时还会把脚本复制到比赛目录，覆盖同名的 `submit` 文件。Windows 全局启动器会跳过这一步。

## 3. 提交与等待评测

```sh
submit a.cpp --dry-run         # 核对本地识别结果，不提交
submit a.cpp                   # 确认后提交 A 题
submit sol.cpp -p D -l cpp23   # 指定 D 题和 C++23
submit -p D -l cpp sol.cpp     # 选项也可写在文件名前
```

- 默认按文件名前缀识别题号，`a.cpp` 对应 A，`c1.cpp` 优先匹配 C1，缺少 C1 时再匹配 C。用 `-p` 或 `--problem` 指定题号。
- `.cpp`、`.cc` 优先选 C++20，`.py` 优先选 PyPy3。用 `-l`、`--lang` 或 `--language` 指定语言，支持 `cpp`、`cpp23`、`c`、`py`、`py3`、`pypy`、`java`、`kt`、`rs` 等简写。实际可选语言以提交页为准。
- 提交前会显示比赛、题目、文件、修改时间和语言。回车确认，输入 `n` 取消。`-y` 跳过确认。QOJ 的 Anna / Bruno 交互题请用网页提交。
- 默认等待评测最多 300 秒。`--wait 600` 改为 10 分钟，`--no-wait` 跳过等待。等待期间按 Ctrl+C 不会取消已发送的提交。若没确认提交号，先查记录，不要直接重交。

## 4. 查评测结果

```sh
submit status                       # 本场全部可见提交
submit status -n 20                 # 最近 20 条
submit watch 123456                 # 跟踪一个提交号
submit status --handle alice        # Codeforces 公开场次
submit watch 123456 --handle alice
```

`status` 按提交号从新到旧显示 ID、题号、状态和提交时间。普通 Codeforces 公开场次优先用官方 API，时间按本机时区显示，返回分数时一并列出。网页回读保留原时间，无法解析时显示 `-`。`--handle` 只指定查询对象，仍需在本机登录。Gym 不走公开场次 API。

用 `submit --help` 查看子命令，`submit a.cpp --help` 查看提交选项。网络错误和提交号未确认等情况见[常见问题](troubleshooting.md)。

## 开发验证

在仓库根目录运行以下离线测试。测试使用模拟页面和网络，不向 OJ 交题或向打印机发送任务。

```sh
python -X utf8 -m unittest discover -s tests -p "test_*.py"
```

## 上游说明

`submit` 和 `tests/test_submit.py` 衍生自 Junlin Ye 的 [ushg8877/qoj-submit](https://github.com/ushg8877/qoj-submit)（基线提交 `652b344`）。QOJ 的 `__Host-UOJSESSID` 和 `__Host-UOJREMEMBER` 兼容处理参考了 `nuo0930` 的 [PR #1](https://github.com/ushg8877/qoj-submit/pull/1) 和 [PR #2](https://github.com/ushg8877/qoj-submit/pull/2)。引入时上游未附带开源许可证文件，原代码版权归原作者所有。
