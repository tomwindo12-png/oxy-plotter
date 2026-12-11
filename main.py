#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import ast
import math
import re
import tkinter as tk
from tkinter import messagebox, ttk
import time

# (Tùy chọn) tăng tốc nếu có NumPy
try:
    import numpy as np
    _HAS_NUMPY = True
except Exception:
    _HAS_NUMPY = False

# =========================
# I18N MANAGER (mở rộng dễ)
# =========================
class I18N:
    def __init__(self, data: dict, default_lang="vi"):
        self.data = data
        self.lang = default_lang
        self._bindings = []       # (widget, attr, key, fmt_kwargs)
        self._menu_bindings = []  # (menu_or_menubar, index, key)
        self._title_bindings = [] # (root, key, fmt)
        self._post_switch = None  # callback sau khi switch

    def tr(self, key: str, **fmt):
        txt = self.data.get(self.lang, {}).get(key, key)
        try:
            return txt.format(**fmt) if fmt else txt
        except Exception:
            return txt

    # Bind text-based widgets (Label, Button, LabelFrame, Checkbutton, Radiobutton...)
    def bind(self, widget, key: str, attr: str = "text", **fmt):
        self._bindings.append((widget, attr, key, fmt))
        try:
            widget.configure(**{attr: self.tr(key, **fmt)})
        except tk.TclError:
            pass
        return widget

    def bind_title(self, root, key: str, **fmt):
        self._title_bindings.append((root, key, fmt))
        root.title(self.tr(key, **fmt))

    def bind_menu_cascade(self, menubar: tk.Menu, index: int, key: str):
        self._menu_bindings.append((menubar, index, key))
        menubar.entryconfig(index, label=self.tr(key))

    def bind_menu_item(self, menu: tk.Menu, index: int, key: str):
        self._menu_bindings.append((menu, index, key))
        menu.entryconfig(index, label=self.tr(key))

    def on_post_switch(self, fn):
        self._post_switch = fn

    # === helper: kiểm tra widget còn sống
    def _is_alive(self, w):
        try:
            return bool(w.winfo_exists())
        except Exception:
            return False

    # === switch an toàn: lọc widget/menu đã bị destroy
    def switch(self, lang: str):
        self.lang = lang

        alive_titles = []
        for root, key, fmt in self._title_bindings:
            if self._is_alive(root):
                try:
                    root.title(self.tr(key, **fmt))
                    alive_titles.append((root, key, fmt))
                except tk.TclError:
                    pass
        self._title_bindings = alive_titles

        alive_bindings = []
        for w, attr, key, fmt in self._bindings:
            if self._is_alive(w):
                try:
                    w.configure(**{attr: self.tr(key, **fmt)})
                    alive_bindings.append((w, attr, key, fmt))
                except tk.TclError:
                    pass
        self._bindings = alive_bindings

        alive_menus = []
        for m, idx, key in self._menu_bindings:
            try:
                if hasattr(m, "winfo_exists") and not self._is_alive(m):
                    continue
                m.entryconfig(idx, label=self.tr(key))
                alive_menus.append((m, idx, key))
            except tk.TclError:
                pass
        self._menu_bindings = alive_menus

        if self._post_switch:
            self._post_switch()

# Ngôn ngữ
I18N_DATA = {
    "vi": {
        "app_title": "Vẽ đồ thị Oxy ",
        "menu_language": "Ngôn ngữ",
        "menu_vi": "Tiếng Việt",
        "menu_en": "English",
        "menu_help": "Hướng dẫn",
        "help_title": "Hướng dẫn sử dụng",
        "help_body":
            "HƯỚNG DẪN NHANH\n"
            "• Có 3 chế độ:\n"
            "  1) Hàm số: nhập y = f(x). Ví dụ: y = sin(x) + 0.1*x\n"
            "  2) Tham số: nhập x(t), y(t) và t_min, t_max. Ví dụ: x(t)=cos(t), y(t)=sin(t), t:[0, 2*pi]\n"
            "  3) Tổng quát: F(x,y)=0. Có thể thêm nhiều ô.\n"
            "• Zoom: lăn chuột để phóng to, thu nhỏ\n"
            "• Pan/Dịch: giữ chuột trái để di chuyển.\n"
            "• Nút “Zoom −2-->2”: đưa khung nhìn về vùng x ∈ [−2,2] (tỉ lệ ô vuông chuẩn).\n"
            "• 'Độ (°)': bật thì sin/cos/tan nhận đầu vào theo độ; tắt đi thì tính theo radian.\n"
            "• 'Lưới': bật/tắt lưới mờ.\n"
            "• Cú pháp & hàm:\n"
            "  - Cộng, trừ, nhân, chia: x + y, x - y, x*y, x/y\n"
            "  - Lũy thừa: x^2 hoặc x**2\n"
            "  - Hằng số: pi, e\n"
            "  - Căn bậc hai: sqrt(x)\n"
            "  - Mũ & log tự nhiên: exp(x), log(x)\n"
            "  - Lượng giác: sin, cos, tan; nghịch hàm: asin, acos, atan\n"
            "  - Hyperbolic: sinh, cosh, tanh\n",
        "close_button": "Đóng",
        "mode_label": "Chế độ:",
        "mode_explicit": "Hàm số ",
        "mode_parametric": "Phương trình tham số ",
        "mode_implicit": "Phương trình tổng quát ",
        "grid_label": "Lưới",
        "deg_label": "Độ (°)",
        "draw_button": "Vẽ",
        "home_button": "Zoom −2-->2",
        "frame_exp_title": "Hàm số: y = f(x)",
        "exp_y_label": "y =",
        "frame_par_title": "Phương trình tham số: x = x(t),  y = y(t)",
        "par_x_label": "x(t) =",
        "par_y_label": "y(t) =",
        "tmin_label": "t_min",
        "tmax_label": "t_max",
        "frame_imp_title": "Phương trình tổng quát: F(x,y)=0  ",
        "F_label": "F(x,y) = 0:",
        "add_button": "thêm",
        "delete_button": "xóa",
        "warn_limit_title": "Giới hạn",
        "warn_limit_text": "Tối đa {n} phương trình.",
        "error_title": "Lỗi",
        "err_no_implicit_expr": "Chưa nhập phương trình nào cho F(x,y).",
        "err_param_no_points": "Không có điểm hợp lệ cho (x(t), y(t)).",
        "legend_y": "y = ",
        "legend_param_x": "x(t) = ",
        "legend_param_y": "y(t) = ",
        "hint_text":
            "Mẹo cú pháp:\n"
            "- Cộng, trừ, nhân, chia:  x + y,  x - y,  x*y,  x/y\n"
            "- Lũy thừa:  x^2  hoặc  x**2\n"
            "- Giá trị tuyệt đối:  abs(x)\n"
            "- Hằng số:  pi, e\n"
            "- Căn bậc hai:  sqrt(x)\n"
    },
    "en": {
        "app_title": "Oxy Plotter ",
        "menu_language": "Language",
        "menu_vi": "Vietnamese",
        "menu_en": "English",
        "menu_help": "Help",
        "help_title": "User Guide",
        "help_body":
            "QUICK GUIDE\n"
            "• Three modes:\n"
            "  1) Function: enter y = f(x). Example: y = sin(x) + 0.1*x\n"
            "  2) Parametric: enter x(t), y(t) and t_min, t_max. Example: x(t)=cos(t), y(t)=sin(t), t:[0, 2*pi]\n"
            "  3) Implicit: F(x,y)=0. You can add multiple boxes.\n"
            "• Zoom: use the mouse wheel to zoom in/out\n"
            "• Pan: hold left mouse to move.\n"
            "• “Zoom −2-->2” resets view to x ∈ [−2,2] with square aspect ratio.\n"
            "• 'Degrees (°)': when ON, sin/cos/tan take degrees; when OFF, use radians.\n"
            "• 'Grid': toggle faint grid.\n"
            "• Syntax & functions:\n"
            "  - Addition, subtraction, multiplication, division: x + y, x - y, x*y, x/y\n"
            "  - Power: x^2 or x**2\n"
            "  - Constants: pi, e\n"
            "  - Square root: sqrt(x)\n"
            "  - Exponential & natural log: exp(x), log(x)\n"
            "  - Trig: sin, cos, tan; inverses: asin, acos, atan\n"
            "  - Hyperbolic: sinh, cosh, tanh\n",
        "close_button": "Close",
        "mode_label": "Mode:",
        "mode_explicit": "Function ",
        "mode_parametric": "Parametric ",
        "mode_implicit": "Implicit equation ",
        "grid_label": "Grid",
        "deg_label": "Degrees (°)",
        "draw_button": "Draw",
        "home_button": "Zoom −2-->2",
        "frame_exp_title": "Function: y = f(x)",
        "exp_y_label": "y =",
        "frame_par_title": "Parametric: x = x(t),  y = y(t)",
        "par_x_label": "x(t) =",
        "par_y_label": "y(t) =",
        "tmin_label": "t_min",
        "tmax_label": "t_max",
        "frame_imp_title": "Implicit equations: F(x,y)=0 ",
        "F_label": "F(x,y) = 0:",
        "add_button": "add",
        "delete_button": "delete",
        "warn_limit_title": "Limit",
        "warn_limit_text": "Maximum {n} equations.",
        "error_title": "Error",
        "err_no_implicit_expr": "No equation entered for F(x,y).",
        "err_param_no_points": "No valid points for (x(t), y(t)).",
        "legend_y": "y = ",
        "legend_param_x": "x(t) = ",
        "legend_param_y": "y(t) = ",
        "hint_text":
            "Syntax tips:\n"
            "- Addition, subtraction, multiplication, division:  x + y,  x - y,  x*y,  x/y\n"
            "- Power:  x^2  or  x**2\n"
            "- Absolute value:  abs(x)\n"
            "- Constants:  pi, e\n"
            "- Square root:  sqrt(x)\n"
    }
}
THEME = {
    "background": "#F4F6FB", "surface": "#FFFFFF", "plot": "#FDFEFF",
    "text": "#192640", "muted": "#65748C", "border": "#E5EAF2",
    "input": "#F8FAFD", "accent": "#5B50E8", "purple": "#A14BC4",
    "green": "#149B88", "error": "#C54157",
}

