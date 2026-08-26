# LAN File Sync Skill — 局域网文件实时同步

## 概述

在局域网内两台（或多台）电脑间实时同步指定文件夹。基于 aiohttp + WebSocket + UDP 设备发现。

**核心特性**：
- 文件变更近实时同步（无需确认）
- UDP 广播自动发现局域网内其他节点
- Web 管理面板（`http://{本机IP}:9876`）
- 支持手动连接指定 IP:Port
- 一键启动/停止文件监控

## 前置条件

```bash
pip install aiohttp watchdog
```

## 启动

```bash
# 默认端口 9876，同步目录为脚本所在文件夹
python E:\aiworkspace\串流测试\sync_server.py

# 自定义端口和目录
python E:\aiworkspace\串流测试\sync_server.py --port 8888 --dir "C:\MySyncFolder"
```

启动后控制台会显示本机 IP 和 Web UI 地址。

## 使用流程

1. **两台电脑上分别启动** `sync_server.py`
2. 打开 Web 面板：`http://{本机IP}:9876`
3. 面板会**自动发现**同一局域网内的其他节点
4. 点击"开始监控"按钮，文件变更将自动同步
5. 也可在面板中手动输入对方 IP:Port 连接

## Web 面板功能

| 区域 | 功能 |
|------|------|
| 本机信息 | 显示主机名、IP、端口、同步目录、监控状态 |
| 已发现设备 | 列出局域网内节点，显示连接状态，支持手动断开 |
| 手动连接 | 输入 IP:Port 连接未自动发现的设备 |
| 同步日志 | 实时显示文件变更、连接/断开事件 |

## 文件同步规则

- 支持子目录递归同步
- 单个文件 ≤50MB 内联传输
- 自动忽略 `.git`、`node_modules`、`__pycache__`、`.sync_temp`
- 文件删除也会同步

## VMware 测试

在同一台电脑上运行两个实例进行测试：

```powershell
# 终端 1 — 模拟电脑 A（端口 9876）
python E:\aiworkspace\串流测试\sync_server.py --port 9876

# 终端 2 — 模拟电脑 B（端口 9877，另建测试目录）
New-Item -ItemType Directory -Path "E:\aiworkspace\串流测试_peer" -Force
python E:\aiworkspace\串流测试\sync_server.py --port 9877 --dir "E:\aiworkspace\串流测试_peer"
```

然后在 Web 面板（A 的 `http://127.0.0.1:9876`）中手动连接到 `127.0.0.1:9877`。

## 项目文件

| 文件 | 说明 |
|------|------|
| `sync_server.py` | 主服务：aiohttp WebSocket + HTTP API + 静态文件 |
| `file_watcher.py` | watchdog 文件监控（增/删/改事件） |
| `discovery.py` | UDP 广播 LAN 设备发现 |
| `web_ui/index.html` | 前端管理面板（纯 HTML/CSS/JS） |

## 故障排查

- **无法发现对方**：检查防火墙是否放行 UDP 9999 + TCP 9876
- **连接失败**：确认两台电脑在同一子网，能互相 ping 通
- **文件未同步**：确认双方都已"开始监控"
