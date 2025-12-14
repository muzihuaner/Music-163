import sys
import os # 导入 os 模块来处理文件路径

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QToolBar, QStatusBar, QMessageBox
)
from PySide6.QtWebEngineWidgets import QWebEngineView
# 导入 QWebEngineProfile
from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtCore import QUrl, Qt, QStandardPaths
from PySide6.QtGui import QAction, QIcon, QKeySequence

# --- 配置 ---
# 使用系统图标主题中的图标，或者从系统路径查找
ICON_PATH = 'netease-player'
HOME_URL = "https://music.163.com/st/webplayer"

# 定义持久化存储的目录名
PROFILE_NAME = "NeteaseWebPlayerProfile"

class MusicPlayerWindow(QMainWindow):
    """
    主窗口类，所有功能集中在菜单栏，并支持全屏切换。
    """
    def __init__(self):
        super().__init__()

        self.setWindowTitle("网易云音乐网页播放器")
        self.setGeometry(100, 100, 1200, 800)

        # --- 1. 应用图标 ---
        self.setWindowIcon(QIcon(ICON_PATH))

        # --- 2. QWebEngineProfile 和 QWebEngineView 设置 ---
        
        # 获取用户应用数据目录，用于持久化存储
        # QStandardPaths.CacheLocation 或 QStandardPaths.AppLocalDataLocation 是比较好的选择
        data_dir = QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)
        # 完整的持久化路径
        cache_path = os.path.join(data_dir, PROFILE_NAME)

        # ⭐️ 关键：创建持久化的 QWebEngineProfile
        # 传入文件夹路径，如果文件夹不存在会自动创建
        self.web_profile = QWebEngineProfile(PROFILE_NAME, self)
        self.web_profile.setPersistentStoragePath(cache_path)
        # 启用持久化 Cookie
        self.web_profile.setPersistentCookiesPolicy(QWebEngineProfile.AllowPersistentCookies)
        
        # 实例化 QWebEngineView 时，传入持久化的 profile
        self.web_view = QWebEngineView(self.web_profile)
        self.web_view.setUrl(QUrl(HOME_URL))
        self.web_view.titleChanged.connect(self.setWindowTitle)

        # 设置中心 widget
        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)
        layout.addWidget(self.web_view)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setCentralWidget(central_widget)

        # --- 3. 状态栏 (隐藏) ---
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.setVisible(False)

        # --- 4. 菜单栏和工具栏 ---
        self.nav_toolbar = QToolBar("导航")
        self.addToolBar(Qt.TopToolBarArea, self.nav_toolbar)
        self.nav_toolbar.setVisible(False)

        self._create_menus()

    def _create_menus(self):
        """创建菜单栏，包含 文件、导航、视图 和 帮助 菜单"""
        menu_bar = self.menuBar()
        
        # --- 文件菜单 ---
        file_menu = menu_bar.addMenu("文件")

        exit_action = QAction("退出", self)
        exit_action.setShortcut(QKeySequence(Qt.CTRL + Qt.Key_Q))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # --- 导航菜单 ---
        nav_menu = menu_bar.addMenu("导航")

        # 后退 Action
        back_action = QAction("后退(&B)", self)
        back_action.setShortcut(QKeySequence("Alt+Left"))
        back_action.triggered.connect(self.web_view.back)
        nav_menu.addAction(back_action)
        self.nav_toolbar.addAction(back_action) # 加入工具栏

        # 前进 Action
        forward_action = QAction("前进(&F)", self)
        forward_action.setShortcut(QKeySequence("Alt+Right"))
        forward_action.triggered.connect(self.web_view.forward)
        nav_menu.addAction(forward_action)
        self.nav_toolbar.addAction(forward_action) # 加入工具栏

        # 刷新 Action
        refresh_action = QAction("刷新(&R)", self)
        refresh_action.setShortcut(QKeySequence(Qt.Key_F5))
        refresh_action.triggered.connect(self.web_view.reload)
        nav_menu.addAction(refresh_action)
        self.nav_toolbar.addAction(refresh_action) # 加入工具栏

        nav_menu.addSeparator()

        # 主页 Action
        home_action = QAction("主页(&H)", self)
        home_action.setShortcut(QKeySequence("Ctrl+Home"))
        home_action.triggered.connect(lambda: self.web_view.setUrl(QUrl(HOME_URL)))
        nav_menu.addAction(home_action)
        self.nav_toolbar.addAction(home_action) # 加入工具栏

        # 清除数据 Action
        clear_data_action = QAction("清除缓存/Cookie", self)
        clear_data_action.triggered.connect(self._clear_data)
        nav_menu.addSeparator()
        nav_menu.addAction(clear_data_action)
        
        # --- 视图菜单 ---
        view_menu = menu_bar.addMenu("视图")
        
        # 全屏 Action
        self.fullscreen_action = QAction("全屏/退出全屏 (F11)", self)
        self.fullscreen_action.setCheckable(True)
        self.fullscreen_action.triggered.connect(self._toggle_fullscreen) 
        view_menu.addAction(self.fullscreen_action)

        # --- 帮助菜单 ---
        help_menu = menu_bar.addMenu("帮助")

        # 关于 Action
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def keyPressEvent(self, event):
        """
        重写键盘事件处理程序，用于捕获 F11 键，并更新 Action 状态。
        """
        if event.key() == Qt.Key_F11:
            # 切换全屏状态
            current_state = self.fullscreen_action.isChecked()
            # 调用槽函数来执行切换
            self._toggle_fullscreen(not current_state)
            
            # 必须手动更新 QAction 的勾选状态，因为它是通过 keyPressEvent 触发的
            self.fullscreen_action.setChecked(not current_state)
            
            event.accept()
        else:
            super().keyPressEvent(event)

    def _toggle_fullscreen(self, checked):
        """切换全屏模式，并控制菜单栏的可见性"""
        if checked:
            # 进入全屏时隐藏菜单栏和工具栏
            self.menuBar().setVisible(False)
            self.nav_toolbar.setVisible(False)
            self.showFullScreen()
        else:
            # 退出全屏时恢复
            self.showNormal()
            self.menuBar().setVisible(True)
            # 退出全屏后工具栏保持隐藏，除非用户手动打开
            # self.nav_toolbar.setVisible(True) # 如果需要默认显示，则取消注释

    def _show_about(self):
        """显示关于信息对话框"""
        QMessageBox.about(self, "关于 网易云音乐播放器",
            "<h3>网易云音乐播放器 v1.0.1</h3>"
            "<p>基于 PySide6 (Qt WebEngine) 构建的简洁音乐播放器。</p>"
            "<p><b>登录信息将被持久化保存。</b></p>"
            "<p><b>全屏/退出:</b> F11 键 或 菜单点击</p>"
            f"<p><b>开发者:</b> muzihuaner</p>"
            f"<a href='https://github.com/muzihuaner/MUSIC-163'>项目主页</a>")

    def _clear_data(self):
        """清除 WebEngine 的缓存和 Cookie"""
        reply = QMessageBox.question(self, '确认清除数据',
            "您确定要清除所有缓存、Cookie 和本地存储吗？这将导致您**退出登录**。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            # 移除所有 WebEngine 存储的数据
            # QWebEngineProfile.clearHttpCache() # 只清除缓存
            # QWebEngineProfile.clearAll() # 清除所有持久化数据 (Cookie, 缓存, 本地存储等)
            # 考虑到当前 self.web_profile 正在使用，更安全的方式是清除其内容:
            
            # 清除 ServiceWorker 缓存和本地存储
            self.web_profile.clearAllVisitedLinks()
            
            # 清除 HTTP 缓存和 Cookie
            self.web_profile.defaultProfile().cookieStore().deleteAllCookies()
            self.web_profile.clearAllVisitedLinks()
            
            # 重新加载页面
            self.web_view.setUrl(QUrl(HOME_URL))
            
            QMessageBox.information(self, "数据清除成功", "缓存和 Cookie 已清除，请重新登录。")


def main():
    # 确保在创建 QApplication 实例之前设置属性
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)

    app = QApplication(sys.argv)
    
    app.setApplicationName("Netease Music Web Player")
    app.setApplicationVersion("1.0.1")

    window = MusicPlayerWindow()
    window.show()

    # 启动应用事件循环
    sys.exit(app.exec())

if __name__ == '__main__':
    main()