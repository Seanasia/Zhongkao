# 倒计时

仅使用 Python 标准库（Tkinter、SQLite），支持 Windows、macOS、Linux。

Windows 安装含 Tcl/Tk 的 Python 3 后，双击 `启动倒计时.bat`。
其他系统运行 `python3 countdown.py`。

主界面只有两行：

```text
距离中考还有 X 天
距离二诊还有 X 天
```

右键窗口选择“修改日期”，或按 Ctrl+E。日期格式为 `YYYY-MM-DD`，留空表示未设置，显示 `--`。没有预设考试日期。

按本机日历日期计算天数，当天和过去的日期显示 0。日期保存到 SQLite，重启后保留；运行时每秒重新读取数据库。旧版用户保存过的中考日期会保留，旧版示例日期不再使用。

数据库表为 `exams`，字段为 `name`（中考、二诊）和 `exam_date`（YYYY-MM-DD 或 NULL）。

数据库是程序同一文件夹中的 `countdown.sqlite3`，首次启动自动创建，没有预设日期。直接运行脚本时在 `countdown.py` 旁，打包后在 `countdown.exe` 旁；从其他工作目录启动也不改变数据库位置。程序所在文件夹需要可写。

如果旧版本已经保存过日期，先关闭程序，将旧数据库复制到程序旁即可继续使用。旧版 Windows 路径为 `%LOCALAPPDATA%\ZhongkaoCountdown\countdown.sqlite3`，macOS 路径为 `~/Library/Application Support/ZhongkaoCountdown/countdown.sqlite3`，Linux 默认在 `~/.local/share/ZhongkaoCountdown/countdown.sqlite3`。

## Windows 一键打包 exe

1. 安装 Python 3.10 或更高版本，包含 Tcl/Tk，建议加入 PATH。
2. 将 `一键打包exe.bat` 和 `countdown.py` 放在同一文件夹，双击该 bat。
3. 成功后在同一文件夹得到 `countdown.exe`，双击运行即可，无需再安装 Python。

脚本在 `.venv-build` 中创建独立打包环境，首次联网安装 PyInstaller。程序运行代码仍仅使用标准库，PyInstaller 只在打包时使用。输出为不带控制台的单文件 exe，打包不会覆盖数据库。分享时将 exe 和数据库一起复制可保留日期；只复制 exe 时首次运行会创建空数据库。重新打包前关闭正在运行的 exe。

Windows exe 必须在 Windows 上打包，不能在 macOS 上交叉生成。详见 [PyInstaller 官方说明](https://www.pyinstaller.org/en/stable/)。

测试：`python3 -m unittest -v`，Windows 使用 `py -3 -m unittest -v`。