I18N_DATA["vi"].update({
    "app_title": "Oxy Plotter · Không gian đồ thị",
    "brand_tagline": "Nhìn toán học theo một cách khác.",
    "expressions_title": "Biểu thức",
    "expressions_caption": "Từ một công thức, mở ra một đồ thị.",
    "mode_explicit": "Hàm số", "mode_parametric": "Tham số", "mode_implicit": "Tổng quát",
    "description_explicit": "Nhập hàm theo x để khám phá hình dáng của nó.",
    "description_parametric": "Mô tả đường cong bằng hai hàm theo tham số t.",
    "description_implicit": "Nhập phương trình theo x và y. Thêm tối đa 8 đường cùng lúc.",
    "examples_title": "Thử một ví dụ", "display_title": "Hiển thị",
    "example_wave": "Sóng sin", "example_parabola": "Parabol", "example_reciprocal": "1/x",
    "example_circle": "Đường tròn", "example_flower": "Hoa hồng", "example_lissajous": "Lissajous",
    "example_heart": "Trái tim", "example_hyperbola": "Hyperbol",
    "grid_label": "Hiển thị lưới tọa độ", "deg_label": "Dùng góc độ (°)",
    "draw_button": "Vẽ đồ thị  →", "draw_shortcut": "Enter để vẽ · Ctrl + Enter ở mọi vị trí",
    "graph_title": "Không gian đồ thị", "reset_view": "Đặt lại khung",
    "add_equation": "+  Thêm phương trình", "equation_limit": "Bạn có thể vẽ tối đa 8 phương trình cùng lúc.",
    "equation_summary": "{n} phương trình · mỗi đường một màu",
    "interaction_hint": "Lăn chuột để zoom · Kéo để di chuyển · F1 để xem hướng dẫn",
    "status_ready": "Sẵn sàng", "status_rendered": "Đã vẽ · {ms} ms", "status_error": "Kiểm tra biểu thức",
    "input_error": "Chưa vẽ được: {message}",
    "no_valid_points": "Không có điểm hợp lệ trong vùng đang xem. Hãy kiểm tra biểu thức hoặc đổi khung nhìn.",
})
I18N_DATA["en"].update({
    "app_title": "Oxy Plotter · Graphing Studio",
    "brand_tagline": "A different way to see mathematics.",
    "expressions_title": "Expressions", "expressions_caption": "A formula. A new perspective.",
    "mode_explicit": "Function", "mode_parametric": "Parametric", "mode_implicit": "Implicit",
    "description_explicit": "Enter a function of x and explore its shape.",
    "description_parametric": "Describe a curve with two functions of the parameter t.",
    "description_implicit": "Enter an equation in x and y. Layer up to 8 curves.",
    "examples_title": "Try an example", "display_title": "Display",
    "example_wave": "Sine wave", "example_parabola": "Parabola", "example_reciprocal": "1/x",
    "example_circle": "Circle", "example_flower": "Rose", "example_lissajous": "Lissajous",
    "example_heart": "Heart", "example_hyperbola": "Hyperbola",
    "grid_label": "Show coordinate grid", "deg_label": "Use degrees (°)",
    "draw_button": "Plot graph  →", "draw_shortcut": "Enter to plot · Ctrl + Enter from anywhere",
    "graph_title": "Graphing space", "reset_view": "Reset view",
    "add_equation": "+  Add equation", "equation_limit": "You can plot up to 8 equations at once.",
    "equation_summary": "{n} equations · a colour for each curve",
    "interaction_hint": "Scroll to zoom · Drag to pan · F1 for help",
    "status_ready": "Ready", "status_rendered": "Plotted · {ms} ms", "status_error": "Check your expression",
    "input_error": "Unable to plot: {message}",
    "no_valid_points": "No valid points in this view. Check the expression or change the viewing range.",
})
I18N_DATA["vi"]["help_body"] = (
    "BẮT ĐẦU\n"
    "Chọn chế độ, nhập công thức rồi bấm Vẽ đồ thị hoặc Enter. Các ví dụ có sẵn giúp bạn thử nhanh.\n\n"
    "BA CHẾ ĐỘ\n"
    "• Hàm số: y = sin(x) + 0.1*x.\n"
    "• Tham số: x(t) = 3*cos(t), y(t) = 3*sin(t), t từ 0 đến 2*pi.\n"
    "• Tổng quát: x^2 + y^2 = 9. Dùng Thêm phương trình để vẽ tối đa 8 đường cùng lúc. Mỗi hàng có một màu riêng.\n\n"
    "KHÁM PHÁ ĐỒ THỊ\n"
    "• Lăn chuột hoặc bấm + / − để zoom. Kéo chuột trái để di chuyển.\n"
    "• Đặt lại khung đưa đồ thị về quanh gốc tọa độ.\n"
    "• Bật/tắt lưới và chọn dùng góc độ (°). Khi tắt, các hàm lượng giác dùng radian.\n"
    "• Chuyển VI / EN để thay đổi ngôn ngữ. Ctrl + Enter để vẽ ở mọi vị trí.\n\n"
    "CÚ PHÁP\n"
    "Cộng, trừ, nhân, chia: +  -  *  /\nLũy thừa: x^2 hoặc x**2\n"
    "Hằng số: pi, e\nCác hàm: abs, sqrt, exp, log, sin, cos, tan, asin, acos, atan, sinh, cosh, tanh."
)
I18N_DATA["en"]["help_body"] = (
    "GETTING STARTED\n"
    "Choose a mode, enter an expression, then click Plot graph or press Enter. Try the examples for a quick start.\n\n"
    "THREE MODES\n"
    "• Function: y = sin(x) + 0.1*x.\n"
    "• Parametric: x(t) = 3*cos(t), y(t) = 3*sin(t), t from 0 to 2*pi.\n"
    "• Implicit: x^2 + y^2 = 9. Use Add equation to layer up to 8 curves, each with its own colour.\n\n"
    "EXPLORE\n"
    "• Scroll or use + / − to zoom. Drag with the left mouse button to pan.\n"
    "• Reset view returns to the area around the origin.\n"
    "• Toggle the coordinate grid or use degrees (°). Trigonometric functions use radians when degrees are off.\n"
    "• Switch VI / EN to change the language. Ctrl + Enter plots from anywhere.\n\n"
    "SYNTAX\n"
    "Arithmetic: +  -  *  /\nPowers: x^2 or x**2\nConstants: pi, e\n"
    "Functions: abs, sqrt, exp, log, sin, cos, tan, asin, acos, atan, sinh, cosh, tanh."
)

i18n = I18N(I18N_DATA, default_lang="vi")
def B(widget, key, attr="text", **fmt):  # helper rút gọn
    return i18n.bind(widget, key, attr, **fmt)
def T(key, **fmt):
    return i18n.tr(key, **fmt)

# =========================
# Cấu hình canvas & world
# =========================
W, H = 900, 620
xmin, xmax = -10.0, 10.0
ymin, ymax = -8.0, 8.0

# Trạng thái pan / debounce
_pan_active = False
_pan_last_u = 0
_pan_last_v = 0
_redraw_job = None
_refine_job = None

# Bảng màu
_COLORS = ["#149B88", "#5B50E8", "#EB8B3B", "#B054BA", "#3998D4", "#CF5770", "#718A3C", "#6F6BC0"]

# Luôn bật tỉ lệ ô vuông
class AlwaysTrue:
    def get(self): return True
equal_var = AlwaysTrue()  # <- luôn True

