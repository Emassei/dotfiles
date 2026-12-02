#!/usr/bin/env python3
"""Pop up a drawing canvas, block until the user hits Send, print the PNG path.

Usage: sketch.py [-o out.png] [--width W --height H]
Stdout: absolute path of the saved PNG (nothing else). Exit 1 on cancel/close.
Black canvas, white pen. Window is centered. Needs python tkinter (pacman: tk) and Pillow. X11 class is "Sketch" (for WM float rules).
"""
import argparse, math, os, sys, tempfile
import tkinter as tk
from tkinter import colorchooser, simpledialog
from PIL import Image, ImageDraw, ImageFont

BG = "#000000"
FG = "#ffffff"
TOOLS = ["pen", "line", "rect", "ellipse", "arrow", "text", "eraser"]

def font(size):
    for p in ("/usr/share/fonts/TTF/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)

def arrow_head(x0, y0, x1, y1, w):
    t, h = math.atan2(y1 - y0, x1 - x0), 10 + w * 2
    return [(x1 - h * math.cos(t - .4), y1 - h * math.sin(t - .4)), (x1, y1),
            (x1 - h * math.cos(t + .4), y1 - h * math.sin(t + .4))]

class App:
    def __init__(self, W, H):
        self.root = r = tk.Tk(className="Sketch")
        r.title("sketch")
        W, H = min(W, r.winfo_screenwidth() - 80), min(H, r.winfo_screenheight() - 80)
        r.geometry(f"{W}x{H}+{(r.winfo_screenwidth() - W) // 2}+{(r.winfo_screenheight() - H) // 2}")
        self.result = None
        self.tool, self.color, self.shapes, self.cur = "pen", FG, [], None
        bar = tk.Frame(r); bar.pack(fill="x")
        self.tb = {}
        for t in TOOLS:
            b = tk.Button(bar, text=t.capitalize(), command=lambda t=t: self.set_tool(t))
            b.pack(side="left"); self.tb[t] = b
        self.swatch = tk.Button(bar, text="Color", bg=self.color, fg="black", command=self.pick)
        self.swatch.pack(side="left", padx=6)
        self.w = tk.Scale(bar, from_=1, to=30, orient="horizontal", length=100); self.w.set(3)
        self.w.pack(side="left")
        tk.Button(bar, text="Undo", command=self.undo).pack(side="left")
        tk.Button(bar, text="Clear", command=self.clear).pack(side="left")
        tk.Button(bar, text="Cancel", command=r.destroy).pack(side="right")
        tk.Button(bar, text="Send", bg="#2a7", fg="white", command=self.send).pack(side="right")
        self.c = tk.Canvas(r, bg=BG, highlightthickness=0, cursor="crosshair", insertbackground=FG)
        self.c.pack(fill="both", expand=True)
        self.c.bind("<ButtonPress-1>", self.press)
        self.c.bind("<B1-Motion>", self.drag)
        self.c.bind("<ButtonRelease-1>", self.release)
        r.bind("<Control-z>", lambda e: self.undo())
        r.bind("<Control-Return>", lambda e: self.send())
        r.bind("<Escape>", lambda e: r.destroy())
        self.set_tool("pen")

    def set_tool(self, t):
        self.tool = t
        for k, b in self.tb.items():
            b.config(relief="sunken" if k == t else "raised")

    def pick(self):
        c = colorchooser.askcolor(self.color)[1]
        if c: self.color = c; self.swatch.config(bg=c, fg="white" if sum(int(c[i:i+2], 16) for i in (1, 3, 5)) < 384 else "black")

    def col(self): return BG if self.tool == "eraser" else self.color
    def wid(self): return self.w.get() * (4 if self.tool == "eraser" else 1)

    def press(self, e):
        if self.tool == "text":
            s = simpledialog.askstring("Text", "Text:", parent=self.root)
            if s:
                self.shapes.append(dict(k="text", p=[(e.x, e.y)], s=s, c=self.color, w=self.w.get()))
                self.redraw()
            return
        self.cur = dict(k=self.tool, p=[(e.x, e.y)], c=self.col(), w=self.wid())
        self.shapes.append(self.cur); self.redraw()

    def drag(self, e):
        if not self.cur: return
        if self.cur["k"] in ("pen", "eraser"): self.cur["p"].append((e.x, e.y))
        else: self.cur["p"] = [self.cur["p"][0], (e.x, e.y)]
        self.redraw()

    def release(self, e): self.cur = None

    def undo(self):
        if self.shapes: self.shapes.pop(); self.redraw()

    def clear(self): self.shapes.clear(); self.redraw()

    def redraw(self):
        self.c.delete("all")
        for s in self.shapes:
            k, p, c, w = s["k"], s["p"], s["c"], s["w"]
            if k == "text":
                self.c.create_text(*p[0], text=s["s"], fill=c, anchor="nw", font=("DejaVu Sans", -(12 + w * 3)))
            elif k in ("pen", "eraser"):
                q = p * 2 if len(p) == 1 else p
                self.c.create_line(*[v for pt in q for v in pt], fill=c, width=w, capstyle="round", joinstyle="round", smooth=False)
            elif len(p) == 2:
                (x0, y0), (x1, y1) = p
                if k == "rect": self.c.create_rectangle(x0, y0, x1, y1, outline=c, width=w)
                elif k == "ellipse": self.c.create_oval(x0, y0, x1, y1, outline=c, width=w)
                else:
                    self.c.create_line(x0, y0, x1, y1, fill=c, width=w, capstyle="round")
                    if k == "arrow":
                        self.c.create_line(*[v for pt in arrow_head(x0, y0, x1, y1, w) for v in pt], fill=c, width=w, capstyle="round", joinstyle="round")

    def render(self):
        W, H, S = self.c.winfo_width(), self.c.winfo_height(), 2  # 2x supersample
        im = Image.new("RGB", (W * S, H * S), BG); d = ImageDraw.Draw(im)
        sc = lambda pts: [(x * S, y * S) for x, y in pts]
        for s in self.shapes:
            k, p, c, w = s["k"], sc(s["p"]), s["c"], s["w"] * S
            if k == "text": d.text(p[0], s["s"], fill=c, font=font((12 + s["w"] * 3) * S))
            elif k in ("pen", "eraser"):
                if len(p) > 1: d.line(p, fill=c, width=w, joint="curve")
                r = w / 2
                for x, y in (p[0], p[-1]) if len(p) > 1 else p: d.ellipse([x - r, y - r, x + r, y + r], fill=c)
            elif len(p) == 2:
                (x0, y0), (x1, y1) = p
                if k == "rect": d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], outline=c, width=w)
                elif k == "ellipse": d.ellipse([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], outline=c, width=w)
                else:
                    d.line(p, fill=c, width=w)
                    if k == "arrow": d.line(arrow_head(x0, y0, x1, y1, w / S), fill=c, width=w, joint="curve")
        return im.resize((W, H), Image.LANCZOS)

    def send(self):
        self.result = self.render(); self.root.destroy()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out")
    ap.add_argument("--width", type=int, default=1100)
    ap.add_argument("--height", type=int, default=800)
    a = ap.parse_args()
    app = App(a.width, a.height)
    app.root.mainloop()
    if app.result is None:
        print("cancelled", file=sys.stderr); sys.exit(1)
    out = os.path.abspath(a.out or tempfile.mkstemp(prefix="sketch-", suffix=".png")[1])
    app.result.save(out)
    print(out)

if __name__ == "__main__":
    main()
