# 🧹 Mac Disk Cleaner

一个基于 Python + Tkinter 的 macOS 磁盘空间清理工具，提供图形化界面帮助用户快速定位和清理占用磁盘空间的各类缓存与编译产物。

## ✨ 功能特性

- **📊 磁盘空间可视化**：顶部进度条实时显示 Data 卷使用情况，按使用率自动变色（绿/黄/红）
- **🔍 一键智能扫描**：后台线程扫描 19 个分类路径，结果以树形表格展示
- **🗑️ 选择性清理**：勾选需要清理的分类，确认后批量删除，支持全选/取消全选
- **📝 清理日志**：每次清理生成详细日志文件（`clean_log.txt`），包含成功/失败记录
- **🔄 自动重扫**：清理完成后自动重新扫描，直观对比释放效果
- **🛡️ 安全机制**：清理前弹窗确认，显示将要删除的项目和预估释放空间

## 📋 扫描分类

| 图标 | 分类 | 说明 |
|------|------|------|
| 🧪 | Rust/Cargo 编译产物 | `target`、`.rustup`、`.cargo/registry` |
| 📱 | Xcode 缓存 | iOS DeviceSupport、DerivedData、DocumentationCache、CoreSimulator |
| 📦 | GitHub 克隆仓库 | 本地 git 克隆项目 |
| 🎵 | SodaMusic 缓存 | 音乐播放缓存 |
| 🌐 | Chrome 浏览器缓存 | Caches + 用户数据 |
| 💬 | 微信缓存 | 微信 App 容器数据 |
| 🤖 | Ollama AI 模型 | AI 模型文件（含下载残片） |
| 📦 | Hermes Agent 状态 | 会话/配置数据 |
| 📦 | Bun/npm/pnpm 缓存 | Node.js 包管理器缓存 |
| 📦 | Gradle/NuGet/DotNet 缓存 | 构建工具缓存 |
| 🎮 | Unreal Engine / Twinmotion | 游戏引擎 |
| 📦 | Lingma/Trae IDE 缓存 | 灵码/Trae IDE 插件数据 |
| 🧹 | 系统 `.cache` | 通用系统缓存 |
| 📦 | Homebrew/Anaconda | 系统级缓存 |
| 🗑️ | Lima/Colima VM 残留 | 容器运行时 VM 数据 |
| 🎮 | Genymotion/Epic 等 | 模拟器/游戏平台 |
| 📝 | Claude Code 缓存 | 会话缓存 |

## 🚀 使用方法

### 方式一：直接运行脚本

```bash
./clean.sh
```

### 方式二：Python 直接运行

```bash
python3 cleaner.py
```

### 操作步骤

1. 启动程序后会自动开始首次扫描
2. 扫描完成后，树形表格会显示各分类的大小和说明
3. 勾选需要清理的分类（默认全选）
4. 点击 **"🗑️ 清理选中"** 按钮
5. 确认弹窗中查看将要删除的内容，点击确定执行清理
6. 清理完成后自动重新扫描，查看释放效果

## 🛠️ 技术栈

- **语言**：Python 3
- **GUI 框架**：Tkinter（Python 标准库，无需额外安装）
- **依赖**：零外部依赖，开箱即用

## 📁 项目结构

```
Mac-Disk-Cleaner/
├── cleaner.py      # 主程序（Python GUI 应用）
├── clean.sh        # 启动脚本
├── clean_log.txt   # 清理日志（运行后生成）
└── README.md       # 项目说明
```

## ⚠️ 注意事项

- 部分缓存删除后可能需要重新下载或生成，请谨慎选择
- 删除操作不可撤销，建议先查看"说明"列再决定是否清理
- 某些系统级缓存（如 `Library/Caches`）可能影响正在运行的程序
- 清理完成后建议重启相关应用以使更改生效

## 📄 许可证

MIT License
