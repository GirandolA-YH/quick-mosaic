#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速马赛克工具 (MosaicTool)
================================
基于 tkinter + Pillow 的轻量图片马赛克编辑器。

功能:
  - 打开(支持拖拽图片进窗口自动加载) / 保存 / 另存副本 常见图片格式
  - 画笔马赛克: 左键涂抹, 可调画笔大小与马赛克强度(块大小), 画笔圈随鼠标移动
  - 橡皮擦: 右键随时擦除(恢复原图), 或切换模式
  - 一键全图马赛克 / 清除全部
  - 撤销 / 重做 (按笔画)
  - 滚轮缩放(以鼠标为中心), 滚动条平移, 适应窗口
  - 预览原图对比

快捷键:
  Ctrl+O 打开   Ctrl+S 保存   Ctrl+Shift+S 另存副本(原名_mosaic.原格式)
  Ctrl+Z 撤销   Ctrl+Y 重做   Ctrl+P 预览原图
  Ctrl+0 适应窗口   + / - 缩放   Esc 取消当前笔画
"""

import math
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageTk
except ImportError:  # pragma: no cover
    print("缺少 Pillow 库 / Missing Pillow. Run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

# ---- 拖拽支持 (可选依赖: tkinterdnd2; import 即为所有控件注入 DND 方法) ----
try:
    import tkinterdnd2  # noqa: F401
    from tkinterdnd2 import DND_FILES, TkinterDnD
    HAS_DND = True
except ImportError:
    HAS_DND = False

RS = getattr(Image, "Resampling", Image)
NEAREST = getattr(RS, "NEAREST", 0)
BOX = getattr(RS, "BOX", 4)
LANCZOS = getattr(RS, "LANCZOS", 1)

APP_VERSION = "1.2.0"
MAX_UNDO = 80

# ================================================================ i18n
# 轻量内置双语: 按 --lang 参数 / 环境变量 / 系统区域设置自动选择 zh 或 en。
APP_NAMES = {"zh": "快速马赛克工具", "en": "Quick Mosaic Tool"}

STRINGS = {
    "zh": {
        "open": "打开",
        "open_ellipsis": "打开...",
        "save": "保存",
        "save_copy": "另存副本",
        "save_copy_menu": "另存副本 (原名_mosaic.原格式)",
        "undo": "撤销",
        "redo": "重做",
        "clear_all": "清除全部",
        "clear_all_mosaic": "清除全部马赛克",
        "mosaic_all": "全图马赛克",
        "fit_window": "适应窗口",
        "mode_label": "模式:",
        "mosaic": "马赛克",
        "eraser": "橡皮擦",
        "preview_original": "预览原图",
        "tip_bar": "提示: 左键马赛克 / 右键橡皮擦 / 滚轮缩放",
        "tip_restore": "恢复原图",
        "tip_whole_image": "整图",
        "menu_file": "文件",
        "menu_edit": "编辑",
        "menu_view": "视图",
        "menu_help": "帮助",
        "about": "关于",
        "quit": "退出",
        "zoom_in": "放大",
        "zoom_out": "缩小",
        "brush_label": "画笔 {n}",
        "intensity_label": "强度 {n}",
        "status_start": "请打开一张图片开始 (Ctrl+O)",
        "status_line": "{name}  {w}×{h}  缩放 {zoom}%  模式:{mode}  "
                       "画笔{brush} 强度{strength}  撤销{undo}/重做{redo}  "
                       "(左键涂抹 · 右键擦除 · 滚轮缩放)",
        "untitled": "未命名",
        "hint_empty": "拖入图片或 Ctrl+O 打开\n左键涂抹马赛克 · 右键橡皮擦 · 滚轮缩放",
        "hint_drop": "松开鼠标即可打开图片",
        "title_open_image": "打开图片",
        "title_save_image": "保存图片",
        "err_open_image": "无法打开图片:\n{path}\n\n{err}",
        "err_no_image": "尚未打开图片",
        "err_save_failed": "保存失败:\n{err}",
        "err_copy_failed": "另存副本失败:\n{err}",
        "msg_copy_saved": "已另存副本: {path}",
        "msg_unsaved": "有未保存的修改, 是否保存?",
        "about_body": "轻量图片马赛克编辑器\n"
                      "左键涂抹马赛克 · 右键橡皮擦 · 滚轮缩放\n\n"
                      "依赖: Python 3 + tkinter + Pillow",
        "filetype_images": "图片文件",
        "filetype_all": "所有文件",
        "filetype_png": "PNG 图片",
        "filetype_jpeg": "JPEG 图片",
        "filetype_bmp": "BMP 图片",
        "filetype_webp": "WebP 图片",
    },
    "en": {
        "open": "Open",
        "open_ellipsis": "Open...",
        "save": "Save",
        "save_copy": "Save Copy",
        "save_copy_menu": "Save copy (name_mosaic.ext)",
        "undo": "Undo",
        "redo": "Redo",
        "clear_all": "Clear All",
        "clear_all_mosaic": "Clear All Mosaic",
        "mosaic_all": "Mosaic All",
        "fit_window": "Fit to Window",
        "mode_label": "Mode:",
        "mosaic": "Mosaic",
        "eraser": "Eraser",
        "preview_original": "Preview Original",
        "tip_bar": "Tip: left-drag mosaic / right-drag erase / wheel zoom",
        "tip_restore": "Restore original",
        "tip_whole_image": "Whole image",
        "menu_file": "File",
        "menu_edit": "Edit",
        "menu_view": "View",
        "menu_help": "Help",
        "about": "About",
        "quit": "Exit",
        "zoom_in": "Zoom In",
        "zoom_out": "Zoom Out",
        "brush_label": "Brush {n}",
        "intensity_label": "Strength {n}",
        "status_start": "Open an image to start (Ctrl+O)",
        "status_line": "{name}  {w}×{h}  Zoom {zoom}%  Mode: {mode}  "
                       "Brush {brush}  Strength {strength}  Undo {undo}/Redo {redo}  "
                       "(left-drag: mosaic · right-drag: erase · wheel: zoom)",
        "untitled": "Untitled",
        "hint_empty": "Drop an image or press Ctrl+O\n"
                      "Left-drag: mosaic · Right-drag: erase · Wheel: zoom",
        "hint_drop": "Release to open the image",
        "title_open_image": "Open Image",
        "title_save_image": "Save Image",
        "err_open_image": "Cannot open image:\n{path}\n\n{err}",
        "err_no_image": "No image is open",
        "err_save_failed": "Save failed:\n{err}",
        "err_copy_failed": "Failed to save copy:\n{err}",
        "msg_copy_saved": "Saved copy: {path}",
        "msg_unsaved": "You have unsaved changes. Save now?",
        "about_body": "Lightweight image mosaic (pixelation) editor\n"
                      "Left-drag: mosaic · Right-drag: erase · Wheel: zoom\n\n"
                      "Requires: Python 3 + tkinter + Pillow",
        "filetype_images": "Image files",
        "filetype_all": "All files",
        "filetype_png": "PNG image",
        "filetype_jpeg": "JPEG image",
        "filetype_bmp": "BMP image",
        "filetype_webp": "WebP image",
    },
}

LANG = "zh"
APP_NAME = APP_NAMES[LANG]


def _(key, **fmt):
    """取当前语言文案; 缺键回退中文, 再缺回退键名本身。"""
    text = STRINGS.get(LANG, STRINGS["zh"]).get(key)
    if text is None:
        text = STRINGS["zh"].get(key, key)
    return text.format(**fmt) if fmt else text


def set_language(lang):
    """切换界面语言; 未知值回退中文。返回最终语言码。"""
    global LANG, APP_NAME
    LANG = lang if lang in STRINGS else "zh"
    APP_NAME = APP_NAMES[LANG]
    return LANG


def detect_system_language():
    """语言判定优先级: MOSAIC_LANG/LANGUAGE/LANG/LC_ALL 环境变量 > Windows 区域设置 > Python locale。"""
    for var in ("MOSAIC_LANG", "LANGUAGE", "LANG", "LC_ALL"):
        val = (os.environ.get(var) or "").strip().lower()
        if val:
            code = val.replace("-", "_").split("_")[0].split(".")[0]
            if code in STRINGS:
                return code
    if sys.platform == "win32":
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(64)
            ctypes.windll.kernel32.GetUserDefaultLocaleName(ctypes.byref(buf), 64)
            loc = buf.value.lower()
            if loc.startswith("zh"):
                return "zh"
            if loc.startswith("en"):
                return "en"
        except Exception:
            pass
    try:
        import locale
        loc = (locale.getlocale()[0] or "").lower()
        if loc.startswith("zh"):
            return "zh"
        if loc.startswith("en"):
            return "en"
    except Exception:
        pass
    return "en"


def parse_lang_arg(argv):
    """从命令行解析 --lang zh|en / --lang=en。"""
    for i, arg in enumerate(argv):
        if arg == "--lang" and i + 1 < len(argv):
            return argv[i + 1].lower()
        if arg.startswith("--lang="):
            return arg.split("=", 1)[1].lower()
    return None


def file_open_types():
    return [
        (_("filetype_images"), "*.png *.jpg *.jpeg *.bmp *.webp *.gif *.tif *.tiff"),
        (_("filetype_all"), "*.*"),
    ]


def file_save_types():
    return [
        (_("filetype_png"), "*.png"),
        (_("filetype_jpeg"), "*.jpg"),
        (_("filetype_bmp"), "*.bmp"),
        (_("filetype_webp"), "*.webp"),
        (_("filetype_all"), "*.*"),
    ]


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def pixelate(img, block):
    """像素化: 按 block x block 网格取平均色, 再放大回原尺寸。"""
    block = max(1, int(block))
    w, h = img.size
    sw = max(1, w // block)
    sh = max(1, h // block)
    return img.resize((sw, sh), BOX).resize((w, h), NEAREST)


def enable_dpi_awareness():
    """Windows 高分屏下保持像素清晰。"""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def create_root():
    """创建主窗口; 优先使用支持文件拖拽的 TkinterDnD.Tk, 失败则回退普通 Tk。"""
    if HAS_DND:
        try:
            return TkinterDnD.Tk()
        except Exception:
            pass
    return tk.Tk()


class MosaicApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1150x780")
        self.root.minsize(760, 540)

        # ---------- 图像状态 ----------
        self.original = None          # 原图 (RGBA)
        self.work = None              # 编辑图 (RGBA)
        self.file_path = None
        self._dirty = False
        self._pix_cache = {}          # 强度 -> 整图像素化结果 (LRU 简易)
        self._mask_cache = {}         # 半径 -> 圆形画笔 mask

        # ---------- 视图状态 ----------
        self.zoom = 1.0
        self.view_photo = None     # tk 显示位图
        self.view_pil = None       # 显示位图的 PIL 版本 (局部更新用)
        self._flush_job = None     # 节流刷新任务
        self.image_item = None
        self._last_hover = (100, 100)
        self._fit_pending = False

        # ---------- 编辑状态 ----------
        self.undo_stack = []          # list[stroke]; stroke = list[op]
        self.redo_stack = []
        self._stroke = None           # dict(kind, ops)
        self._last_pt = None

        # ---------- UI 变量 ----------
        self.mode = tk.StringVar(value="mosaic")            # mosaic | erase
        self.brush_var = tk.IntVar(value=24)                # 画笔半径(图片像素)
        self.intensity_var = tk.IntVar(value=12)            # 马赛克块大小
        self.show_original_var = tk.BooleanVar(value=False) # 预览原图
        self.status_var = tk.StringVar(value=_("status_start"))
        self.coord_var = tk.StringVar(value="")
        self.brush_label_var = tk.StringVar(value=_("brush_label", n=24))
        self.intensity_label_var = tk.StringVar(value=_("intensity_label", n=12))

        self._build_ui()
        self._build_menu()
        self._bind_events()
        self._set_title()

    # ================================================================ UI
    def _build_ui(self):
        root = self.root

        # ---- 工具栏 第一行: 文件/操作/模式 ----
        bar1 = ttk.Frame(root, padding=(6, 4))
        bar1.pack(side="top", fill="x")
        self._add_btn(bar1, _("open"), self.open_dialog, "<Ctrl+O>")
        self._add_btn(bar1, _("save"), self.save, "<Ctrl+S>")
        self._add_btn(bar1, _("save_copy"), self.save_mosaic_copy, "<Ctrl+Shift+S>")
        ttk.Separator(bar1, orient="vertical").pack(side="left", fill="y", padx=6, pady=2)
        self._add_btn(bar1, _("undo"), self.undo, "<Ctrl+Z>")
        self._add_btn(bar1, _("redo"), self.redo, "<Ctrl+Y>")
        self._add_btn(bar1, _("clear_all"), self.clear_all, _("tip_restore"))
        ttk.Separator(bar1, orient="vertical").pack(side="left", fill="y", padx=6, pady=2)
        ttk.Label(bar1, text=_("mode_label")).pack(side="left", padx=(0, 2))
        ttk.Radiobutton(bar1, text=_("mosaic"), value="mosaic", variable=self.mode).pack(side="left")
        ttk.Radiobutton(bar1, text=_("eraser"), value="erase", variable=self.mode).pack(side="left")
        ttk.Separator(bar1, orient="vertical").pack(side="left", fill="y", padx=6, pady=2)
        self._add_btn(bar1, _("mosaic_all"), self.mosaic_all, _("tip_whole_image"))
        self._add_btn(bar1, _("fit_window"), self.fit_zoom, "<Ctrl+0>")
        ttk.Checkbutton(bar1, text=_("preview_original"), variable=self.show_original_var).pack(side="left", padx=8)

        # ---- 工具栏 第二行: 画笔大小 / 强度 ----
        bar2 = ttk.Frame(root, padding=(6, 2))
        bar2.pack(side="top", fill="x")
        ttk.Label(bar2, textvariable=self.brush_label_var).pack(side="left")
        ttk.Scale(bar2, from_=4, to=200, variable=self.brush_var,
                  command=lambda _v: self._on_brush_change(), length=220).pack(side="left", padx=(6, 12))
        ttk.Label(bar2, textvariable=self.intensity_label_var).pack(side="left")
        ttk.Scale(bar2, from_=2, to=64, variable=self.intensity_var,
                  command=lambda _v: self._on_intensity_change(), length=220).pack(side="left", padx=(6, 0))
        ttk.Label(bar2, text=_("tip_bar")).pack(side="right", padx=6)

        # ---- 画布 + 滚动条 ----
        frame = ttk.Frame(root)
        frame.pack(side="top", fill="both", expand=True)
        self.canvas = tk.Canvas(frame, bg="#2d2d2d", highlightthickness=0, borderwidth=0)
        self.canvas.pack(side="left", fill="both", expand=True)
        hs = ttk.Scrollbar(frame, orient="horizontal", command=self.canvas.xview)
        vs = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        hs.pack(side="bottom", fill="x")
        vs.pack(side="right", fill="y")
        self.canvas.configure(xscrollcommand=hs.set, yscrollcommand=vs.set)

        # 占位提示
        self.canvas.create_text(10, 10, text="", tags="hint", fill="#8888aa",
                                font=("Microsoft YaHei UI", 14))

        # 画笔圈(双层描边, 深色上看得清), 使用 tag_raise 保持在图片上层
        self.ring_out = self.canvas.create_oval(0, 0, 0, 0, outline="#000000", width=3, state="hidden")
        self.ring_in = self.canvas.create_oval(0, 0, 0, 0, outline="#ffffff", width=1, state="hidden")

        # ---- 拖拽注册 (tkinterdnd2): 拖入图片自动加载 ----
        if HAS_DND:
            try:
                self.canvas.drop_target_register(DND_FILES)
                self.canvas.dnd_bind("<<Drop>>", self._on_drop)
                self.canvas.dnd_bind("<<DropEnter>>", lambda e: self._drop_enter())
                self.canvas.dnd_bind("<<DropLeave>>", lambda e: self._update_hint())
            except Exception:
                pass

        # ---- 状态栏 ----
        status = ttk.Frame(root, padding=(6, 3))
        status.pack(side="bottom", fill="x")
        ttk.Label(status, textvariable=self.status_var).pack(side="left")
        ttk.Label(status, textvariable=self.coord_var).pack(side="right")

    def _add_btn(self, parent, text, cmd, tooltip=None):
        b = ttk.Button(parent, text=text, command=cmd)
        b.pack(side="left", padx=2)
        return b

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label=_("open_ellipsis"), accelerator="Ctrl+O", command=self.open_dialog)
        m_file.add_command(label=_("save"), accelerator="Ctrl+S", command=self.save)
        m_file.add_command(label=_("save_copy_menu"), accelerator="Ctrl+Shift+S", command=self.save_mosaic_copy)
        m_file.add_separator()
        m_file.add_command(label=_("quit"), command=self.on_close)
        menubar.add_cascade(label=_("menu_file"), menu=m_file)

        m_edit = tk.Menu(menubar, tearoff=0)
        m_edit.add_command(label=_("undo"), accelerator="Ctrl+Z", command=self.undo)
        m_edit.add_command(label=_("redo"), accelerator="Ctrl+Y", command=self.redo)
        m_edit.add_separator()
        m_edit.add_command(label=_("mosaic_all"), command=self.mosaic_all)
        m_edit.add_command(label=_("clear_all_mosaic"), command=self.clear_all)
        menubar.add_cascade(label=_("menu_edit"), menu=m_edit)

        m_view = tk.Menu(menubar, tearoff=0)
        m_view.add_command(label=_("zoom_in"), accelerator="+", command=lambda: self.zoom_center(1.25))
        m_view.add_command(label=_("zoom_out"), accelerator="-", command=lambda: self.zoom_center(0.8))
        m_view.add_command(label=_("fit_window"), accelerator="Ctrl+0", command=self.fit_zoom)
        m_view.add_separator()
        m_view.add_checkbutton(label=_("preview_original"), accelerator="Ctrl+P", variable=self.show_original_var)
        menubar.add_cascade(label=_("menu_view"), menu=m_view)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label=_("about"), command=self.show_about)
        menubar.add_cascade(label=_("menu_help"), menu=m_help)

        self.root.config(menu=menubar)

    # ================================================================ 事件
    def _bind_events(self):
        c = self.canvas
        c.bind("<ButtonPress-1>", self._on_press)          # 左键: 按当前模式
        c.bind("<B1-Motion>", self._on_drag)
        c.bind("<ButtonRelease-1>", self._on_release)
        c.bind("<ButtonPress-3>", lambda e: self._on_press(e, force_kind="erase"))  # 右键: 橡皮擦
        c.bind("<B3-Motion>", self._on_drag)
        c.bind("<ButtonRelease-3>", self._on_release)
        c.bind("<ButtonPress-2>", lambda e: c.scan_mark(e.x, e.y))
        c.bind("<B2-Motion>", lambda e: (c.scan_dragto(e.x, e.y, gain=1),
                                         self._update_ring_visual()))
        c.bind("<MouseWheel>", self._on_wheel)
        c.bind("<Motion>", self._on_hover)
        c.bind("<Leave>", self._hide_ring)
        c.bind("<Configure>", self._on_configure)

        r = self.root
        for seq, fn in (("<Control-o>", lambda e: self.open_dialog()),
                        ("<Control-s>", lambda e: self.save()),
                        ("<Control-Shift-S>", lambda e: self.save_mosaic_copy()),
                        ("<Control-z>", lambda e: self.undo()),
                        ("<Control-y>", lambda e: self.redo()),
                        ("<Control-p>", lambda e: self._toggle_preview()),
                        ("<Control-0>", lambda e: self.fit_zoom()),
                        ("<equal>", lambda e: self.zoom_center(1.25)),
                        ("<plus>", lambda e: self.zoom_center(1.25)),
                        ("<minus>", lambda e: self.zoom_center(0.8)),
                        ("<Escape>", lambda e: self._cancel_stroke())):
            try:
                r.bind(seq, fn)
            except tk.TclError:
                pass
        r.protocol("WM_DELETE_WINDOW", self.on_close)

        self.show_original_var.trace_add("write", lambda *a: self._render_view())

    def _on_configure(self, _e):
        if self.original is None:
            w = max(1, self.canvas.winfo_width())
            h = max(1, self.canvas.winfo_height())
            self.canvas.coords("hint", w // 2, h // 2)
            self._update_hint()
        if self._fit_pending and self.original is not None:
            self._fit_pending = False
            self.fit_zoom()

    def _update_hint(self):
        if self.original is None:
            self.canvas.itemconfigure("hint", text=_("hint_empty"))

    def _drop_enter(self):
        if self.original is None:
            self.canvas.itemconfigure("hint", text=_("hint_drop"))

    def _on_drop(self, event):
        """拖拽文件落下: 解析路径列表, 自动加载第一张可用图片。"""
        try:
            files = self.root.tk.splitlist(event.data)
        except Exception:
            files = [event.data]
        for f in files:
            f = str(f).strip()
            if os.path.isfile(f):
                self.load_path(f)
                return

    # ================================================================ 文件
    def open_dialog(self):
        path = filedialog.askopenfilename(title=_("title_open_image"), filetypes=file_open_types())
        if path:
            self.load_path(path)

    def load_path(self, path):
        try:
            img = Image.open(path)
            img.seek(0)
            img = ImageOps.exif_transpose(img)
            img = img.convert("RGBA")
        except Exception as e:
            messagebox.showerror(APP_NAME, _("err_open_image", path=path, err=e))
            return
        self.original = img
        self.work = img.copy()
        self.file_path = path
        self.undo_stack.clear()
        self.redo_stack.clear()
        self._pix_cache.clear()
        self._dirty = False
        self._set_title()
        self.root.update_idletasks()
        self.fit_zoom()
        self._update_status()
        self.canvas.itemconfigure("hint", text="")

    def save(self):
        if self.work is None:
            messagebox.showinfo(APP_NAME, _("err_no_image"))
            return
        if not self.file_path:
            self.save_mosaic_copy()
        else:
            try:
                self._save_to(self.file_path)
            except Exception as e:
                messagebox.showerror(APP_NAME, _("err_save_failed", err=e))

    def save_as_dialog(self):
        if self.work is None:
            messagebox.showinfo(APP_NAME, _("err_no_image"))
            return
        path = filedialog.asksaveasfilename(
            title=_("title_save_image"), defaultextension=".png", filetypes=file_save_types())
        if not path:
            return
        try:
            fmt_hint = None
            ext = os.path.splitext(path)[1].lower()
            if ext in (".jpg", ".jpeg"):
                fmt_hint = "JPEG"
            self._save_to(path)
            self.file_path = path
        except Exception as e:
            messagebox.showerror(APP_NAME, _("err_save_failed", err=e))
            return
        self._dirty = False
        self._set_title()

    def save_mosaic_copy(self):
        """自动在原图同目录另存副本: 原名_mosaic.原扩展名 (重复点击则覆盖同名副本)。
        无原路径时退回保存对话框。返回保存路径或 None。"""
        if self.work is None:
            messagebox.showinfo(APP_NAME, _("err_no_image"))
            return None
        if not self.file_path:
            self.save_as_dialog()
            return None
        dirn, name = os.path.split(self.file_path)
        stem, ext = os.path.splitext(name)
        if not stem.endswith("_mosaic"):
            stem = stem + "_mosaic"
        out = os.path.join(dirn, stem + ext)
        try:
            self._save_to(out)
        except Exception as e:
            messagebox.showerror(APP_NAME, _("err_copy_failed", err=e))
            return None
        self.status_var.set(_("msg_copy_saved", path=out))
        return out

    def _save_to(self, path):
        img = self.work
        ext = os.path.splitext(path)[1].lower()
        if ext in (".jpg", ".jpeg"):
            img.convert("RGB").save(path, quality=95, subsampling=0)
        else:
            img.save(path)

    # ================================================================ 视图
    def fit_zoom(self):
        if self.original is None:
            return
        cw = max(50, self.canvas.winfo_width())
        ch = max(50, self.canvas.winfo_height())
        w, h = self.original.size
        self.zoom = clamp(min(cw / w, ch / h) * 0.95, 0.03, 16.0)
        self._render_view()
        self._set_offset(max(0.0, (self.view_photo.width() - cw) / 2.0),
                         max(0.0, (self.view_photo.height() - ch) / 2.0))
        self._update_status()

    def zoom_center(self, factor):
        self._zoom_at(self.canvas.winfo_width() / 2.0,
                      self.canvas.winfo_height() / 2.0, factor)

    def _render_view(self):
        """按当前 zoom 重建整幅显示的位图。"""
        if self.original is None:
            return
        src = self.original if self.show_original_var.get() else self.work
        w, h = src.size
        vw = max(1, int(round(w * self.zoom)))
        vh = max(1, int(round(h * self.zoom)))
        resample = NEAREST if self.zoom >= 1.0 else LANCZOS
        self.view_pil = src.resize((vw, vh), resample).convert("RGB")
        self._flush_view()
        self.canvas.configure(scrollregion=(0, 0, vw, vh))
        self._update_ring_visual()
        self._update_status()

    def _flush_view(self):
        """把 view_pil 整体推给画布 (tkinter 9 无局部 paste, 用节流整图刷新)。"""
        if self.view_pil is None:
            return
        self.view_photo = ImageTk.PhotoImage(self.view_pil)
        if self.image_item is None:
            self.image_item = self.canvas.create_image(0, 0, anchor="nw", image=self.view_photo)
        else:
            self.canvas.itemconfigure(self.image_item, image=self.view_photo)
        self._raise_ring()

    def _schedule_flush(self):
        if self._flush_job is None:
            self._flush_job = self.root.after(25, self._do_flush)

    def _do_flush(self):
        self._flush_job = None
        try:
            self._flush_view()
        except tk.TclError:
            pass

    def _update_view_patch(self, bbox):
        """把 work 的改动区域快速同步到 view_pil (PIL 局部粘贴, 保证涂抹流畅)。"""
        if self.show_original_var.get() or self.view_pil is None:
            return
        x0, y0, x1, y1 = bbox
        vw, vh = self.view_pil.size
        sx0 = clamp(int(round(x0 * self.zoom)), 0, vw)
        sy0 = clamp(int(round(y0 * self.zoom)), 0, vh)
        sx1 = clamp(int(round(x1 * self.zoom)), sx0 + 1, vw)
        sy1 = clamp(int(round(y1 * self.zoom)), sy0 + 1, vh)
        if sx1 <= sx0 or sy1 <= sy0:
            return
        patch = self.work.crop((x0, y0, x1, y1))
        patch = patch.resize((sx1 - sx0, sy1 - sy0), NEAREST).convert("RGB")
        self.view_pil.paste(patch, (sx0, sy0))
        self._schedule_flush()

    def _set_offset(self, ox, oy):
        """设置横向/纵向滚动偏移。注意: Tk 9 的 xview 分数 = offset / scrollregion宽度。"""
        try:
            vals = [float(v) for v in self.canvas.cget("scrollregion").split()]
            rw, rh = vals[2] - vals[0], vals[3] - vals[1]
        except Exception:
            rw = max(1, self.canvas.winfo_width())
            rh = max(1, self.canvas.winfo_height())
        if rw > 0:
            self.canvas.xview_moveto(clamp(ox / rw, 0.0, 1.0))
        if rh > 0:
            self.canvas.yview_moveto(clamp(oy / rh, 0.0, 1.0))

    def _zoom_at(self, mx, my, factor):
        """以画布上 (mx,my) 为中心缩放, 保持该点下的图像内容不动。"""
        if self.original is None:
            return
        old = self.zoom
        new = clamp(old * factor, 0.03, 32.0)
        if abs(new - old) < 1e-9:
            return
        # 缩放前该画布位置对应的图像坐标
        px = self.canvas.canvasx(mx) / old
        py = self.canvas.canvasy(my) / old
        self.zoom = new
        self._render_view()
        # 让缩放后同一图像点仍处在 (mx,my)
        self._set_offset(px * new - mx, py * new - my)
        self._update_status()

    def _on_wheel(self, e):
        factor = 1.1 ** (e.delta / 120.0)
        self._zoom_at(e.x, e.y, factor)
        return "break"

    def _toggle_preview(self):
        self.show_original_var.set(not self.show_original_var.get())

    # ================================================================ 涂抹
    def _doc_coord(self, x, y):
        return self.canvas.canvasx(x) / self.zoom, self.canvas.canvasy(y) / self.zoom

    def _on_press(self, e, force_kind=None):
        if self.original is None or self.show_original_var.get():
            return
        kind = force_kind or self.mode.get()
        self._stroke = {"kind": kind, "ops": []}
        self._last_pt = None
        self._last_hover = (e.x, e.y)
        self._update_ring_visual()
        self._paint_point(e.x, e.y)

    def _on_drag(self, e):
        if self._stroke is not None:
            self._last_hover = (e.x, e.y)
            self._update_ring_visual()
            self._paint_point(e.x, e.y)

    def _on_release(self, _e):
        self._end_stroke()

    def _cancel_stroke(self):
        if self._stroke and self._stroke["ops"]:
            self._rollback_ops(self._stroke["ops"])
        self._stroke = None
        self._last_pt = None

    def _rollback_ops(self, ops):
        for op in reversed(ops):
            x0, y0, x1, y1 = op["bbox"]
            self.work.paste(op["before"], (x0, y0))
        self._dirty_check()
        for op in ops:
            self._update_view_patch(op["bbox"])

    def _end_stroke(self):
        if self._stroke is None:
            return
        ops = self._stroke["ops"]
        if ops:
            self.undo_stack.append(ops)
            if len(self.undo_stack) > MAX_UNDO:
                self.undo_stack.pop(0)
            self.redo_stack.clear()
            self._dirty_check()
        self._stroke = None
        self._last_pt = None
        self._update_status()

    def _paint_point(self, cx_e, cy_e):
        if self._stroke is None:
            return
        docx, docy = self._doc_coord(cx_e, cy_e)
        kind = self._stroke["kind"]
        r = int(self.brush_var.get())
        block = int(self.intensity_var.get())
        if self._last_pt is None:
            pts = [(docx, docy)]
        else:
            lx, ly = self._last_pt
            dist = math.hypot(docx - lx, docy - ly)
            step = max(3.0, r * 0.4)
            n = max(1, int(dist / step))
            pts = [(lx + (docx - lx) * i / n, ly + (docy - ly) * i / n)
                   for i in range(1, n + 1)]
        for px, py in pts:
            self._stamp(px, py, r, kind, block)
        self._last_pt = (docx, docy)
        self._update_status(cx_e, cy_e)

    def _stamp(self, cx, cy, r, kind, block, capture=True):
        """在图像坐标 (cx,cy) 盖一个马赛克/橡皮擦圆印。"""
        W, H = self.work.size
        r = int(r)
        if kind == "erase":
            # 橡皮擦稍向外扩, 完整盖住马赛克的羽化边缘, 保证逐像素精确复原
            r = r + 4
        x0 = int(cx - r)
        y0 = int(cy - r)
        x1 = int(cx + r) + 1
        y1 = int(cy + r) + 1
        bx0, by0 = max(0, x0), max(0, y0)
        bx1, by1 = min(W, x1), min(H, y1)
        if bx0 >= bx1 or by0 >= by1:
            return
        bbox = (bx0, by0, bx1, by1)
        src = self.original if kind == "erase" else self._get_pixelated(block)
        region = src.crop(bbox)
        mask = self._get_mask(r).crop((bx0 - x0, by0 - y0,
                                       bx0 - x0 + (bx1 - bx0), by0 - y0 + (by1 - by0)))
        before = self.work.crop(bbox)
        self.work.paste(region, (bx0, by0), mask)
        if capture and self._stroke is not None:
            self._stroke["ops"].append({
                "bbox": bbox,
                "before": before,
                "params": ("stamp", cx, cy, r, kind, block),
            })
        self._update_view_patch(bbox)

    def _apply_redo_op(self, op):
        params = op["params"]
        if params[0] == "stamp":
            _, cx, cy, r, kind, block = params
            self._stamp(cx, cy, r, kind, block, capture=False)
        elif params[0] == "full_mosaic":
            self.work = pixelate(self.work, params[1])
        elif params[0] == "clear":
            self.work = self.original.copy()

    def _get_mask(self, r):
        """圆形画笔蒙版, 带轻微羽化。"""
        if r not in self._mask_cache:
            size = 2 * r + 1
            m = Image.new("L", (size, size), 0)
            ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
            m = m.filter(ImageFilter.GaussianBlur(1.0))
            self._mask_cache[r] = m
            if len(self._mask_cache) > 24:  # 简单淘汰
                self._mask_cache.pop(next(iter(self._mask_cache)))
        return self._mask_cache[r]

    def _get_pixelated(self, block):
        """整图像素化缓存 (强度改变时才重算)。"""
        if block not in self._pix_cache:
            self._pix_cache[block] = pixelate(self.original, block)
            while len(self._pix_cache) > 3:
                self._pix_cache.pop(next(iter(self._pix_cache)))
        return self._pix_cache[block]

    # ================================================================ 编辑操作
    def undo(self):
        if not self.undo_stack:
            return
        ops = self.undo_stack.pop()
        self._rollback_ops(ops)
        self.redo_stack.append(ops)
        self._update_status()

    def redo(self):
        if not self.redo_stack:
            return
        ops = self.redo_stack.pop()
        for op in ops:
            self._apply_redo_op(op)
        self.undo_stack.append(ops)
        self._dirty_check()
        self._update_status()

    def mosaic_all(self):
        """对整图应用当前强度的马赛克 (可作为一笔操作撤销)。"""
        if self.original is None:
            return
        block = int(self.intensity_var.get())
        bbox = (0, 0, self.work.size[0], self.work.size[1])
        before = self.work.copy()
        self.work = pixelate(self.work, block)
        self.undo_stack.append([{"bbox": bbox, "before": before,
                                 "params": ("full_mosaic", block)}])
        if len(self.undo_stack) > MAX_UNDO:
            self.undo_stack.pop(0)
        self.redo_stack.clear()
        self._dirty_check()
        self._render_view()

    def clear_all(self):
        """清除所有马赛克, 恢复原图。"""
        if self.original is None:
            return
        bbox = (0, 0, self.work.size[0], self.work.size[1])
        before = self.work.copy()
        self.work = self.original.copy()
        self.undo_stack.append([{"bbox": bbox, "before": before, "params": ("clear",)}])
        if len(self.undo_stack) > MAX_UNDO:
            self.undo_stack.pop(0)
        self.redo_stack.clear()
        self._dirty_check()
        self._render_view()

    def _dirty_check(self):
        dirty = self.work is not None and self.work.tobytes() != self.original.tobytes()
        if dirty != self._dirty:
            self._dirty = dirty
            self._set_title()

    # ================================================================ 杂项
    def _on_brush_change(self):
        self.brush_label_var.set(_("brush_label", n=int(self.brush_var.get())))
        self._update_ring_visual()

    def _on_intensity_change(self):
        self.intensity_label_var.set(_("intensity_label", n=int(self.intensity_var.get())))

    def _raise_ring(self):
        """把画笔圈提升到所有 item 之上 (图片 item 后创建, 会把它压在下面)。"""
        for item in (self.ring_out, self.ring_in):
            self.canvas.tag_raise(item)

    def _hide_ring(self, *_args):
        self.canvas.itemconfigure(self.ring_out, state="hidden")
        self.canvas.itemconfigure(self.ring_in, state="hidden")

    def _update_ring_visual(self):
        if self.original is None or self.show_original_var.get():
            self._hide_ring()
            return
        hx, hy = self._last_hover
        # 注意: item 坐标是内容坐标, 需把鼠标窗口坐标换算(滚动偏移)后再画圈
        x = self.canvas.canvasx(hx)
        y = self.canvas.canvasy(hy)
        r = max(2.0, self.brush_var.get() * self.zoom)
        for item in (self.ring_out, self.ring_in):
            self.canvas.coords(item, x - r, y - r, x + r, y + r)
            self.canvas.itemconfigure(item, state="normal")
        self._raise_ring()

    def _on_hover(self, e):
        self._last_hover = (e.x, e.y)
        self._update_ring_visual()
        if self.original is not None:
            self._update_status(e.x, e.y)

    def _update_status(self, cx=None, cy=None):
        if self.original is None:
            self.status_var.set(_("status_start"))
            self.coord_var.set("")
            return
        W, H = self.original.size
        name = os.path.basename(self.file_path) if self.file_path else _("untitled")
        mode = _("mosaic") if self.mode.get() == "mosaic" else _("eraser")
        self.status_var.set(_(
            "status_line",
            name=name, w=W, h=H, zoom=f"{self.zoom * 100:.0f}", mode=mode,
            brush=int(self.brush_var.get()), strength=int(self.intensity_var.get()),
            undo=len(self.undo_stack), redo=len(self.redo_stack)))
        if cx is not None:
            dx, dy = self._doc_coord(cx, cy)
            self.coord_var.set(f"({int(dx)}, {int(dy)})")

    def _set_title(self):
        base = os.path.basename(self.file_path) if self.file_path else _("untitled")
        mark = "*" if self._dirty else ""
        self.root.title(f"{APP_NAME} v{APP_VERSION} - {mark}{base}")

    def show_about(self):
        messagebox.showinfo(
            APP_NAME,
            f"{APP_NAME} v{APP_VERSION}\n\n" + _("about_body"))

    def on_close(self):
        if self._dirty and self.work is not None:
            ans = messagebox.askyesnocancel(APP_NAME, _("msg_unsaved"))
            if ans is None:
                return
            if ans:
                if not self.file_path:
                    self.save_as_dialog()
                    return  # 另存为对话框返回后统一退出
                try:
                    self._save_to(self.file_path)
                except Exception as e:
                    messagebox.showerror(APP_NAME, _("err_save_failed", err=e))
                    return
        self.root.destroy()


# ================================================================ 自测
def run_selftest():
    """命令行自测: 模拟加载/涂抹/撤销/重做/缩放/保存, 与真实GUI共用代码路径。"""
    import tempfile
    root = create_root()
    root.geometry("1000x700")
    app = MosaicApp(root)
    root.update()
    assert HAS_DND, "tkinterdnd2 未加载, 拖拽功能不可用"
    assert hasattr(app.canvas, "drop_target_register"), "画布缺少拖拽接口"

    # 生成测试图: 竖线渐变 + 圆
    img = Image.new("RGB", (800, 600), "#204060")
    d = ImageDraw.Draw(img)
    for i in range(0, 800, 40):
        d.line((i, 0, i, 600), fill=((i * 3) % 255, 100, 200), width=8)
    for i in range(0, 600, 40):
        d.line((0, i, 800, i), fill=(120, (i * 2) % 255, 30), width=8)
    d.ellipse((200, 150, 600, 450), fill=(240, 80, 60))

    tmp = os.path.join(tempfile.gettempdir(), "mosaic_selftest.png")
    img.save(tmp)
    app.load_path(tmp)
    root.update()
    assert app.original is not None and app.work is not None
    assert pixelate(app.original, 10).size == app.original.size

    def sample_diff(x0, y0, x1, y1, img_a=None, img_b=None):
        """区域内逐点对比, 返回是否有任一像素不同。"""
        a = img_a if img_a is not None else app.work
        b = img_b if img_b is not None else app.original
        for dx in range(x0, x1, 5):
            for dy in range(y0, y1, 5):
                if a.getpixel((dx, dy)) != b.getpixel((dx, dy)):
                    return True
        return False

    # 1) 画笔马赛克
    app._begin_stroke_for_test("mosaic")
    app._stamp(100, 100, 30, "mosaic", 10)
    app._stamp(400, 300, 20, "mosaic", 10)
    app._end_stroke()
    root.update()
    assert sample_diff(70, 70, 131, 131), "马赛克未生效"

    # 2) 撤销 / 重做
    app.undo(); root.update()
    assert not sample_diff(70, 70, 131, 131), "撤销失败"
    app.redo(); root.update()
    assert sample_diff(70, 70, 131, 131), "重做失败"

    # 3) 橡皮擦
    app._begin_stroke_for_test("erase")
    app._stamp(100, 100, 32, "erase", 10)
    app._end_stroke(); root.update()
    assert not sample_diff(70, 70, 131, 131), "橡皮擦失败"

    # 4) 全图马赛克 + 撤销
    app.mosaic_all(); root.update()
    assert sample_diff(0, 0, app.work.size[0], app.work.size[1]), "全图马赛克失败"
    app.undo(); root.update()
    assert not sample_diff(0, 0, app.work.size[0], app.work.size[1]), "全图马赛克撤销失败"

    # 5) 缩放锚定: 缩放前后 (mx,my) 处图像坐标应保持一致
    app.fit_zoom(); root.update()
    mx = my = 200
    before = app.canvas.canvasx(mx) / app.zoom
    app._zoom_at(mx, my, 2.0); root.update()
    after = app.canvas.canvasx(mx) / app.zoom
    assert abs(before - after) < 6.0, f"缩放锚定偏移: {before}->{after}"

    # 6) 保存并验证
    app._begin_stroke_for_test("mosaic")
    app._stamp(200, 400, 30, "mosaic", 10)
    app._end_stroke()
    out = os.path.join(tempfile.gettempdir(), "mosaic_selftest_out.png")
    app._save_to(out)
    assert os.path.getsize(out) > 0
    saved = Image.open(out).convert("RGBA")
    assert sample_diff(170, 370, 231, 431, saved, app.original), "保存结果不含马赛克"
    assert saved.size == app.original.size

    # 7) 自动另存副本: 原名_mosaic.原扩展名
    out2 = app.save_mosaic_copy()
    assert out2 and out2.endswith("mosaic_selftest_mosaic.png"), f"另存副本命名错误: {out2}"
    assert os.path.exists(out2), "另存副本文件不存在"
    saved2 = Image.open(out2).convert("RGBA")
    assert sample_diff(170, 370, 231, 431, saved2, app.original), "另存副本内容不含马赛克"

    # 8) 画笔圈层级: 应位于图片 item 之上
    root.update()
    ids = list(app.canvas.find_all())  # 自底向上
    assert ids.index(app.image_item) < ids.index(app.ring_out), "画笔圈被图片遮挡(层级错误)"
    assert ids.index(app.ring_out) < ids.index(app.ring_in), "画笔圈描边层级错误"

    # 9) 拖动绘画时画笔圈跟随指针 (含滚动偏移场景: 图片超出画框)
    c = app.canvas
    app._set_offset(300, 200)          # 强制图片滚动偏移, 复现"超出画框"状态
    root.update()
    assert c.xview()[0] > 0 and c.yview()[0] > 0, "自测前置: 需存在滚动偏移"
    c.event_generate("<ButtonPress-1>", x=300, y=200)
    root.update()
    c.event_generate("<B1-Motion>", x=400, y=280)
    root.update()
    x0r, y0r, x1r, y1r = c.coords(app.ring_out)
    cx, cy = (x0r + x1r) / 2, (y0r + y1r) / 2
    want_x, want_y = c.canvasx(400), c.canvasy(280)
    assert abs(cx - want_x) < 2 and abs(cy - want_y) < 2, f"滚动后画笔圈偏移: 圈({cx},{cy}) 应为({want_x},{want_y})"
    assert c.itemcget(app.ring_out, "state") == "normal", "拖动时画笔圈未显示"
    c.event_generate("<ButtonRelease-1>", x=400, y=280)
    root.update()

    # 10) i18n: 中英文案键集一致 / 占位符渲染 / 未知语言回退
    assert set(STRINGS["zh"]) == set(STRINGS["en"]), "中英文案键集不一致"
    old_lang = LANG
    set_language("en")
    assert APP_NAME == "Quick Mosaic Tool", "英文模式 APP_NAME 错误"
    assert _("open") == "Open" and _("brush_label", n=12) == "Brush 12", "英文文案渲染错误"
    set_language("xx")
    assert LANG == "zh" and APP_NAME == "快速马赛克工具", "未知语言未回退中文"
    set_language(old_lang)
    assert parse_lang_arg(["--lang", "en"]) == "en"
    assert parse_lang_arg(["--lang=EN"]) == "en"
    assert parse_lang_arg(["a.png"]) is None

    root.destroy()
    print("SELFTEST OK")
    return 0


def _test_helper(self, kind):
    self._stroke = {"kind": kind, "ops": []}
    self._last_pt = None


def main():
    # --windowed/pyw 模式下没有控制台, 给 stdout/stderr 兜底, 避免 print 抛异常
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")
    if "--selftest" in sys.argv:
        MosaicApp._begin_stroke_for_test = _test_helper
        return run_selftest()
    enable_dpi_awareness()
    # 语言: --lang 参数 > 环境变量 > 系统区域设置
    set_language(parse_lang_arg(sys.argv[1:]) or detect_system_language())
    root = create_root()
    app = MosaicApp(root)
    # 支持命令行直接打开图片: python mosaic_tool.py 图片.png
    for arg in sys.argv[1:]:
        if os.path.isfile(arg):
            try:
                app.load_path(arg)
            except Exception:
                pass
            break
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