# =========================
# Parser an toàn cho biểu thức
# =========================
_ALLOWED_FUNCS = {
    # gốc
    "abs": abs, "pi": math.pi, "e": math.e,
    "floor": math.floor, "ceil": math.ceil, "fabs": math.fabs,
    "exp": math.exp, "log": math.log, "sqrt": math.sqrt,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    # bổ sung quen tay
    "pow": math.pow, "hypot": math.hypot, "atan2": math.atan2,
    "min": min, "max": max, "round": round,
    "sign": (lambda x: -1.0 if x < 0 else (1.0 if x > 0 else 0.0)),
}
_ALLOWED_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Load,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod,
    ast.USub, ast.UAdd, ast.Name, ast.Constant
)

def _validate_ast(node):
    if not isinstance(node, _ALLOWED_NODES):
        raise ValueError(f"Thành phần không cho phép: {type(node).__name__}")
    for child in ast.iter_child_nodes(node):
        _validate_ast(child)

def _wrap_degrees(env):
    def _deg_in(f):  return lambda x: f(math.radians(x))
    def _deg_out(f): return lambda x: math.degrees(f(x))
    e = dict(env)
    if "sin" in e:  e["sin"]  = _deg_in(e["sin"])
    if "cos" in e:  e["cos"]  = _deg_in(e["cos"])
    if "tan" in e:  e["tan"]  = _deg_in(e["tan"])
    if "asin" in e: e["asin"] = _deg_out(e["asin"])
    if "acos" in e: e["acos"] = _deg_out(e["acos"])
    if "atan" in e: e["atan"] = _deg_out(e["atan"])
    return e

def _eval_number(expr_str, use_degrees=False):
    s = expr_str.strip().replace("^", "**")
    if s == "":
        raise ValueError("Giá trị rỗng.")
    node = ast.parse(s, mode="eval")
    _validate_ast(node)
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    for name in names:
        if name not in _ALLOWED_FUNCS:
            raise ValueError(f"Tên không được phép: '{name}'")
    env = dict(_ALLOWED_FUNCS)
    if use_degrees:
        env = _wrap_degrees(env)
    code = compile(node, "<num>", "eval")
    return float(eval(code, {"__builtins__": {}}, env))

def build_callable(expr_str, var_name="x", use_degrees=False):
    s = expr_str.strip()
    if s.lower().startswith("y=") or s.lower().startswith("y ="):
        s = s.split("=", 1)[1].strip()
    s = s.replace("^", "**")
    node = ast.parse(s, mode="eval")
    _validate_ast(node)
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    for name in names:
        if name not in _ALLOWED_FUNCS and name != var_name:
            raise ValueError(f"Tên không được phép: '{name}'")
    env = dict(_ALLOWED_FUNCS)
    if use_degrees:
        env = _wrap_degrees(env)
    code = compile(node, "<expr>", "eval")
    def f(val):
        loc = dict(env); loc[var_name] = val
        return eval(code, {"__builtins__": {}}, loc)
    return f, s

def build_callable_2vars(expr_str, use_degrees=False):
    s = expr_str.strip()
    if "=" in s:
        left, right = s.split("=", 1)
        s = f"({left}) - ({right})"
    s = s.replace("^", "**")
    node = ast.parse(s, mode="eval")
    _validate_ast(node)
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    for name in names:
        if name not in _ALLOWED_FUNCS and name not in ("x", "y"):
            raise ValueError(f"Tên không được phép: '{name}'")
    env = dict(_ALLOWED_FUNCS)
    if use_degrees:
        env = _wrap_degrees(env)
    code = compile(node, "<expr>", "eval")
    def F(x, y):
        loc = dict(env); loc["x"] = x; loc["y"] = y
        return eval(code, {"__builtins__": {}}, loc)
    return F, s

def build_callable_2vars_vec(expr_str, use_degrees=False):
    s = expr_str.strip()
    if "=" in s:
        left, right = s.split("=", 1)
        s = f"({left}) - ({right})"
    s = s.replace("^", "**")
    node = ast.parse(s, mode="eval")
    _validate_ast(node)
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    allowed = {"x","y","abs","pi","e","floor","ceil","fabs","exp","log","sqrt",
               "sin","cos","tan","asin","acos","atan","sinh","cosh","tanh",
               "pow","hypot","atan2","min","max","round","sign"}
    for name in names:
        if name not in allowed:
            raise ValueError(f"Tên không được phép: '{name}'")
    if not _HAS_NUMPY:
        raise RuntimeError("NumPy không sẵn có.")
    env = {
        "abs": np.abs, "pi": np.pi, "e": np.e,
        "floor": np.floor, "ceil": np.ceil, "fabs": np.fabs,
        "exp": np.exp, "log": np.log, "sqrt": np.sqrt,
        "sin": np.sin, "cos": np.cos, "tan": np.tan,
        "asin": np.arcsin, "acos": np.arccos, "atan": np.arctan,
        "sinh": np.sinh, "cosh": np.cosh, "tanh": np.tanh,
        "pow": np.power, "hypot": np.hypot, "atan2": np.arctan2,
        "min": np.minimum, "max": np.maximum, "round": np.round, "sign": np.sign,
    }
    if use_degrees:
        env["sin"]  = lambda x: np.sin(np.radians(x))
        env["cos"]  = lambda x: np.cos(np.radians(x))
        env["tan"]  = lambda x: np.tan(np.radians(x))
        env["asin"] = lambda x: np.degrees(np.arcsin(x))
        env["acos"] = lambda x: np.degrees(np.arccos(x))
        env["atan"] = lambda x: np.degrees(np.arctan(x))
    code = compile(node, "<expr_vec>", "eval")
    def Fvec(x, y):
        loc = dict(env); loc["x"] = x; loc["y"] = y
        return eval(code, {"__builtins__": {}}, loc)
    return Fvec, s

# =========================
# Toạ độ & lưới
# =========================
def world_to_screen(x, y):
    u = (x - xmin) / (xmax - xmin) * W
    v = H - (y - ymin) / (ymax - ymin) * H
    return u, v

def screen_to_world(u, v):
    x = xmin + (u / W) * (xmax - xmin)
    y = ymin + (1 - v / H) * (ymax - ymin)
    return x, y

def nice_step_for(span, target_lines=10):
    raw = span / max(1, target_lines)
    k = 0
    while raw >= 10: raw /= 10; k += 1
    while raw < 1:   raw *= 10; k -= 1
    for base in (1, 2, 5, 10):
        if raw <= base:
            return base * (10 ** k)
    return 10 ** (k + 1)

# =========================
# Ép tỉ lệ vuông (có dùng anchor/lock)
# =========================
def enforce_equal_aspect(anchor=None, lock=None):
    global xmin, xmax, ymin, ymax, W, H
    xspan = xmax - xmin; yspan = ymax - ymin
    if xspan <= 0 or yspan <= 0: return
    cx = anchor[0] if (anchor and len(anchor)==2) else (xmin + xmax)/2.0
    cy = anchor[1] if (anchor and len(anchor)==2) else (ymin + ymax)/2.0
    desired = H / W
    if lock == "x":
        yspan_new = xspan * desired
        ymin, ymax = cy - yspan_new/2, cy + yspan_new/2
        return
    if lock == "y":
        xspan_new = yspan / desired
        xmin, xmax = cx - xspan_new/2, cx + xspan_new/2
        return
    current = yspan / xspan
    if abs(current - desired) < 1e-12: return
    if current < desired:
        yspan_new = xspan * desired
        ymin, ymax = cy - yspan_new/2, cy + yspan_new/2
    else:
        xspan_new = yspan / desired
        xmin, xmax = cx - xspan_new/2, cx + xspan_new/2

