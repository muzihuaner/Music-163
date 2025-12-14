# 网易云音乐网页播放器

一个基于 Python 和 Qt 框架的网易云音乐网页播放器应用，提供简洁的桌面客户端体验。

## 📋 项目简介

该项目将网易云音乐网页版集成到一个独立的桌面应用程序中，通过 PySide6（Qt 框架的 Python 绑定）实现跨平台支持。用户可以在本地桌面直接访问网易云音乐，享受完整的音乐播放体验。

## ✨ 主要特性

- 🎵 **完整的网易云音乐功能** - 集成网易云音乐网页版的所有功能
- 🖥️ **跨平台支持** - 支持 Linux、Windows 等多个操作系统
- 🍪 **持久化存储** - 自动保存登录状态和用户偏好设置
- 🎨 **桌面集成** - 菜单栏快捷操作，支持全屏切换
- 📦 **打包分发** - 提供 DEB 包便于 Linux 系统安装

## 🛠️ 技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| **Python** | 3.x | 主开发语言 |
| **PySide6** | - | Qt 框架的 Python 绑定 |
| **PyWebEngine** | - | 网页引擎组件 |
| **PyInstaller** | - | 应用打包工具 |

## 📦 安装方法

### 方式一：使用 DEB 包安装（推荐用于 Debian/Ubuntu）

```bash
sudo apt install ./netease-player_1.0.1_amd64.deb
```

### 方式二：从源代码运行

#### 1. 克隆项目
```bash
git clone <项目仓库地址>
cd Music-163
```

#### 2. 创建虚拟环境
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# 或
.venv\Scripts\activate  # Windows
```

#### 3. 安装依赖
```bash
pip install -r requirements.txt
```

#### 4. 运行应用
```bash
python netease-player.py
```

## 🏗️ 项目结构

```
Music-163/
├── netease-player.py           # 主应用程序
├── netease-player.spec         # PyInstaller 打包配置
├── build.sh                    # 构建脚本
├── requirements.txt            # Python 依赖列表
├── README.md                   # 项目说明文档
├── LICENSE                     # 许可证
└── netease-player-1.0.1/       # 打包文件目录
    └── DEBIAN/                 # DEB 包配置
        ├── control             # DEB 包控制文件
        └── usr/
            ├── local/bin/      # 可执行文件
            └── share/          # 共享资源
                ├── applications/  # 桌面快捷方式
                └── icons/         # 应用图标
```

## 🚀 构建与打包

### 打包成独立可执行文件

```bash
pyinstaller netease-player.spec
```

输出文件将在 `build/` 目录中生成。

### 生成 DEB 包

```bash
bash build.sh
```

DEB 包将在项目根目录生成为 `netease-player_x.x.x_amd64.deb`。

## 🔧 配置说明

### 主要配置项

在 `netease-player.py` 中可以配置：

- `ICON_PATH` - 应用图标路径
- `HOME_URL` - 默认加载的网易云音乐网址（默认为 `https://music.163.com/st/webplayer`）
- `PROFILE_NAME` - WebEngine 配置文件名称

## 📱 使用方法

1. **启动应用** - 运行程序后将自动打开网易云音乐网页
2. **登录账户** - 在首次使用时使用网易云账户登录
3. **菜单操作** - 通过菜单栏快速执行常用操作
4. **全屏播放** - 按 F11 或使用菜单切换全屏模式
5. **持久化登录** - 登录状态和 Cookie 会自动保存

## 🔐 注意事项

- 首次运行时需要能够访问网易云音乐网站
- 确保已安装所有必需的 Python 依赖
- 某些功能可能受网易云官方政策影响

## 📝 系统要求

- **操作系统**: Linux (Debian/Ubuntu)、Windows、macOS
- **Python**: 3.8 或更高版本
- **内存**: 最低 512 MB
- **网络**: 需要能访问网易云音乐

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 [查看 LICENSE 文件](./LICENSE)

## ❓ 常见问题

### Q: 应用无法连接网易云音乐？
A: 请确保网络连接正常，并且能够访问 `music.163.com`。

### Q: 登录状态无法保存？
A: 检查应用数据目录是否有写入权限。

### Q: 如何卸载应用？
A: 对于 DEB 包：`sudo apt remove netease-player`

## 📞 获取帮助

- 查看项目 [Issue 页面](../../issues)

---
