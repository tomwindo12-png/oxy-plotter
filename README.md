# Oxy Plotter

An interactive desktop application for exploring mathematical curves.

**Python · Tkinter · NumPy**

## Features

- **Functions:** plot explicit expressions such as `y = sin(x) + 0.1*x`.
- **Parametric curves:** enter `x(t)`, `y(t)`, and a parameter interval.
- **Implicit equations:** overlay up to eight equations, each with its own colour.
- Interactive mouse-wheel zoom, drag-to-pan, zoom buttons, and view reset.
- Square coordinate scaling, an optional grid, and degree/radian settings.
- Built-in examples and Vietnamese/English interfaces.
- Mathematical expression validation with Python's AST and optional NumPy-based grid evaluation.

## Run

Tested on Windows with Python 3.10 and NumPy 2.2.4. Tkinter must be available in your Python installation.

Download this repository, open a terminal in its folder, and run:

```console
python -m pip install -r requirements.txt
python main.py
```

NumPy accelerates implicit-curve evaluation. The application also has a standard-library fallback when NumPy is unavailable.

## Try these examples

| Mode | Input |
| --- | --- |
| Function | `sin(x) + 0.1*x` |
| Parametric circle | `x(t) = 3*cos(t)`, `y(t) = 3*sin(t)`, `t: 0 .. 2*pi` |
| Implicit circle | `x^2 + y^2 = 9` |
| Heart | `(x^2 + y^2 - 1)^3 - x^2*y^3 = 0` |

Use radians for the trigonometric examples above. Press **Enter** in an expression field to plot, **Ctrl+Enter** to plot from anywhere, and **F1** for help.

## Checks

```console
python -m unittest -v test_oxy
```

The 12 checks cover expression evaluation, degree/radian handling, rejected expression syntax, coordinate conversion, cursor-centred zoom, explicit/parametric/implicit rendering, colour consistency, the NumPy fallback, and controlled input errors. Rendering checks use an in-memory drawing surface and can run without opening the GUI.

## Numerical scope

Implicit curves are approximated on a sampled grid. Detail and rendering time depend on the viewing range and sampling density. Complex expressions or multiple implicit curves can take longer to draw.

## Project notes

Created by **Do Duc Phuong** as an independent mathematical-visualization project. The interface was subsequently refreshed with AI-assisted development.

This repository contains the current single-file application and its focused checks. A downloadable Windows build or video demo may be added separately.