# =========================
# Trục + lưới + vạch chia
# =========================
def draw_axes(canvas, show_grid=True):
    span = max(xmax - xmin, ymax - ymin)
    step = nice_step_for(span, target_lines=10)
    if show_grid:
        minor = step / 5
        for spacing, colour in ((minor, "#F0F3F8"), (step, "#E4EAF3")):
            if spacing / (xmax - xmin) * W < 9:
                continue
            x = math.ceil(xmin / spacing) * spacing
            while x <= xmax:
                u, _ = world_to_screen(x, 0)
                canvas.create_line(u, 0, u, H, fill=colour, tags="grid")
                x += spacing
            y = math.ceil(ymin / spacing) * spacing
            while y <= ymax:
                _, v = world_to_screen(0, y)
                canvas.create_line(0, v, W, v, fill=colour, tags="grid")
                y += spacing
    u_zero, v_zero = world_to_screen(0, 0)
    axis_colour, label_colour = "#97A4B8", "#8A97AB"
    if ymin <= 0 <= ymax:
        canvas.create_line(0, v_zero, W - 5, v_zero, fill=axis_colour,
                           width=1.3, arrow=tk.LAST, arrowshape=(6, 7, 3), tags="axes")
        canvas.create_text(W - 16, min(H - 13, max(13, v_zero + 17)),
                           text="x", fill=label_colour, font=("Segoe UI", 10, "italic"), tags="axes")
    if xmin <= 0 <= xmax:
        canvas.create_line(u_zero, H, u_zero, 5, fill=axis_colour,
                           width=1.3, arrow=tk.LAST, arrowshape=(6, 7, 3), tags="axes")
        canvas.create_text(min(W - 12, max(12, u_zero + 14)), 16,
                           text="y", fill=label_colour, font=("Segoe UI", 10, "italic"), tags="axes")
    tick_v = min(H - 23, max(9, v_zero))
    tick_u = min(W - 9, max(34, u_zero))
    x = math.ceil(xmin / step) * step
    while x <= xmax:
        u, _ = world_to_screen(x, 0)
        if abs(x) > step * 1e-8 and 20 < u < W - 24:
            canvas.create_text(u, tick_v + 15, text=f"{x:g}", fill=label_colour,
                               font=("Segoe UI", 9), tags="axes")
        x += step
    y = math.ceil(ymin / step) * step
    while y <= ymax:
        _, v = world_to_screen(0, y)
        if abs(y) > step * 1e-8 and 26 < v < H - 16:
            canvas.create_text(tick_u - 10, v, text=f"{y:g}", anchor="e", fill=label_colour,
                               font=("Segoe UI", 9), tags="axes")
        y += step
    if 20 < u_zero < W - 20 and 12 < v_zero < H - 24:
        canvas.create_text(u_zero - 11, v_zero + 15, text="0", fill=label_colour,
                           font=("Segoe UI", 9), tags="axes")

# =========================
# Vẽ hàm số y=f(x)
# =========================
def draw_function(canvas, f, label, samples, with_grid, equal_aspect, fit_y_bounds, aspect_lock_axis=None):
    global ymin, ymax
    xs, ys = [], []
    for i in range(samples + 1):
        x = xmin + (xmax - xmin) * i / samples
        try:
            y = float(f(x))
        except Exception:
            y = float("nan")
        xs.append(x); ys.append(y)

    if not any(math.isfinite(y) for y in ys):
        raise ValueError(T("no_valid_points"))
    if fit_y_bounds:
        finite = [y for y in ys if math.isfinite(y)]
        if finite:
            y_min, y_max = min(finite), max(finite)
            pad = 1.0 if abs(y_max - y_min) < 1e-9 else 0.1 * (y_max - y_min)
            ymin = min(ymin, y_min - pad)
            ymax = max(ymax, y_max + pad)

    if equal_aspect:
        enforce_equal_aspect(lock=aspect_lock_axis)

    draw_axes(canvas, show_grid=with_grid)

    jump_thresh = H * 2.0
    last = None
    last_x = None
    last_y = None
    for x, y in zip(xs, ys):
        if not math.isfinite(y) or abs(y) > 1e6:
            last = None; last_x = None; last_y = None; continue
        u, v = world_to_screen(x, y)
        if last is not None:
            dy = y - last_y if last_y is not None else 0.0
            dx = x - last_x if last_x is not None else None
            steep = (dx is not None and abs(dx) > 0 and abs(dy/dx) > 1e3)
            if (abs(v - last[1]) < jump_thresh) and not steep:
                canvas.create_line(last[0], last[1], u, v, fill=THEME["accent"], width=2.3)
        last = (u, v); last_x = x; last_y = y



# =========================
# Vẽ tham số (x(t), y(t))
# =========================
def draw_parametric(canvas, fx, fy, tmin, tmax, samples, with_grid, equal_aspect, fit_bounds):
    global xmin, xmax, ymin, ymax
    xs_calc, ys_calc = [], []
    for i in range(samples + 1):
        t = tmin + (tmax - tmin) * i / samples
        try:
            x = float(fx(t)); y = float(fy(t))
        except Exception:
            x, y = float("nan"), float("nan")
        xs_calc.append(x); ys_calc.append(y)

    pts = [(x, y) for x, y in zip(xs_calc, ys_calc)
           if math.isfinite(x) and math.isfinite(y)]
    if not pts:
        raise ValueError(T("err_param_no_points"))

    if fit_bounds:
        x_min, x_max = min(p[0] for p in pts), max(p[0] for p in pts)
        y_min, y_max = min(p[1] for p in pts), max(p[1] for p in pts)
        x_pad = max(1.0, 0.1 * (x_max - x_min if x_max != x_min else 1.0))
        y_pad = max(1.0, 0.1 * (y_max - y_min if y_max != y_min else 1.0))
        xmin, xmax = x_min - x_pad, x_max + x_pad
        ymin, ymax = y_min - y_pad, y_max + y_pad

    if equal_aspect:
        enforce_equal_aspect()

    draw_axes(canvas, show_grid=with_grid)

    jump_thresh = max(W, H) * 0.5
    last = None
    for (x, y) in zip(xs_calc, ys_calc):
        if not (math.isfinite(x) and math.isfinite(y)):
            last = None; continue
        u, v = world_to_screen(x, y)
        if last is not None:
            du, dv = u - last[0], v - last[1]
            if (du*du + dv*dv) ** 0.5 < jump_thresh:
                canvas.create_line(last[0], last[1], u, v, fill=THEME["purple"], width=2.3)
        last = (u, v)



# =========================
# Vẽ tổng quát F(x,y)=0
# =========================
def draw_implicit(canvas, F_scalar, samples, with_grid, label_text, equal_aspect,
                  quality='high', F_vec=None, stroke="#149B88", show_label=True, draw_base=True):
    global xmin, xmax, ymin, ymax

    if equal_aspect:
        enforce_equal_aspect()

    px_step = 10 if quality == 'low' else 3
    nx = max(50, min(int(W / px_step), 800, samples))
    ny = max(50, int(nx * (H / W)))

    dx = (xmax - xmin) / nx
    dy = (ymax - ymin) / ny

    if F_vec is not None and _HAS_NUMPY:
        xs = np.linspace(xmin, xmax, nx + 1)
        ys = np.linspace(ymin, ymax, ny + 1)
        X, Y = np.meshgrid(xs, ys, indexing='ij')
        with np.errstate(all="ignore"):
            Z = np.broadcast_to(np.asarray(F_vec(X, Y)), X.shape)
        def val(i, j):
            v = Z[i, j]
            try:
                return float(v)
            except Exception:
                return float("nan")
    else:
        vals = [[None]*(ny+1) for _ in range(nx+1)]
        for i in range(nx+1):
            x = xmin + i*dx
            for j in range(ny+1):
                y = ymin + j*dy
                try:
                    v = float(F_scalar(x, y))
                except Exception:
                    v = float("nan")
                vals[i][j] = v
        def val(i, j):
            return vals[i][j]

    def interp(xa, ya, fa, xb, yb, fb):
        if not (math.isfinite(fa) and math.isfinite(fb)):
            return None
        if fa == fb: return None
        t = fa / (fa - fb)
        if t < 0 or t > 1: return None
        return (xa + t*(xb - xa), ya + t*(yb - ya))

    if draw_base:
        draw_axes(canvas, show_grid=with_grid)

    for i in range(nx):
        x0 = xmin + i*dx; x1 = x0 + dx
        for j in range(ny):
            y0 = ymin + j*dy; y1 = y0 + dy

            f00 = val(i, j)
            f10 = val(i+1, j)
            f11 = val(i+1, j+1)
            f01 = val(i, j+1)
            if not (math.isfinite(f00) and math.isfinite(f10) and
                    math.isfinite(f11) and math.isfinite(f01)):
                continue

            pts = []
            if f00 == 0.0: pts.append((x0, y0))
            if f10 == 0.0: pts.append((x1, y0))
            if f11 == 0.0: pts.append((x1, y1))
            if f01 == 0.0: pts.append((x0, y1))

            for (xa,ya,fa, xb,yb,fb) in [
                (x0,y0,f00, x1,y0,f10),
                (x1,y0,f10, x1,y1,f11),
                (x1,y1,f11, x0,y1,f01),
                (x0,y1,f01, x0,y0,f00)
            ]:
                p = interp(xa, ya, fa, xb, yb, fb)
                if p: pts.append(p)

            # loại trùng
            uniq=[]
            for P in pts:
                if all(not (abs(P[0]-Q[0])<1e-9 and abs(P[1]-Q[1])<1e-9) for Q in uniq):
                    uniq.append(P)
            pts=uniq

            if len(pts) >= 2:
                for k in range(0, len(pts)-1, 2):
                    u0,v0 = world_to_screen(*pts[k])
                    u1,v1 = world_to_screen(*pts[k+1])
                    canvas.create_line(u0, v0, u1, v1, fill=stroke, width=2)

    if show_label and label_text:
        canvas.create_text(70, 60, anchor="w",
                           text=f"{label_text}",
                           fill=stroke, font=("Segoe UI", 9, "italic"))

