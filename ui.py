# -*- coding: utf-8 -*-
"""Interface graphique de la console de scenographie Blue Magic V9.4.
Affichage uniquement : aucune capacite reseau, disque ou systeme."""

import queue
import random
import threading
import time
import tkinter as tk
from tkinter import scrolledtext, font as tkfont

from sim_engine import SimEngine, BANNER, MAX_LINES

BG = "#050807"
PANEL = "#0a120e"
GREEN = "#39ff6a"
DIM = "#1d7a3a"
RED = "#ff3b3b"
AMBER = "#ffb347"
CYAN = "#39d7ff"
GREY = "#5a6b60"


class ConsoleUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BLUE MAGIC CONSOLE V9.4  —  SIMULATION (aucun effet réel)")
        self.geometry("1280x800")
        self.configure(bg=BG)
        self.engine = SimEngine()
        self.out_queue = queue.Queue()
        self._build_fonts()
        self._build_layout()
        self._poll_output()
        self._tick_meters()
        self.print_block(BANNER, GREEN)
        self.print_line("")
        self.print_line(
            "  AVERTISSEMENT : ceci est un accessoire de tournage. Toutes les "
            "données, nœuds, sessions et actions sont FICTIVES et restent "
            "dans cette fenêtre.", AMBER)
        self.print_line(
            "  Tapez 'help' pour la liste des commandes simulées.", DIM)
        self.print_line("")

    def _build_fonts(self):
        try:
            self.mono = tkfont.Font(family="Consolas", size=11)
            self.mono_small = tkfont.Font(family="Consolas", size=9)
            self.mono_big = tkfont.Font(family="Consolas", size=12,
                                        weight="bold")
        except tk.TclError:
            self.mono = tkfont.Font(family="Courier", size=11)
            self.mono_small = tkfont.Font(family="Courier", size=9)
            self.mono_big = self.mono

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0)
        self.grid_rowconfigure(1, weight=1)

        banner = tk.Label(
            self, text="BLUE MAGIC V9.4  //  SIMULATION DE SCÉNOGRAPHIE  //  "
                       "AUCUNE ACTION RÉELLE POSSIBLE",
            bg="#121c16", fg=AMBER, font=self.mono_small, pady=4)
        banner.grid(row=0, column=0, columnspan=3, sticky="ew")

        left = tk.Frame(self, bg=PANEL, width=260)
        left.grid(row=1, column=0, sticky="nsw", padx=6, pady=6)
        left.grid_propagate(False)
        tk.Label(left, text="SALONS SIMULÉS", bg=PANEL, fg=CYAN,
                 font=self.mono).pack(anchor="w", padx=8, pady=(8, 2))
        self.room_list = tk.Listbox(left, bg=BG, fg=GREEN, font=self.mono,
                                    height=6, relief="flat",
                                    highlightthickness=1,
                                    highlightbackground=DIM)
        for key, room in [("studio-a", ROOM_LBL_A), ("studio-b", ROOM_LBL_B),
                          ("salon-c", ROOM_LBL_C)]:
            self.room_list.insert(tk.END, f"{key} — {room}")
        self.room_list.pack(fill="x", padx=8)
        self.room_list.bind("<<ListboxSelect>>", self._on_room_click)

        tk.Label(left, text="ÉTAT SESSION", bg=PANEL, fg=CYAN,
                 font=self.mono).pack(anchor="w", padx=8, pady=(14, 2))
        self.session_info = tk.Label(
            left, text="aucune session\n(simulation)", bg=PANEL, fg=GREY,
            font=self.mono_small, justify="left")
        self.session_info.pack(anchor="w", padx=8)

        self.sim_led = tk.Label(left, text="● SIMULATION ACTIVE",
                                bg=PANEL, fg=RED, font=self.mono_small)
        self.sim_led.pack(anchor="w", padx=8, pady=(14, 2))

        center = tk.Frame(self, bg=BG)
        center.grid(row=1, column=1, sticky="nsew", padx=6, pady=6)
        center.grid_rowconfigure(0, weight=1)
        center.grid_columnconfigure(0, weight=1)

        self.terminal = scrolledtext.ScrolledText(
            center, bg=BG, fg=GREEN, insertbackground=GREEN,
            font=self.mono, relief="flat", state="disabled", wrap="word")
        self.terminal.grid(row=0, column=0, sticky="nsew")

        prompt_bar = tk.Frame(center, bg=PANEL)
        prompt_bar.grid(row=1, column=0, sticky="ew")
        tk.Label(prompt_bar, text="operateur@bluemagic-sim:~$", bg=PANEL,
                 fg=GREEN, font=self.mono).pack(side="left", padx=(8, 4),
                                                pady=4)
        self.entry = tk.Entry(prompt_bar, bg=BG, fg=GREEN,
                              insertbackground=GREEN, font=self.mono,
                              relief="flat")
        self.entry.pack(side="left", fill="x", expand=True, padx=4, pady=4)
        self.entry.bind("<Return>", self._on_enter)
        self.entry.focus_set()

        self.history = []
        self.hist_idx = 0
        self.entry.bind("<Up>", self._hist_up)
        self.entry.bind("<Down>", self._hist_down)

        right = tk.Frame(self, bg=PANEL, width=280)
        right.grid(row=1, column=2, sticky="nse", padx=6, pady=6)
        right.grid_propagate(False)

        tk.Label(right, text="TÉLÉMÉTRIE SIMULÉE", bg=PANEL, fg=CYAN,
                 font=self.mono).pack(anchor="w", padx=8, pady=(8, 6))
        self.meters = {}
        for name in ("CPU", "RAM", "RÉSEAU", "GPU"):
            bar = tk.Canvas(right, width=240, height=18, bg=BG,
                            highlightthickness=1, highlightbackground=DIM)
            bar.pack(padx=8, pady=2)
            lbl = tk.Label(right, text=f"{name}   0%", bg=PANEL, fg=GREY,
                           font=self.mono_small)
            lbl.pack(anchor="w", padx=8)
            self.meters[name] = (bar, lbl)

        tk.Label(right, text="JOURNAL D'ÉVÉNEMENTS", bg=PANEL, fg=CYAN,
                 font=self.mono).pack(anchor="w", padx=8, pady=(14, 4))
        self.logbox = tk.Text(right, bg=BG, fg=DIM, font=self.mono_small,
                              height=14, width=34, relief="flat",
                              state="disabled")
        self.logbox.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        status = tk.Label(
            self,
            text=" MODE : SIMULATION LOCALE  |  Réseau : DÉSACTIVÉ PAR "
                 "CONCEPTION  |  Fichiers réels : AUCUN ACCÈS  |  "
                 "Usage : accessoire de tournage ",
            bg="#121c16", fg=AMBER, font=self.mono_small, anchor="w")
        status.grid(row=2, column=0, columnspan=3, sticky="ew")

    def print_line(self, text="", color=GREEN):
        self.terminal.configure(state="normal")
        self.terminal.tag_configure(color, foreground=color)
        self.terminal.insert(tk.END, text + "\n", color)
        if int(self.terminal.index("end-1c").split(".")[0]) > MAX_LINES:
            self.terminal.delete("1.0", "2.0")
        self.terminal.see(tk.END)
        self.terminal.configure(state="disabled")

    def print_block(self, text, color=GREEN):
        for line in text.splitlines():
            self.print_line(line, color)

    def _on_room_click(self, _event):
        sel = self.room_list.curselection()
        if not sel:
            return
        key = self.room_list.get(sel[0]).split(" — ")[0]
        self.entry.delete(0, tk.END)
        self.entry.insert(0, f"entrer {key}")
        self._on_enter(None)

    def _on_enter(self, _event):
        raw = self.entry.get().strip()
        self.entry.delete(0, tk.END)
        if not raw:
            return "break"
        self.history.append(raw)
        self.hist_idx = len(self.history)
        self.print_line(f"operateur@bluemagic-sim:~$ {raw}", CYAN)
        threading.Thread(target=self._process, args=(raw,),
                         daemon=True).start()
        return "break"

    def _hist_up(self, _event):
        if self.history and self.hist_idx > 0:
            self.hist_idx -= 1
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.history[self.hist_idx])
        return "break"

    def _hist_down(self, _event):
        if self.hist_idx < len(self.history):
            self.hist_idx += 1
            self.entry.delete(0, tk.END)
            if self.hist_idx < len(self.history):
                self.entry.insert(0, self.history[self.hist_idx])
        return "break"

    def _process(self, raw):
        lines, special = self.engine.step(raw)
        if special == "clear":
            self.out_queue.put(("clear", None))
            return
        for line in lines:
            self.out_queue.put(("line", line))
        if special and special[0] == "scene":
            self._play_scene(special[1])

    def _play_scene(self, scene_id):
        script = self.engine.scene_lines(scene_id)
        if not script:
            return
        start = time.time()
        for offset, line in script:
            delay = offset - (time.time() - start)
            if delay > 0:
                time.sleep(delay)
            self.out_queue.put(("scene", line))
        self.out_queue.put(("scene-done", scene_id))

    def _poll_output(self):
        try:
            while True:
                kind, payload = self.out_queue.get_nowait()
                if kind == "line":
                    self.print_line(payload)
                elif kind == "clear":
                    self.terminal.configure(state="normal")
                    self.terminal.delete("1.0", tk.END)
                    self.terminal.configure(state="disabled")
                elif kind == "scene":
                    self.print_line(payload, AMBER)
                elif kind == "scene-done":
                    self._log(f"séquence {payload} terminée (simulée)")
        except queue.Empty:
            pass
        if self.engine.keylog_on and self.engine.session:
            if random.random() < 0.35:
                self.print_line(self.engine.keylog_line(), DIM)
        self.after(120, self._poll_output)

    def _tick_meters(self):
        for name, (bar, lbl) in self.meters.items():
            pct = random.randint(12, 96)
            w = int(240 * pct / 100)
            bar.delete("all")
            color = GREEN if pct < 70 else (AMBER if pct < 88 else RED)
            bar.create_rectangle(0, 0, w, 18, fill=color, width=0)
            lbl.configure(text=f"{name}   {pct}%")
        if random.random() < 0.2:
            events = [
                "scan ARP simulé (fictif)",
                "paquet forgé affiché (fictif)",
                "session simulée rafraîchie",
                "télémétrie fictive mise à jour",
                "aucun effet réel détecté",
            ]
            self._log(random.choice(events))
        self.after(900, self._tick_meters)

    def _log(self, text):
        stamp = time.strftime("%H:%M:%S")
        self.logbox.configure(state="normal")
        self.logbox.insert(tk.END, f"[{stamp}] {text}\n")
        self.logbox.see(tk.END)
        self.logbox.configure(state="disabled")


ROOM_LBL_A = "PLATEAU"
ROOM_LBL_B = "RÉGIE"
ROOM_LBL_C = "DAKOTA / SC.12"


def main():
    app = ConsoleUI()
    app.mainloop()


if __name__ == "__main__":
    main()
