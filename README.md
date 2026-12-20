# 快速马赛克工具 (MosaicTool)

中文 | [English](README.en.md)

![快速马赛克工具界面](docs/screenshot.png)

轻量图片马赛克编辑器，基于 Python **tkinter + Pillow**，无需联网、单文件、秒开。

**[下载 Windows 版](../../releases)**（双击即用，无需安装 Python）：单文件版 `MosaicTool-vX-win64.exe`；若你的运行环境限制单文件解压（如低完整性会话），用 `portable.zip` 解压后运行文件夹内的 exe

## 运行

```bat
run.bat
```

或手动：

```bat
python mosaic_tool.py
```

自动打开示例图：

```bat
python make_sample.py && python mosaic_tool.py sample.png
```

> 依赖仅 `Pillow`（`pip install -r requirements.txt`），tkinter 为 Python 标准库自带。

## 功能

- **画笔马赛克**：左键在图上涂抹即打马赛克，实时流畅
- **画笔大小**：滑杆调节（4~200 px），滑块旁与状态栏实时显示数值，画笔圈随鼠标移动
- **马赛克强度**：滑杆调节块大小（2~64 px），值越大马赛克越粗
- **橡皮擦**：右键随时涂抹擦除恢复原图；或切换"橡皮擦"模式用左键
- **拖拽打开**：直接把图片文件拖进窗口自动加载
- **另存副本**：一键在原图同目录保存 `原名_mosaic.原格式`（重复点击覆盖同名副本，不弹对话框；无原路径时退回保存对话框）
- **全图马赛克**：一键给整张图打马赛克（可撤销）
- **清除全部**：一键恢复原图（可撤销）
- **撤销 / 重做**：按笔画记录，Ctrl+Z / Ctrl+Y
- **缩放 / 平移**：滚轮以鼠标为中心缩放（3%~3200%），中键拖拽平移，适应窗口
- **预览原图**：勾选后显示原图以便对比（涂抹会暂停）
- **界面双语**：自动跟随系统区域设置显示中文或英文界面；也可用 `--lang zh` / `--lang en` 强制指定
- 支持 PNG / JPEG / BMP / WebP / GIF / TIFF 打开与保存（写入 JPEG 时自动去除透明通道）

## 快捷键

| 快捷键          | 功能         |
| --------------- | ------------ |
| Ctrl+O          | 打开图片     |
| Ctrl+S          | 保存（覆盖原文件） |
| Ctrl+Shift+S    | 另存副本 `原名_mosaic.原格式` |
| Ctrl+Z          | 撤销         |
| Ctrl+Y          | 重做         |
| Ctrl+P          | 预览原图     |
| Ctrl+0          | 适应窗口     |
| `+` / `-`       | 放大 / 缩小  |
| Esc             | 取消当前笔画 |
| 拖拽图片到窗口  | 自动打开     |
| 左键拖动        | 马赛克涂抹   |
| 右键拖动        | 橡皮擦       |
| 中键拖动        | 平移         |
| 滚轮            | 缩放(以鼠标为中心) |

## 打包成 exe

**一键打包**（生成图标并打包，自动安装 PyInstaller）：

```bat
build.bat
```

手动分步：

```bat
python make_icon.py                                   @ 生成 icon.ico
pip install pyinstaller tkinterdnd2
pyinstaller --onefile --windowed --name 马赛克工具 --icon icon.ico --collect-all tkinterdnd2 mosaic_tool.py
```

产物：`dist\马赛克工具.exe`（约 32MB 单文件，双击即用，无需安装 Python），带马赛克风格应用图标，支持拖拽打开图片（`--collect-all tkinterdnd2` 会把拖拽所需的 tkdnd 库一并打包）。

> PyInstaller 安装时的 "not on PATH" 警告可忽略（我们通过 `python -m PyInstaller` 调用）。

## 自测

```bat
python mosaic_tool.py --selftest
```

输出 `SELFTEST OK` 表示核心逻辑（涂抹/撤销/重做/擦除/全图/缩放/保存）全部通过。

## 许可证

[MITNC-1.0](LICENSE) © 2026 GirandolA-YH