# =========================
# Redraw helper / debounce
# =========================
def redraw_current(fit, aspect_lock_axis=None, quality='high'):
    mode = mode_var.get()
    use_deg = deg_var.get()
    show_grid = grid_var.get()
    equal = equal_var.get()
    # số mẫu: theo bề rộng canvas, giới hạn bởi cấu hình (samples_var)
    smp_hint = int(W * 1.2)
    smp = max(200, min(smp_hint, int(samples_var.get())))
    canvas.delete("all")

    if mode == "explicit":
        expr = expr_var.get().strip()
        f, expr_norm = build_callable(expr, var_name="x", use_degrees=use_deg)
        draw_function(canvas, f, expr_norm, smp, show_grid, equal,
                      fit_y_bounds=fit, aspect_lock_axis=aspect_lock_axis)

    elif mode == "parametric":
        fx, _ = build_callable(x_expr_var.get().strip(), var_name="t", use_degrees=use_deg)
        fy, _ = build_callable(y_expr_var.get().strip(), var_name="t", use_degrees=use_deg)
        tmin = _eval_number(tmin_var.get(), use_degrees=use_deg)
        tmax = _eval_number(tmax_var.get(), use_degrees=use_deg)
        if tmax < tmin:
            tmin, tmax = tmax, tmin
        draw_parametric(canvas, fx, fy, tmin, tmax, smp, show_grid, equal, fit_bounds=fit)

    else:  # implicit
        active_rows = [(index, col["var"].get().strip())
                       for index, col in enumerate(impl_cols) if col["var"].get().strip()]
        exprs = [expression for index, expression in active_rows]
        if not exprs:
            raise ValueError(T("err_no_implicit_expr"))

        for idx, (colour_index, s) in enumerate(active_rows):
            F_scalar, _ = build_callable_2vars(s, use_degrees=use_deg)
            F_vec = None
            if _HAS_NUMPY:
                try:
                    F_vec, _ = build_callable_2vars_vec(s, use_degrees=use_deg)
                except Exception:
                    F_vec = None

            draw_implicit(canvas, F_scalar, smp,
                with_grid=(show_grid and idx == 0),
                label_text=s,
                equal_aspect=(equal and idx == 0),
                quality=quality,
                F_vec=F_vec,
                stroke=_COLORS[colour_index % len(_COLORS)],
                show_label=False, draw_base=(idx == 0))

        # Chú giải xếp dọc (góc trái trên)
        legend_x = 12
        legend_y0 = 12
        line_h = 18
        box_w = 12
        for idx, (colour_index, s) in enumerate(active_rows):
            y = legend_y0 + idx * line_h
            color = _COLORS[colour_index % len(_COLORS)]
            canvas.create_rectangle(legend_x, y-6, legend_x+box_w, y+6,
                                    fill=color, outline=color)
            canvas.create_text(legend_x + box_w + 6, y,
                               anchor="w", text=s, fill=color,
                               font=("Segoe UI", 9, "italic"))



# =========================
# Zoom/Pan handlers
# =========================
def _zoom_preview(u, v, factor, lock=None):
    global xmin, xmax, ymin, ymax
    old_xspan = xmax - xmin
    old_yspan = ymax - ymin
    wx, wy = screen_to_world(u, v)
    xmin = wx - (wx - xmin) * factor
    xmax = wx + (xmax - wx) * factor
    ymin = wy - (wy - ymin) * factor
    ymax = wy + (ymax - wy) * factor
    if equal_var.get():
        enforce_equal_aspect(anchor=(wx, wy), lock=lock)
    new_xspan = xmax - xmin
    new_yspan = ymax - ymin
    sx = old_xspan / new_xspan if new_xspan != 0 else 1.0
    sy = old_yspan / new_yspan if new_yspan != 0 else 1.0
    canvas.scale("all", u, v, sx, sy)

def _on_mousewheel(event):
    delta = event.delta
    if delta == 0:
        return
    step = 0.1
    factor = 1.0 - step if delta > 0 else 1.0 + step
    # Shift => khóa theo X, Ctrl => khóa theo Y
    lock = None
    if (event.state & 0x0001):  # Shift
        lock = "x"
    elif (event.state & 0x0004):  # Ctrl
        lock = "y"
    global _redraw_job, _refine_job
    if _redraw_job:
        root.after_cancel(_redraw_job); _redraw_job = None
    if _refine_job:
        root.after_cancel(_refine_job); _refine_job = None
    _zoom_preview(event.x, event.y, factor, lock=lock)
    _refine_job = root.after(140, lambda: _draw_safely(fit=False, aspect_lock_axis=None, quality='high'))

def _on_mousewheel_linux_up(event):
    _on_mousewheel(type("E", (), {"delta": 120, "x": event.x, "y": event.y, "state": 0}))

def _on_mousewheel_linux_down(event):
    _on_mousewheel(type("E", (), {"delta": -120, "x": event.x, "y": event.y, "state": 0}))

def _on_pan_start(event):
    global _pan_active, _pan_last_u, _pan_last_v, _redraw_job, _refine_job
    _pan_active = True
    _pan_last_u, _pan_last_v = event.x, event.y
    if _redraw_job:
        root.after_cancel(_redraw_job); _redraw_job = None
    if _refine_job:
        root.after_cancel(_refine_job); _refine_job = None

def _on_pan_move(event):
    global xmin, xmax, ymin, ymax, _pan_last_u, _pan_last_v, _pan_active
    if not _pan_active:
        return
    du = event.x - _pan_last_u
    dv = event.y - _pan_last_v
    _pan_last_u, _pan_last_v = event.x, event.y
    xspan = xmax - xmin
    yspan = ymax - ymin
    dxw = (du * xspan) / W
    dyw = (dv * yspan) / H
    xmin -= dxw; xmax -= dxw
    ymin += dyw; ymax += dyw
    canvas.move("all", du, dv)

def _on_pan_end(event):
    global _pan_active
    _pan_active = False
    _schedule_redraw(quality='high')

def _on_canvas_resize(event):
    global W, H
    newW = max(50, event.width)
    newH = max(50, event.height)
    if (newW, newH) == (W, H):
        return
    W, H = newW, newH
    if equal_var.get():
        enforce_equal_aspect()
    _schedule_redraw(quality='high')

# This fragment is appended to the preserved plotting engine by prepare.py.
# All widgets and callbacks stay in Oxy/main.py in the delivered application.

_MAX_TOTAL = 8
impl_cols = []
_help_win = None
_help_text_widget = None
_error_text = ""
_render_ms = None
_mode_buttons = {}
_language_buttons = {}
_example_buttons = []

EXAMPLES = {
    "explicit": [
        ("example_wave", "sin(x) + 0.1*x"),
        ("example_parabola", "x^2 - 2"),
        ("example_reciprocal", "1/x"),
    ],
    "parametric": [
        ("example_circle", ("3*cos(t)", "3*sin(t)", "0", "2*pi")),
        ("example_flower", ("3*cos(3*t)*cos(t)", "3*cos(3*t)*sin(t)", "0", "2*pi")),
        ("example_lissajous", ("3*sin(3*t)", "3*sin(2*t)", "0", "2*pi")),
    ],
    "implicit": [
        ("example_circle", "x^2 + y^2 = 9"),
        ("example_heart", "(x^2 + y^2 - 1)^3 - x^2*y^3 = 0"),
        ("example_hyperbola", "x^2 - y^2 = 4"),
    ],
}


def _label(parent, text=None, key=None, size=10, color=None, bold=False, **kwargs):
    font = kwargs.pop("font", ("Segoe UI", size, "bold" if bold else "normal"))
    widget = tk.Label(parent, text=text or "", bg=parent.cget("bg"),
                      fg=color or THEME["text"],
                      font=font, **kwargs)
    if key:
        B(widget, key)
    return widget


def _button(parent, text=None, key=None, command=None, variant="soft", **kwargs):
    style = {"primary": "Primary.TButton", "soft": "Soft.TButton",
             "quiet": "Quiet.TButton", "small": "Small.TButton"}[variant]
    widget = ttk.Button(parent, text=text or "", command=command, style=style,
                        cursor="hand2", **kwargs)
    if key:
        B(widget, key)
    return widget


def _entry(parent, variable):
    border = tk.Frame(parent, bg=THEME["border"], padx=1, pady=1)
    entry = tk.Entry(border, textvariable=variable, bd=0, relief="flat",
                     bg=THEME["input"], fg=THEME["text"],
                     insertbackground=THEME["accent"],
                     selectbackground=THEME["accent"], selectforeground="white",
                     font=("Consolas", 12), highlightthickness=0)
    entry.pack(fill="x", ipady=9, padx=0)
    entry.bind("<FocusIn>", lambda event: border.configure(bg=THEME["accent"]))
    entry.bind("<FocusOut>", lambda event: border.configure(bg=THEME["border"]))
    entry.bind("<Return>", lambda event: on_draw())
    return border, entry


