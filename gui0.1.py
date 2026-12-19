"""Run:  python gui.py   (best_model.joblib must be in the same folder)"""
import os
import tkinter as tk
import joblib
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
saved = joblib.load(os.path.join(HERE, "best_model.joblib"))
model, features = saved["model"], saved["features"]

BG, CARD, INK, MUTED = "#e9f0f0", "#ffffff", "#12343b", "#5d7579"
TEAL, TEAL_DARK, LINE = "#0f6e73", "#0a4f55", "#c9d8d9"
GREEN, GREEN_BG, RED, RED_BG = "#1d7a4c", "#e2f4ea", "#b3263a", "#fbe6e9"
FONT = "Helvetica"

FIELDS = {"Age": ("Age", "years"), "AST": ("AST", "U/L"), "BIL": ("Bilirubin", "µmol/L"),
"CHE": ("Cholinesterase", "kU/L"), "CREA": ("Creatinine", "µmol/L"), "GGT": ("GGT", "U/L")}
DONOR = dict(Age=45, AST=26, BIL=7, CHE=8.3, CREA=77, GGT=23)
PATIENT = dict(Age=42, AST=263.1, BIL=40, CHE=3.61, CREA=49.6, GGT=61)


def button(parent, text, command, bg, fg, hover, **kw):
    """A flat button made from a Label, so colours also work on macOS."""
    b = tk.Label(parent, text=text, bg=bg, fg=fg, cursor="hand2", takefocus=True,
                 highlightthickness=2, highlightbackground=bg, highlightcolor=INK, **kw)
    for event in ("<Button-1>", "<Return>", "<space>"):
        b.bind(event, lambda e: (command(), "break")[1])
    b.bind("<Enter>", lambda e: b.config(bg=hover))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b


root = tk.Tk()
root.title("Hepatitis C Screening")
root.configure(bg=BG)
root.resizable(False, False)

header = tk.Frame(root, bg=TEAL_DARK, padx=24, pady=16)
header.pack(fill="x")
tk.Label(header, text="Hepatitis C Screening", font=(FONT, 22, "bold"), bg=TEAL_DARK, fg="white").pack(anchor="w")
tk.Label(header, text=f"Six blood test values, checked by a {saved['name']} model",
        font=(FONT, 11), bg=TEAL_DARK, fg="#bfe0e0").pack(anchor="w")

body = tk.Frame(root, bg=BG, padx=20, pady=20)
body.pack()
form = tk.Frame(body, bg=CARD, padx=20, pady=16)
form.grid(row=0, column=0, sticky="ns")
panel = tk.Frame(body, bg=CARD, padx=20, pady=16)
panel.grid(row=0, column=1, sticky="ns", padx=(16, 0))

entries = {}
for row, name in enumerate(features):
    label, unit = FIELDS[name]
    tk.Label(form, text=label, font=(FONT, 12), bg=CARD, fg=INK).grid(row=row, column=0, sticky="w", pady=6)
    entry = tk.Entry(form, width=9, font=(FONT, 13), justify="right", bg="#f5f9f9", fg=INK,
                    insertbackground=INK, relief="flat", highlightthickness=2,
                    highlightbackground=LINE, highlightcolor=TEAL)
    entry.grid(row=row, column=1, padx=(20, 8), ipady=4)
    tk.Label(form, text=unit, font=(FONT, 10), bg=CARD, fg=MUTED).grid(row=row, column=2, sticky="w")
    entries[name] = entry

canvas = tk.Canvas(panel, width=280, height=355, bg=CARD, highlightthickness=0)
canvas.pack()


def draw(title, note, colour, tint, score=None):
    canvas.delete("all")
    canvas.create_rectangle(0, 0, 280, 355, fill=tint, outline="")
    canvas.create_oval(85, 45, 195, 155, outline=LINE, width=10)
    if score is not None:
        extent = -max(1, min(359.9, 360 * score))
        canvas.create_arc(85, 45, 195, 155, start=90, extent=extent, style="arc", outline=colour, width=10)
    centre = "?" if score is None else f"{score:.0%}"
    canvas.create_text(140, 100, text=centre, font=(FONT, 18, "bold"), fill=colour)
    canvas.create_text(140, 180, text="model score for follow-up", font=(FONT, 9), fill=MUTED)
    canvas.create_text(140, 235, text=title, font=(FONT, 17, "bold"), fill=colour)
    canvas.create_text(140, 285, text=note, font=(FONT, 10), fill=INK, width=240, justify="center")


def waiting(*_):
    draw("Ready to check", "Enter the six values, then press Predict.", TEAL, "#f5f9f9")


def fill(values):
    for name, entry in entries.items():
        entry.delete(0, "end")
        entry.insert(0, f"{values[name]:g}")
    waiting()


def clear():
    for entry in entries.values():
        entry.delete(0, "end")
    waiting()
    entries[features[0]].focus_set()


def predict(*_):
    values, bad = {}, []
    for name, entry in entries.items():
        try:
            value = float(entry.get())
            if not 0 <= value < float("inf"):
                raise ValueError
            values[name] = value
            entry.config(highlightbackground=LINE)
        except ValueError:
            bad.append(FIELDS[name][0])
            entry.config(highlightbackground=RED)
    if bad:
        draw("Check your input", "Enter a number of 0 or more for: " + ", ".join(bad), RED, RED_BG)
        return
    X = pd.DataFrame([values], columns=features)
    score = model.predict_proba(X)[0][1]
    if model.predict(X)[0] == 1:
        draw("Needs follow-up", "Predicted class: needs follow-up. Further testing is advised.", RED, RED_BG, score)
    else:
        draw("Blood donor", "Predicted class: blood donor. This does not rule out disease.", GREEN, GREEN_BG, score)


for entry in entries.values():
    entry.bind("<Return>", predict)
    entry.bind("<Key>", lambda e: None if e.keysym in ("Return", "Tab") else waiting())

button(form, "Predict", predict, TEAL, "white", TEAL_DARK, font=(FONT, 13, "bold"), pady=8).grid(
    row=len(features), columnspan=3, sticky="ew", pady=(14, 8))
extras = tk.Frame(form, bg=CARD)
extras.grid(row=len(features) + 1, columnspan=3, sticky="ew")
for i, (text, action) in enumerate([("Donor example", lambda: fill(DONOR)),
                                    ("Patient example", lambda: fill(PATIENT)), ("Clear", clear)]):
    button(extras, text, action, BG, INK, LINE, font=(FONT, 10), padx=8, pady=4).grid(row=0, column=i, sticky="ew", padx=2)
    extras.columnconfigure(i, weight=1)

tk.Label(root, text="Student project. Not a medical diagnosis.", font=(FONT, 9), bg=BG, fg=MUTED).pack(pady=(0, 12))
fill(DONOR)
root.mainloop()
