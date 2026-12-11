"""Focused regression checks for the original and refreshed Oxy plotting engines."""
from pathlib import Path
import importlib.util
import math
import unittest
from unittest import mock

APP = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("oxy_refreshed", APP / "main.py")
oxy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oxy)


class Variable:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


class PlotSurface:
    def __init__(self):
        self.items = []

    def delete(self, *args):
        self.items.clear()

    def create_line(self, *coordinates, **style):
        self.items.append(("line", coordinates, style))

    def create_text(self, *coordinates, **style):
        self.items.append(("text", coordinates, style))

    def create_rectangle(self, *coordinates, **style):
        self.items.append(("rectangle", coordinates, style))

    def scale(self, *args):
        pass


class PlotRegression(unittest.TestCase):
    def setUp(self):
        oxy.W, oxy.H = 320, 240
        oxy.xmin, oxy.xmax, oxy.ymin, oxy.ymax = -4.0, 4.0, -3.0, 3.0
        oxy.mode_var = Variable("explicit")
        oxy.deg_var, oxy.grid_var = Variable(False), Variable(True)
        oxy.samples_var = Variable("600")
        oxy.expr_var = Variable("sin(x) + 0.1*x")
        oxy.x_expr_var, oxy.y_expr_var = Variable("3*cos(t)"), Variable("3*sin(t)")
        oxy.tmin_var, oxy.tmax_var = Variable("0"), Variable("2*pi")
        oxy.impl_cols = [{"var": Variable("x^2 + y^2 = 4")}]
        oxy.canvas = PlotSurface()

    def test_explicit_parser_matches_expected_values(self):
        cases = {
            "sin(x) + 0.1*x": lambda x: math.sin(x) + 0.1*x,
            "x^2 - 2": lambda x: x*x - 2,
            "exp(-x^2)": lambda x: math.exp(-x*x),
            "abs(x) + sqrt(abs(x))": lambda x: abs(x) + math.sqrt(abs(x)),
        }
        for expression, expected in cases.items():
            actual, _ = oxy.build_callable(expression)
            for x in (-2, -0.5, 0, 0.75, 2):
                self.assertAlmostEqual(expected(x), actual(x), places=12)

    def test_degree_and_parametric_evaluation(self):
        cases = {
            "sin(t)": lambda t: math.sin(math.radians(t)),
            "cos(t)": lambda t: math.cos(math.radians(t)),
            "atan(t)": lambda t: math.degrees(math.atan(t)),
        }
        for expression, expected in cases.items():
            actual, _ = oxy.build_callable(expression, var_name="t", use_degrees=True)
            for t in (0, 30, 90):
                self.assertAlmostEqual(expected(t), actual(t), places=12)

    def test_implicit_scalar_and_vector_agree(self):
        for expression in ("x^2+y^2=4", "x^2-y^2=1", "sin(x)+cos(y)=0"):
            scalar, _ = oxy.build_callable_2vars(expression)
            vector, _ = oxy.build_callable_2vars_vec(expression)
            for x, y in ((0.2, 0.7), (-1.5, 0.3), (2, -1)):
                self.assertAlmostEqual(scalar(x, y), float(vector(x, y)), places=12)

    def test_expression_validation_still_rejects_code(self):
        for expression in ("__import__('os')", "x.__class__", "[x for x in (1,2)]", "lambda: 1"):
            with self.assertRaises((ValueError, SyntaxError)):
                oxy.build_callable(expression)

    def test_explicit_and_discontinuous_plot_render(self):
        for expression in ("sin(x)", "1/x"):
            oxy.expr_var.set(expression)
            oxy.redraw_current(fit=False)
            curves = [item for item in oxy.canvas.items if item[0] == "line" and
                      item[2].get("fill") == oxy.THEME["accent"]]
            self.assertGreater(len(curves), 100)

    def test_parametric_circle_and_reversed_limits(self):
        oxy.mode_var.set("parametric")
        oxy.tmin_var.set("2*pi")
        oxy.tmax_var.set("0")
        oxy.redraw_current(fit=True)
        curves = [item for item in oxy.canvas.items if item[2].get("fill") == oxy.THEME["purple"]]
        self.assertGreater(len(curves), 100)
        self.assertAlmostEqual((oxy.xmax - oxy.xmin) / oxy.W,
                               (oxy.ymax - oxy.ymin) / oxy.H, places=12)

    def test_implicit_blank_row_keeps_badge_colour(self):
        oxy.mode_var.set("implicit")
        oxy.impl_cols = [{"var": Variable(value)} for value in ("x^2+y^2=4", "", "x-y=0")]
        oxy.redraw_current(fit=False)
        colours = {item[2].get("fill") for item in oxy.canvas.items if item[0] == "rectangle"}
        self.assertEqual(colours, {oxy._COLORS[0], oxy._COLORS[2]})

    def test_constant_and_single_variable_implicit_do_not_crash(self):
        oxy.mode_var.set("implicit")
        for expression in ("1", "0", "x=1", "y=1"):
            oxy.impl_cols = [{"var": Variable(expression)}]
            oxy.redraw_current(fit=False)

    def test_implicit_without_numpy(self):
        oxy.mode_var.set("implicit")
        with mock.patch.object(oxy, "_HAS_NUMPY", False):
            oxy.redraw_current(fit=False)
        self.assertTrue(any(item[0] == "line" and item[2].get("fill") == oxy._COLORS[0]
                            for item in oxy.canvas.items))

    def test_coordinate_round_trip_and_cursor_zoom(self):
        for point in ((0, 0), (1.25, -0.75), (-3.5, 2.8)):
            result = oxy.screen_to_world(*oxy.world_to_screen(*point))
            for before, after in zip(point, result):
                self.assertAlmostEqual(before, after, places=12)
        cursor = (103, 87)
        before = oxy.screen_to_world(*cursor)
        oxy._zoom_preview(*cursor, 0.9)
        after = oxy.screen_to_world(*cursor)
        for a, b in zip(before, after):
            self.assertAlmostEqual(a, b, places=12)

    def test_grid_toggle_and_all_invalid_values(self):
        oxy.grid_var.set(False)
        oxy.redraw_current(fit=False)
        self.assertFalse(any(item[2].get("tags") == "grid" for item in oxy.canvas.items))
        oxy.expr_var.set("sqrt(-1)")
        with self.assertRaisesRegex(ValueError, "Không có điểm"):
            oxy.redraw_current(fit=False)

    def test_scheduled_errors_have_controlled_feedback(self):
        oxy.expr_var.set("sin(")
        with mock.patch.object(oxy, "_set_error") as report, mock.patch.object(oxy, "_update_plot_info"):
            self.assertFalse(oxy._draw_safely())
            self.assertIn("Chưa vẽ được", report.call_args.args[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