def _field(parent, label, variable):
    row = tk.Frame(parent, bg=THEME["surface"])
    row.pack(fill="x", pady=(0, 13))
    _label(row, text=label, color=THEME["muted"]).pack(anchor="w", pady=(0, 6))
    border, entry = _entry(row, variable)
    border.pack(fill="x")
    return entry


def _separator(parent, pady=14):
    tk.Frame(parent, height=1, bg=THEME["border"]).pack(fill="x", pady=pady)


def _scroll_form(event):
    if form.winfo_reqheight() > form_canvas.winfo_height():
        direction = -1 if event.delta > 0 else 1
        form_canvas.yview_scroll(direction * 2, "units")
    return "break"


def _bind_form_scroll(widget):
    widget.bind("<MouseWheel>", _scroll_form, add="+")
    for child in widget.winfo_children():
        _bind_form_scroll(child)


def _refresh_form_region(event=None):
    form_canvas.configure(scrollregion=form_canvas.bbox("all"))


def _resize_form(event):
    form_canvas.itemconfigure(form_window, width=event.width)
    _refresh_form_region()


def _regrid_impl_cols():
    for index, col in enumerate(impl_cols):
        col["frame"].grid(row=index, column=0, sticky="ew", pady=(0, 8))
        col["number"].configure(text=f"{index + 1:02d}",
                                fg=_COLORS[index % len(_COLORS)])
        col["btn"].configure(state="normal" if len(impl_cols) > 1 else "disabled")
    add_equation_button.configure(state="normal" if len(impl_cols) < _MAX_TOTAL else "disabled")
    equation_count_var.set(f"{len(impl_cols)} / {_MAX_TOTAL}")
    root.after_idle(_refresh_form_region)


def add_impl_col(default_text=""):
    if len(impl_cols) >= _MAX_TOTAL:
        messagebox.showinfo(T("warn_limit_title"), T("equation_limit"), parent=root)
        return
    row = tk.Frame(impl_container, bg=THEME["surface"])
    row.columnconfigure(1, weight=1)
    number = _label(row, text="01", size=9, bold=True)
    number.grid(row=0, column=0, padx=(0, 8))
    variable = tk.StringVar(value=default_text)
    border, entry = _entry(row, variable)
    border.grid(row=0, column=1, sticky="ew")
    remove = _button(row, text="×", variant="small",
                     command=lambda current=row: delete_impl_col(current), width=2)
    remove.grid(row=0, column=2, padx=(5, 0))
    impl_cols.append({"frame": row, "var": variable, "number": number,
                      "label": number, "btn": remove, "entry": entry})
    _bind_form_scroll(row)
    _regrid_impl_cols()
    return entry


def delete_impl_col(target_frame):
    if len(impl_cols) <= 1:
        return
    for index, col in enumerate(impl_cols):
        if col["frame"] is target_frame:
            col["frame"].destroy()
            del impl_cols[index]
            break
    _regrid_impl_cols()
    if mode_var.get() == "implicit":
        _schedule_redraw(quality="high")


def get_impl_exprs():
    return [col["var"].get().strip() for col in impl_cols if col["var"].get().strip()]


def _set_error(message=""):
    global _error_text
    _error_text = message
    error_var.set(message)
    if message:
        error_label.pack(fill="x", pady=(9, 0), before=draw_button)
        state_dot.configure(fg=THEME["error"])
        state_var.set(T("status_error"))
    else:
        error_label.pack_forget()
        state_dot.configure(fg=THEME["green"])
    root.after_idle(_refresh_form_region)


def _update_plot_info():
    mode = mode_var.get()
    mode_name_var.set(T("mode_" + mode).strip())
    if mode == "explicit":
        expression = expr_var.get().strip()
        equation = expression if re.match(r"^y\s*=", expression, flags=re.IGNORECASE) else "y = " + expression
        colour = THEME["accent"]
    elif mode == "parametric":
        equation = "x(t) = " + x_expr_var.get().strip() + "    y(t) = " + y_expr_var.get().strip()
        colour = THEME["purple"]
    else:
        count = len(get_impl_exprs())
        equation = T("equation_summary", n=count)
        colour = THEME["green"]
    equation_preview_var.set(equation)
    equation_dot.configure(fg=colour)
    range_var.set(f"x  [{xmin:.2f}, {xmax:.2f}]     y  [{ymin:.2f}, {ymax:.2f}]")
    if not _error_text:
        state_var.set(T("status_ready") if _render_ms is None else
                      T("status_rendered", ms=_render_ms))


def _draw_safely(fit=False, aspect_lock_axis=None, quality="high"):
    global _render_ms
    try:
        started = time.perf_counter()
        redraw_current(fit=fit, aspect_lock_axis=aspect_lock_axis, quality=quality)
        _render_ms = round((time.perf_counter() - started) * 1000)
        _set_error()
        _update_plot_info()
        return True
    except Exception as error:
        _set_error(T("input_error", message=str(error)))
        return False


def _cancel_pending_redraws():
    global _redraw_job, _refine_job
    for job in (_redraw_job, _refine_job):
        if job:
            try:
                root.after_cancel(job)
            except tk.TclError:
                pass
    _redraw_job = _refine_job = None


def _schedule_redraw(quality="low", fit=False, aspect_lock_axis=None):
    global _redraw_job, _refine_job
    _cancel_pending_redraws()

    def render():
        global _redraw_job
        _redraw_job = None
        _draw_safely(fit=fit, aspect_lock_axis=aspect_lock_axis, quality=quality)

    _redraw_job = root.after(16 if quality == "low" else 24, render)
    if quality == "low":
        def refine():
            global _refine_job
            _refine_job = None
            _draw_safely(fit=fit, aspect_lock_axis=aspect_lock_axis, quality="high")
        _refine_job = root.after(160, refine)


def on_draw():
    global ymin, ymax
    _cancel_pending_redraws()
    mode = mode_var.get()
    if mode == "explicit":
        ymin, ymax = -4.0, 4.0
        return _draw_safely(fit=True, aspect_lock_axis="x")
    return _draw_safely(fit=mode == "parametric")


def on_home_origin_xm2_2():
    global xmin, xmax, ymin, ymax
    _cancel_pending_redraws()
    xmin, xmax = -2.0, 2.0
    half_y = (xmax - xmin) * (H / W) / 2
    ymin, ymax = -half_y, half_y
    _draw_safely(fit=False, aspect_lock_axis="x")


def _reset_view():
    global xmin, xmax, ymin, ymax
    _cancel_pending_redraws()
    xmin, xmax = -6.0, 6.0
    half_y = (xmax - xmin) * (H / W) / 2
    ymin, ymax = -half_y, half_y
    _draw_safely(fit=False, aspect_lock_axis="x")


def _zoom_button(factor):
    _cancel_pending_redraws()
    _zoom_preview(W / 2, H / 2, factor)
    _draw_safely(fit=False)


def _track_pointer(event):
    x, y = screen_to_world(event.x, event.y)
    coordinates_var.set(f"x  {x: .3f}     y  {y: .3f}")


def _pack_mode_frame(frame):
    frame.pack(fill="x", pady=(16, 0))


def update_mode_ui(*_):
    for frame in (frame_exp, frame_par, frame_imp):
        frame.pack_forget()
    mode = mode_var.get()
    _pack_mode_frame({"explicit": frame_exp, "parametric": frame_par, "implicit": frame_imp}[mode])
    for name, button in _mode_buttons.items():
        button.configure(style="ModeSelected.TButton" if name == mode else "Mode.TButton")
    mode_description_var.set(T("description_" + mode))
    _set_error()
    _refresh_examples()
    _update_plot_info()
    form_canvas.yview_moveto(0)
    _schedule_redraw(quality="high")


def _select_mode(mode):
    mode_var.set(mode)
    update_mode_ui()


def _load_example(index):
    global xmin, xmax, ymin, ymax
    mode = mode_var.get()
    value = EXAMPLES[mode][index][1]
    xmin, xmax, ymin, ymax = -6.0, 6.0, -4.0, 4.0
    if mode == "explicit":
        expr_var.set(value)
    elif mode == "parametric":
        for variable, item in zip((x_expr_var, y_expr_var, tmin_var, tmax_var), value):
            variable.set(item)
        if deg_var.get():
            tmax_var.set("360")
    else:
        for col in impl_cols:
            col["frame"].destroy()
        impl_cols.clear()
        add_impl_col(value)
        if index == 1:
            xmin, xmax = -2.4, 2.4
        elif index == 0:
            xmin, xmax = -4.5, 4.5
    on_draw()


def _refresh_examples():
    for button, (key, value) in zip(_example_buttons, EXAMPLES[mode_var.get()]):
        button.configure(text=T(key))


def _switch_language(language):
    i18n.switch(language)


def close_help():
    global _help_win, _help_text_widget
    if _help_win and _help_win.winfo_exists():
        _help_win.destroy()
    _help_win = _help_text_widget = None


