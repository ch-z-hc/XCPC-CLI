# 交题使用指南

`submit` 面向算法竞赛的命令行交题流程，支持 Codeforces（含 Gym）与 QOJ。交题和弹出本机浏览器登录仅需 **Python 3.8+** 标准库（弹窗登录需图形界面及 Chrome / Firefox），建议安装 `curl_cffi` 以使用浏览器兼容的 TLS 连接。

## 安装

### Windows（PowerShell）

安装 Python 3.12+ 与 Chrome，在仓库根目录运行：

```powershell
.\scripts\install.ps1
```

脚本会在仓库目录创建统一 `.venv`（安装 `requirements.txt` 与 `print/requirements.txt`），并在 `%USERPROFILE%\.local\bin` 生成 `submit.cmd` 与 `printfile.exe`。将 `%USERPROFILE%\.local\bin` 加入用户 `Path` 后，可在任意比赛目录直接执行 `submit`。

Windows 登录配置保存在 `%APPDATA%\qoj-xcpc\config.json`，Chrome 登录窗口使用位于 `%USERPROFILE%\.local\share\qoj-xcpc\chromium-profile` 的独立浏览器配置。

### Linux / macOS

Debian / Ubuntu 不要使用 `sudo pip`；若目录位于 VirtualBox 共享文件夹中，不要在该目录创建虚拟环境（无法创建 symlink）。

```bash
chmod +x submit scripts/install.sh
./scripts/install.sh
python3 submit login
```

`scripts/install.sh` 会将虚拟环境创建在 `~/.local/share/qoj-xcpc/venv`。无图形界面或未安装浏览器时，可使用 `python3 submit login --manual` 粘贴 Cookie。

## 1. 选择 OJ 并登录

```powershell
submit cf            # 或 submit qoj
submit login
submit check         # 联网验证登录状态
```

- Windows 默认依次查找本机 Chrome、Edge 与 Firefox（`ProgramFiles` / `ProgramFiles(x86)` / `LOCALAPPDATA`），Chromium 系列通过 DevTools 获取当前站点的 Cookie 与 User-Agent；Linux 优先复用日常 Firefox 会话。
- 指定站点登录：`submit login cf` 或 `submit login qoj`。
- 换账号：在浏览器退出后再执行 `submit login`；`submit logout` 仅清除本地保存的登录状态。
- QOJ 兼容新版 `__Host-UOJSESSID` / `__Host-UOJREMEMBER` 与旧版 `UOJSESSID` / `uoj_remember_token` Cookie。
- Codeforces 弹窗登录后会联网校验当前页面是否已显示对应账号，未通过校验不会覆盖本地已有登录配置。

## 2. 绑定比赛

使用比赛 UID，或通过 `init` / `contest` 传入完整 URL（Gym 与 `training.qoj.ac` 建议使用完整 URL）：

```powershell
submit cf
submit 2044                                    # Codeforces 场次
submit init https://codeforces.com/gym/105505  # Codeforces Gym

submit qoj
submit 1234                                    # QOJ 场次
submit init https://training.qoj.ac/contest/1234
```

也可一步绑定：`submit cf 2044`。查看当前 OJ：`submit oj`。绑定结果写入当前目录的 `.qoj.json`（Windows 全局安装模式下不再向比赛目录复制多余的 `submit` 副本）。

## 3. 提交与等待评测

```powershell
submit a.cpp
submit b.cpp --lang C++23
submit sol.cpp -p D
submit -p D -l cpp -y sol.cpp   # 兼容 DOMjudge 选项前置与 --language / 语言简写
submit a.cpp -y
```

- 题号取文件名前缀：`a.cpp` → A，`c.py` → C；Codeforces 的 easy / hard 分题中，`c1.cpp` 交 C1（无 C1 时交 C），`c2.cpp` 同理。
- `.cpp` / `.cc` 默认 C++20（Codeforces 对应 GNU G++20，不会误选 GNU GCC C），`.py` 默认 PyPy3，可用 `-l` / `--lang` / `--language` 覆盖（兼容 `cpp`、`cpp23`、`c`、`py`、`py3`、`pypy`、`java`、`kt`、`rs` 等简写），选项写在文件名前后均可。
- 提交前会提示比赛名、题目、文件、语言以及文件是否可能为旧代码；Codeforces 在发送代码前还会校验目标页路径、登录账号、CSRF token 与提交表单，避免误发到首页或登录页。
- 提交成功后默认自动轮询评测状态（`PENDING`、`JUDGING`、`AC`、`WA`、`TLE` 等），默认最多等待 300 秒；按 Ctrl+C 只停止等待，不取消提交。

```powershell
submit a.cpp                 # 提交并等待评测结果
submit a.cpp --no-wait       # 确认交上去后退出
submit a.cpp --wait 600      # 最多等待 10 分钟
submit watch 123456          # 继续跟踪指定提交
```

## 常用命令

```powershell
submit oj                      # 查看当前 OJ
submit qoj                     # 选择 QOJ
submit cf                      # 选择 Codeforces
submit problems                # 题目列表
submit status                  # 自己在本场的全部提交（自动翻页）
submit status -n 20            # 只显示最近 20 条（-n 0 表示全部）
submit status --handle alice   # 查询 Codeforces 公开场次指定账号提交
submit watch 123456 --handle alice
submit whoami                  # 立即显示本地账号（不联网）
submit whoami --check          # 联网验证登录是否有效
submit check                   # 同 whoami --check
submit print a.cpp -Preview    # 调用统一仓库内的代码打印模块
```

- `status` 按提交号从新到旧输出提交 ID、题号、状态和提交时间四列。普通公开 Codeforces 场次优先使用官方 API（`contest.status`）按用户名回读，时间按本机时区显示，部分得分会显示分数；网页回读则保留网页原始时间（无法解析时显示 `-`）。
- 登录失效、页面未确认当前账号或抓取失败时会直接报错，不会误报为“没有提交”。
- `whoami` 默认不联网；`check` / `whoami --check` 才会联网验证（默认 15 秒总预算，可用 `--timeout 30` 调整）。

## 注意事项

- QOJ 交互题（Anna / Bruno）请改用网页提交。
- 登录配置（`%APPDATA%\qoj-xcpc\config.json` 或 `~/.config/qoj-xcpc/config.json`）与比赛配置 `.qoj.json` 均不要提交到 Git。

## 开发验证

```powershell
python -m unittest discover -s tests -p "test_*.py"
```

回归测试使用模拟页面与网络，不会向 OJ 发送真实提交，也不会向打印机发送任务。
