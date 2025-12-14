#!/bin/bash

# --- 变量设置 (请根据你的项目修改) ---
APP_NAME="netease-player"               # 应用程序名称 (可执行文件、包名、文件夹名)
MAIN_SCRIPT="netease-player.py"           # 你的主 Python 脚本
VERSION="1.0.1"                 # 包的版本号
MAINTAINER="muzihuaner <muzihuaner@qq.com>" # 维护者信息
DESCRIPTION="A clean/minimalist 163 music player built on PySide6 (Qt WebEngine)." # 包的简短描述
ARCH=$(dpkg --print-architecture)       # 自动检测当前系统的架构 (amd64, arm64等)

# --- 检查依赖 ---
echo "--- 检查依赖 ---"
if ! command -v pyinstaller &> /dev/null; then
    echo "错误: PyInstaller 未安装。请运行 'pip install pyinstaller'"
    exit 1
fi
if ! command -v dpkg-deb &> /dev/null; then
    echo "错误: dpkg-deb/build-essential 未安装。请运行 'sudo apt install build-essential'"
    exit 1
fi
if ! command -v upx &> /dev/null; then
    echo "警告: UPX (可执行文件压缩器) 未安装。为了最大程度优化体积，建议运行 'sudo apt install upx'"
    # 允许继续，但会跳过压缩步骤
    USE_UPX=0
else
    USE_UPX=1
    echo "检测到 UPX，将用于优化可执行文件体积。"
fi


# --- 1. PyInstaller 打包 ---
echo "--- 1. PyInstaller 打包: 制作单个无窗口可执行文件 ---"
# 自动检测项目使用的 Qt 绑定
QT_BINDING=""
if grep -Iq "from PySide6\|import PySide6" "$MAIN_SCRIPT"; then
    QT_BINDING="PySide6"
# ... (省略 PyQt5 检测逻辑，保持和原脚本一致) ...
fi

HIDDEN_ARGS=""
if [ "$QT_BINDING" = "PySide6" ]; then
    echo "检测到 Qt 绑定: PySide6"
    # ... (省略 hidden-import 逻辑，保持和原脚本一致) ...
    if grep -Iq "QtWebEngine" "$MAIN_SCRIPT" || grep -Iq "QtWebEngineWidgets" "$MAIN_SCRIPT"; then
        HIDDEN_ARGS+=" --hidden-import=PySide6.QtWebEngineWidgets --hidden-import=PySide6.QtWebEngineCore"
    fi
# ... (省略 PyQt5 hidden-import 逻辑，保持和原脚本一致) ...
else
    echo "未检测到 PySide6 或 PyQt5 导入，使用默认 hidden-import（如果需要请手动修改）"
fi

echo "使用的 hidden-import 参数: $HIDDEN_ARGS"

pyinstaller -F -w "$MAIN_SCRIPT" \
            --name "$APP_NAME" \
            --clean $HIDDEN_ARGS
if [ $? -ne 0 ]; then
    echo "错误: PyInstaller 打包失败。"
    exit 1
fi

# 可执行文件路径 (PyInstaller 默认输出到 dist 目录)
EXECUTABLE_PATH="./dist/$APP_NAME"
INITIAL_SIZE=$(du -h "$EXECUTABLE_PATH" | awk '{print $1}')

# --- 1.5. (新增) UPX 压缩优化 ---
if [ "$USE_UPX" -eq 1 ]; then
    echo "--- 1.5. UPX 压缩优化: 减小可执行文件体积 ---"
    upx -9 "$EXECUTABLE_PATH"
    if [ $? -eq 0 ]; then
        COMPRESSED_SIZE=$(du -h "$EXECUTABLE_PATH" | awk '{print $1}')
        echo "✅ 压缩成功! 初始大小: $INITIAL_SIZE -> 压缩后大小: $COMPRESSED_SIZE"
    else
        echo "警告: UPX 压缩失败，将使用未压缩的版本。"
    fi
fi

# --- 2. 准备 DEB 包的源目录结构 ---
# ... (保持和原脚本一致) ...
echo "--- 2. 准备 DEB 包的源目录结构 ---"
SOURCE_DIR="$APP_NAME-$VERSION"
rm -rf "$SOURCE_DIR"
mkdir -p "$SOURCE_DIR"
mkdir -p "$SOURCE_DIR/DEBIAN"
mkdir -p "$SOURCE_DIR/usr/local/bin" # 可执行文件通常放在这里
mkdir -p "$SOURCE_DIR/usr/share/applications" # .desktop 文件
mkdir -p "$SOURCE_DIR/usr/share/icons/hicolor/256x256/apps" # 图标文件

# 复制可执行文件
echo "--- 复制 PyInstaller 可执行文件到 DEB 目标目录 ---"
cp "$EXECUTABLE_PATH" "$SOURCE_DIR/usr/local/bin/$APP_NAME"
chmod 755 "$SOURCE_DIR/usr/local/bin/$APP_NAME"

# 复制图标文件 (假设你有一个 my-app.png 图标)
if [ -f "$APP_NAME.png" ]; then
    cp "$APP_NAME.png" "$SOURCE_DIR/usr/share/icons/hicolor/256x256/apps/$APP_NAME.png"
else
    echo "警告: 未找到 $APP_NAME.png 图标文件。应用可能没有桌面图标。"
fi


# --- 3. 创建 DEBIAN/control 文件 (元数据) ---
echo "--- 3. 创建 DEBIAN/control 文件 ---"
CONTROL_FILE="$SOURCE_DIR/DEBIAN/control"

# **关键优化点**: 架构设置为自动检测的 ARCH
cat <<EOF > "$CONTROL_FILE"
Package: $APP_NAME
Version: $VERSION
Section: utils
Priority: optional
Architecture: $ARCH
Maintainer: $MAINTAINER
Description: $DESCRIPTION
 This is a detailed description of your small application.
 It uses PyInstaller and UPX to create a single, highly compressed binary for minimal footprint.
EOF

# --- 4. 创建桌面启动文件 (.desktop) ---
# ... (保持和原脚本一致) ...
echo "--- 4. 创建 .desktop 启动文件 ---"
DESKTOP_FILE="$SOURCE_DIR/usr/share/applications/$APP_NAME.desktop"
cat <<EOF > "$DESKTOP_FILE"
[Desktop Entry]
Name=$APP_NAME
Comment=$DESCRIPTION
Exec=/usr/local/bin/$APP_NAME
Icon=$APP_NAME
Terminal=false
Type=Application
Categories=Utility;
EOF
chmod 644 "$DESKTOP_FILE"

# --- 5. 构建 DEB 包 ---
echo "--- 5. 构建 DEB 包 (使用 dpkg-deb) ---"
PACKAGE_OUTPUT_DIR="./"
PACKAGE_FILE="${APP_NAME}_${VERSION}_${ARCH}.deb" # 文件名包含架构信息

# 清理旧的 .deb 文件
rm -f "$PACKAGE_OUTPUT_DIR/$PACKAGE_FILE"

# 构建 .deb 文件
dpkg-deb --build "$SOURCE_DIR" "$PACKAGE_OUTPUT_DIR"
if [ $? -ne 0 ]; then
    echo "错误: dpkg-deb 构建失败。"
    exit 1
fi

echo "=========================================="
echo "✅ DEB 包构建成功!"
echo "文件路径: $PACKAGE_OUTPUT_DIR/$PACKAGE_FILE"
echo "=========================================="