def show_help():
    global _help_win, _help_text_widget
    if _help_win and _help_win.winfo_exists():
        _help_win.lift()
        return
    _help_win = tk.Toplevel(root)
    _help_win.configure(bg=THEME["surface"])
    i18n.bind_title(_help_win, "help_title")
    dialog_x = root.winfo_rootx() + max(0, (root.winfo_width() - 660) // 2)
    dialog_y = root.winfo_rooty() + max(0, (root.winfo_height() - 560) // 2)
    _help_win.geometry(f"660x560+{dialog_x}+{dialog_y}")
    _help_win.minsize(520, 400)
    _help_win.columnconfigure(0, weight=1)
    _help_win.rowconfigure(1, weight=1)
    _help_win.transient(root)
    _help_win.grab_set()
    _help_win.protocol("WM_DELETE_WINDOW", close_help)
    _help_win.bind("<Escape>", lambda event: close_help())
    _label(_help_win, key="help_title", size=20, bold=True).grid(row=0, column=0, sticky="w", padx=25, pady=(24, 14))
    wrap = tk.Frame(_help_win, bg=THEME["surface"])
    wrap.grid(row=1, column=0, sticky="nsew", padx=25)
    text = tk.Text(wrap, wrap="word", relief="flat", borderwidth=0,
                   bg=THEME["surface"], fg=THEME["text"], font=("Segoe UI", 11),
                   spacing1=5, spacing3=5, padx=0, highlightthickness=0)
    scrollbar = ttk.Scrollbar(wrap, command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)
    text.insert("1.0", T("help_body"))
    text.configure(state="disabled")
    _help_text_widget = text
    _button(_help_win, key="close_button", command=close_help).grid(row=2, column=0, sticky="e", padx=25, pady=20)
    _help_win.after_idle(_help_win.focus_set)


def _after_lang_switch():
    for language, button in _language_buttons.items():
        button.configure(style="LanguageSelected.TButton" if language == i18n.lang else "Language.TButton")
    hint.configure(text=T("interaction_hint"))
    mode_description_var.set(T("description_" + mode_var.get()))
    _refresh_examples()
    if _help_win and _help_win.winfo_exists() and _help_text_widget:
        _help_text_widget.configure(state="normal")
        _help_text_widget.delete("1.0", "end")
        _help_text_widget.insert("1.0", T("help_body"))
        _help_text_widget.configure(state="disabled")
    _update_plot_info()
    _schedule_redraw(quality="high")


def _configure_styles():
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("TButton", font=("Segoe UI", 10), borderwidth=0,
                    focusthickness=0, padding=(12, 9))
    for name, background, foreground, hover in (
        ("Primary", THEME["accent"], "white", "#4338CA"),
        ("Soft", "#F0F1FE", THEME["accent"], "#E5E7FD"),
        ("Quiet", THEME["surface"], THEME["muted"], THEME["background"]),
        ("Small", THEME["surface"], THEME["muted"], "#FDEBED"),
        ("Mode", "#F4F6FA", THEME["muted"], "#EDEFFA"),
        ("ModeSelected", THEME["text"], "white", "#293956"),
        ("Language", THEME["background"], THEME["muted"], "#E8ECF4"),
        ("LanguageSelected", THEME["surface"], THEME["text"], THEME["surface"]),
    ):
        style.configure(name + ".TButton", background=background, foreground=foreground,
                        borderwidth=0, relief="flat")
        style.map(name + ".TButton", background=[("active", hover), ("disabled", "#F5F6F9")],
                  foreground=[("disabled", "#B1B9C9")])
    style.configure("Primary.TButton", font=("Segoe UI", 11, "bold"), padding=(18, 12))
    style.configure("Mode.TButton", padding=(6, 11), font=("Segoe UI", 10))
    style.configure("ModeSelected.TButton", padding=(6, 11), font=("Segoe UI", 10, "bold"))
    style.configure("Small.TButton", padding=(3, 7))
    style.configure("Language.TButton", padding=(10, 6), font=("Segoe UI", 9, "bold"))
    style.configure("LanguageSelected.TButton", padding=(10, 6), font=("Segoe UI", 9, "bold"))
    style.configure("TCheckbutton", background=THEME["surface"], foreground=THEME["text"],
                    font=("Segoe UI", 10), padding=(0, 4), indicatorsize=16)
    style.map("TCheckbutton", background=[("active", THEME["surface"])],
              indicatorbackground=[("selected", THEME["accent"]), ("!selected", "white")],
              indicatorforeground=[("selected", "white")])
    style.configure("Vertical.TScrollbar", background="#DDE3ED", troughcolor="white",
                    borderwidth=0, arrowsize=9, arrowcolor=THEME["muted"])


def build_app():
    global root, canvas, mode_var, grid_var, deg_var, samples_var
    global expr_var, x_expr_var, y_expr_var, tmin_var, tmax_var
    global frame_exp, frame_par, frame_imp, impl_container, form, form_canvas, form_window
    global hint, error_label, error_var, state_var, state_dot, range_var, coordinates_var
    global mode_name_var, mode_description_var, equation_preview_var, equation_dot
    global add_equation_button, equation_count_var, draw_button
    global _mode_buttons, _language_buttons, _example_buttons, impl_cols
    global _redraw_job, _refine_job, _render_ms, _error_text, _pan_active
    global W, H, xmin, xmax, ymin, ymax

    root = tk.Tk()
    root.configure(bg=THEME["background"])
    root.geometry("1280x820")
    root.minsize(1020, 680)
    root.option_add("*Font", ("Segoe UI", 10))
    i18n._bindings.clear()
    i18n._title_bindings.clear()
    i18n._menu_bindings.clear()
    i18n.bind_title(root, "app_title")
    _configure_styles()
    _mode_buttons, _language_buttons, _example_buttons = {}, {}, []
    impl_cols = []
    _redraw_job = _refine_job = None
    _render_ms = None
    _error_text = ""
    _pan_active = False
    W, H = 850, 600
    xmin, xmax, ymin, ymax = -6.0, 6.0, -4.0, 4.0

    mode_var = tk.StringVar(value="explicit")
    grid_var = tk.BooleanVar(value=True)
    deg_var = tk.BooleanVar(value=False)
    samples_var = tk.StringVar(value="1200")
    expr_var = tk.StringVar(value="sin(x) + 0.1*x")
    x_expr_var = tk.StringVar(value="3*cos(t)")
    y_expr_var = tk.StringVar(value="3*sin(t)")
    tmin_var, tmax_var = tk.StringVar(value="0"), tk.StringVar(value="2*pi")
    error_var, state_var = tk.StringVar(), tk.StringVar(value=T("status_ready"))
    range_var, coordinates_var = tk.StringVar(), tk.StringVar(value="x  —     y  —")
    mode_name_var, mode_description_var = tk.StringVar(), tk.StringVar()
    equation_preview_var, equation_count_var = tk.StringVar(), tk.StringVar()

    header = tk.Frame(root, bg=THEME["background"])
    header.pack(fill="x", padx=28, pady=(22, 20))
    logo = tk.Canvas(header, width=46, height=46, bg=THEME["background"], highlightthickness=0)
    logo.pack(side="left", padx=(0, 12))
    logo.create_oval(1, 1, 45, 45, fill=THEME["accent"], outline="")
    logo.create_line(10, 30, 37, 30, fill="#A5A0FA", width=1)
    logo.create_line(16, 37, 16, 9, fill="#A5A0FA", width=1)
    logo.create_line(8, 29, 14, 18, 20, 24, 27, 12, 37, 17,
                     fill="white", width=2.6, smooth=True)
    brand = tk.Frame(header, bg=THEME["background"])
    brand.pack(side="left")
    _label(brand, text="oxy", size=26, bold=True).pack(anchor="w")
    _label(brand, key="brand_tagline", size=10, color=THEME["muted"]).pack(anchor="w")
    _button(header, key="menu_help", command=show_help, variant="quiet").pack(side="right", padx=(14, 0))
    language = tk.Frame(header, bg="#E9EDF5", padx=3, pady=3)
    language.pack(side="right")
    for code, label in (("vi", "VI"), ("en", "EN")):
        button = ttk.Button(language, text=label, width=3, style="Language.TButton",
                            cursor="hand2", command=lambda current=code: _switch_language(current))
        button.pack(side="left", padx=1)
        _language_buttons[code] = button

    workspace = tk.Frame(root, bg=THEME["background"])
    workspace.pack(fill="both", expand=True, padx=28, pady=(0, 14))
    workspace.columnconfigure(1, weight=1)
    workspace.rowconfigure(0, weight=1)

    sidebar = tk.Frame(workspace, bg=THEME["surface"], width=342,
                        highlightbackground=THEME["border"], highlightcolor=THEME["border"], highlightthickness=1)
    sidebar.grid(row=0, column=0, sticky="ns", padx=(0, 18))
    sidebar.grid_propagate(False)
    sidebar.columnconfigure(0, weight=1)
    sidebar.rowconfigure(1, weight=1)
    sidebar_header = tk.Frame(sidebar, bg=THEME["surface"])
    sidebar_header.grid(row=0, column=0, sticky="ew", padx=22, pady=(21, 17))
    _label(sidebar_header, key="expressions_title", size=17, bold=True).pack(anchor="w")
    _label(sidebar_header, key="expressions_caption", color=THEME["muted"], size=9).pack(anchor="w", pady=(4, 0))

    scroll_area = tk.Frame(sidebar, bg=THEME["surface"])
    scroll_area.grid(row=1, column=0, sticky="nsew", padx=(21, 8))
    form_canvas = tk.Canvas(scroll_area, bg=THEME["surface"], highlightthickness=0, width=295)
    scrollbar = ttk.Scrollbar(scroll_area, orient="vertical", command=form_canvas.yview)
    form_canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    form_canvas.pack(side="left", fill="both", expand=True)
    form = tk.Frame(form_canvas, bg=THEME["surface"])
    form_window = form_canvas.create_window((0, 0), window=form, anchor="nw")
    form.bind("<Configure>", _refresh_form_region)
    form_canvas.bind("<Configure>", _resize_form)
    form_canvas.bind("<MouseWheel>", _scroll_form)

    mode_row = tk.Frame(form, bg=THEME["surface"])
    mode_row.pack(fill="x")
    for column, mode in enumerate(("explicit", "parametric", "implicit")):
        mode_row.columnconfigure(column, weight=1, uniform="modes")
        button = ttk.Button(mode_row, style="Mode.TButton", cursor="hand2", width=1,
                            command=lambda current=mode: _select_mode(current))
        B(button, "mode_" + mode)
        button.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 3, 0))
        _mode_buttons[mode] = button
    _label(form, textvariable=mode_description_var, color=THEME["muted"], size=9,
            anchor="w", justify="left", wraplength=280).pack(fill="x", pady=(11, 0))
    mode_area = tk.Frame(form, bg=THEME["surface"])
    mode_area.pack(fill="x")
    frame_exp = tk.Frame(mode_area, bg=THEME["surface"])
    _field(frame_exp, "y = f(x)", expr_var)
    frame_par = tk.Frame(mode_area, bg=THEME["surface"])
    _field(frame_par, "x(t)", x_expr_var)
    _field(frame_par, "y(t)", y_expr_var)
    limits = tk.Frame(frame_par, bg=THEME["surface"])
    limits.pack(fill="x", pady=(0, 13))
    limits.columnconfigure((0, 1), weight=1, uniform="limits")
    for column, label, variable in ((0, "t min", tmin_var), (1, "t max", tmax_var)):
        half = tk.Frame(limits, bg=THEME["surface"])
        half.grid(row=0, column=column, sticky="ew", padx=(0, 6) if column == 0 else (6, 0))
        _label(half, text=label, color=THEME["muted"]).pack(anchor="w", pady=(0, 6))
        border, entry = _entry(half, variable)
        border.pack(fill="x")
    frame_imp = tk.Frame(mode_area, bg=THEME["surface"])
    implicit_heading = tk.Frame(frame_imp, bg=THEME["surface"])
    implicit_heading.pack(fill="x", pady=(0, 9))
    _label(implicit_heading, text="F(x, y) = 0", color=THEME["muted"]).pack(side="left")
    _label(implicit_heading, textvariable=equation_count_var, color=THEME["muted"], size=9).pack(side="right")
    impl_container = tk.Frame(frame_imp, bg=THEME["surface"])
    impl_container.columnconfigure(0, weight=1)
    impl_container.pack(fill="x")
    add_equation_button = _button(frame_imp, key="add_equation", command=lambda: add_impl_col(""))
    add_equation_button.pack(fill="x", pady=(0, 8))
    add_impl_col("x^2 + y^2 = 9")

    _separator(form, 13)
    _label(form, key="examples_title", size=10, bold=True).pack(anchor="w", pady=(0, 8))
    examples_row = tk.Frame(form, bg=THEME["surface"])
    examples_row.pack(fill="x")
    for index in range(3):
        button = _button(examples_row, command=lambda current=index: _load_example(current),
                          variant="small")
        button.pack(side="left", padx=(0, 5))
        _example_buttons.append(button)
    _separator(form, 13)
    _label(form, key="display_title", size=10, bold=True).pack(anchor="w", pady=(0, 5))
    for variable, key in ((grid_var, "grid_label"), (deg_var, "deg_label")):
        check = ttk.Checkbutton(form, variable=variable, command=lambda: _schedule_redraw(quality="high"))
        B(check, key)
        check.pack(anchor="w")
    tk.Frame(form, bg=THEME["surface"], height=12).pack()
    _bind_form_scroll(form)

    sidebar_footer = tk.Frame(sidebar, bg=THEME["surface"])
    sidebar_footer.grid(row=2, column=0, sticky="ew", padx=21, pady=(9, 20))
    error_label = _label(sidebar_footer, textvariable=error_var, color=THEME["error"],
                          size=9, justify="left", wraplength=292, anchor="w")
    draw_button = _button(sidebar_footer, key="draw_button", command=on_draw, variant="primary")
    draw_button.pack(fill="x", pady=(10, 0))
    _label(sidebar_footer, key="draw_shortcut", size=8, color=THEME["muted"]).pack(pady=(7, 0))

    graph_card = tk.Frame(workspace, bg=THEME["surface"],
                          highlightbackground=THEME["border"], highlightcolor=THEME["border"], highlightthickness=1)
    graph_card.grid(row=0, column=1, sticky="nsew")
    graph_card.rowconfigure(2, weight=1)
    graph_card.columnconfigure(0, weight=1)
    graph_header = tk.Frame(graph_card, bg=THEME["surface"])
    graph_header.grid(row=0, column=0, sticky="ew", padx=22, pady=(20, 13))
    _label(graph_header, key="graph_title", size=17, bold=True).pack(side="left")
    _button(graph_header, key="reset_view", command=_reset_view, variant="quiet").pack(side="right")
    _button(graph_header, text="+", command=lambda: _zoom_button(0.8), variant="quiet", width=2).pack(side="right")
    _button(graph_header, text="−", command=lambda: _zoom_button(1.25), variant="quiet", width=2).pack(side="right")
    plot_context = tk.Frame(graph_card, bg=THEME["surface"])
    plot_context.grid(row=1, column=0, sticky="ew", padx=22, pady=(0, 14))
    equation_dot = _label(plot_context, text="●", color=THEME["accent"], size=8)
    equation_dot.pack(side="left", padx=(0, 7))
    _label(plot_context, textvariable=equation_preview_var, size=10,
            color=THEME["muted"], anchor="w", width=1).pack(side="left", fill="x", expand=True)
    _label(plot_context, textvariable=mode_name_var, size=9, color=THEME["muted"]).pack(side="right", padx=(10, 0))

    canvas = tk.Canvas(graph_card, bg=THEME["plot"], highlightthickness=0, cursor="crosshair")
    canvas.grid(row=2, column=0, sticky="nsew", padx=1)
    canvas.bind("<Configure>", _on_canvas_resize)
    canvas.bind("<MouseWheel>", _on_mousewheel)
    canvas.bind("<Button-4>", _on_mousewheel_linux_up)
    canvas.bind("<Button-5>", _on_mousewheel_linux_down)
    canvas.bind("<ButtonPress-1>", _on_pan_start)
    canvas.bind("<B1-Motion>", _on_pan_move)
    canvas.bind("<ButtonRelease-1>", _on_pan_end)
    canvas.bind("<Motion>", _track_pointer)
    canvas.bind("<Leave>", lambda event: coordinates_var.set("x  —     y  —"))
    chart_footer = tk.Frame(graph_card, bg=THEME["surface"])
    chart_footer.grid(row=3, column=0, sticky="ew", padx=18, pady=13)
    state_dot = _label(chart_footer, text="●", color=THEME["green"], size=7)
    state_dot.pack(side="left", padx=(0, 6))
    _label(chart_footer, textvariable=state_var, color=THEME["muted"], size=9).pack(side="left")
    _label(chart_footer, textvariable=coordinates_var, color=THEME["muted"], size=9,
            font=("Consolas", 10)).pack(side="right")

    footer = tk.Frame(root, bg=THEME["background"])
    footer.pack(fill="x", padx=28, pady=(0, 16))
    hint = _label(footer, text=T("interaction_hint"), size=9, color=THEME["muted"])
    hint.pack(side="left")
    _label(footer, textvariable=range_var, size=9, color=THEME["muted"]).pack(side="right")
    root.bind("<Control-Return>", lambda event: on_draw())
    root.bind("<F1>", lambda event: show_help())
    i18n.on_post_switch(_after_lang_switch)
    _after_lang_switch()
    update_mode_ui()
    root.after(90, on_draw)
    return root


if __name__ == "__main__":
    build_app().mainloop()
