# -*- coding: utf-8 -*-
"""Mode console (sans fenetre) de la simulation Blue Magic V9.4.
Meme moteur, meme simulation, meme absence totale d'effet reel.

Usage : python cli.py            (mode interactif)
        python cli.py --demo     (joue une demo automatique)
"""

import sys
import time

from sim_engine import SimEngine, BANNER, GREEN, AMBER, CYAN

PROMPT = "operateur@bluemagic-sim:~$ "


def colorize(text, color):
    codes = {GREEN: "\033[92m", AMBER: "\033[93m", CYAN: "\033[96m"}
    return f"{codes.get(color, '')}{text}\033[0m"


def run_scene(engine, scene_id):
    script = engine.scene_lines(scene_id)
    if not script:
        return
    start = time.time()
    for offset, line in script:
        delay = offset - (time.time() - start)
        if delay > 0:
            time.sleep(delay)
        print(colorize(line, AMBER))
    print()


def handle(engine, raw):
    lines, special = engine.step(raw)
    if special == "clear":
        return
    for line in lines:
        print(line)
    if special and special[0] == "scene":
        run_scene(engine, special[1])


def main():
    fast = "--fast" in sys.argv
    engine = SimEngine()
    print(colorize(BANNER, GREEN))
    print(colorize("  AVERTISSEMENT : simulation de scenographie. Aucun effet "
                   "reel possible.\n", AMBER))
    if "--demo" in sys.argv:
        for cmd in ["salons", "entrer studio-a", "scan", "noeuds",
                    "connect N01", "ls", "keylog start", "cam view",
                    "crack wifi PLATEAU_5G", "status"]:
            print(colorize(PROMPT + cmd, CYAN))
            handle(engine, cmd)
            print()
        if not fast:
            print(colorize(PROMPT + "run scene 1", CYAN))
            handle(engine, "run scene 1")
        return
    while True:
        try:
            raw = input(colorize(PROMPT, CYAN)).strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[+] Simulation fermee.")
            break
        if raw.lower() in ("exit", "quit", "quitter"):
            print("[+] Simulation fermee.")
            break
        handle(engine, raw)


if __name__ == "__main__":
    main()
