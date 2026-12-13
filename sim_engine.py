# -*- coding: utf-8 -*-
"""
BLUE MAGIC CONSOLE V9.4 — SIMULATION DE SCENOGRAPHIE
=====================================================
Application a but exclusivement cinematographique (accessoire de tournage).

CE QUE CETTE APPLICATION FAIT :
  - Affiche une interface de "piratage" credibile a l'ecran (terminal, salons,
    noeuds, telemetry, sequences scriptees) pour etre filme par une camera.

CE QU'ELLE NE FAIT JAMAIS :
  - Aucune connexion reseau (aucun import de socket / requests / urllib).
  - Aucune lecture, ecriture ou suppression de fichiers reels.
  - Aucun acces aux peripheriques, processus, webcam ou micro reels.
  - Aucune execution de commandes sur le systeme d'exploitation hote.
  - Aucune persistance, aucun demarrage automatique, aucune furtivite.

Toutes les donnees affichees (noeuds, IP, fichiers, sessions, mots de passe)
sont generees aleatoirement a l'interieur de l'application et n'existent
nulle part ailleurs.
"""

import random
import string
import threading
import time
import queue

MAX_LINES = 800

GREEN = "#39ff6a"
AMBER = "#ffb347"
CYAN = "#39d7ff"

ROOMS = {
    "studio-a": {
        "label": "SALON STUDIO-A [PLATEAU]",
        "net": "10.42.7.0/24",
        "nodes": 4,
    },
    "studio-b": {
        "label": "SALON STUDIO-B [REGIE]",
        "net": "10.42.8.0/24",
        "nodes": 3,
    },
    "salon-c": {
        "label": "SALON C [DAKOTA - SCENE 12]",
        "net": "172.16.99.0/24",
        "nodes": 5,
    },
}

OS_POOL = [
    "Windows 11 Pro 23H2",
    "Windows 10 LTSC",
    "Ubuntu Server 22.04",
    "macOS Sonoma 14.3",
    "Debian 12 (headless)",
]

HOSTNAMES = [
    "CINE-SRV-01", "CINE-EDIT-02", "CINE-CAM-CTRL",
    "DALLE-VFX", "REGIE-SWITCH", "PROJ-MASTER",
    "STUDIO-NAS", "DAKOTA-LAPTOP", "LIGHT-DESK",
]

FILE_TREE = {
    "C:/Users/dakota/Documents": [
        "scene_12_shooting_schedule.pdf",
        "call_sheet_v4.pdf",
        "storyboard_raw/",
        "props_inventory.xlsx",
        "fake_vault_notes.txt",
    ],
    "/srv/production": [
        "dailies/",
        "budget_tracking.csv",
        "schedule_master.json",
        "clearance_forms.pdf",
    ],
    "/var/tmp/.cache": [
        ".session_lock",
        "payload.cfg",
        "shadow_copy.log",
        "exfil_queue.dat",
    ],
}

PASSWORD_POOL = [
    "Tr0mb3-L0ttE-1987!",
    "Pl@teau#Scene12$",
    "D4kot4_M1rr0r__",
    "L0ngJ3uD1Wh1skey!",
    "C1n3Sc0p3_44x!",
]

WIFI_POOL = [
    ("PLATEAU_5G", "WPA3", 92),
    ("REGIE_PRIVATE", "WPA2", 78),
    ("CAMERA_LINK_A", "WPA2", 64),
    ("GUEST_CREW", "OPEN", 41),
    ("NEIGHBOR_HOME", "WPA2", 27),
]

HASH_POOL = [
    "aad3b435b51404ee:31d6cfe0d16ae931",
    "f0e4c2f76c58916e:9c8f6b3d21aa77e0",
    "c0ffee00d15ea5e5:b4dc0ffee0ddfee1",
]

SCENES = {
    "1": [
        (0.0, "[*] Initialisation de la sequence SCENE-12 / TAKE 03..."),
        (0.6, "[+] Handshake intercepte sur PLATEAU_5G (simulation)"),
        (1.4, "[+] Charge utile generee en memoire : 0 octet reel utilise"),
        (2.3, "[>] Perforation du pare-feu simule... contour 1/3"),
        (3.1, "[>] Perforation du pare-feu simule... contour 2/3"),
        (3.9, "[>] Perforation du pare-feu simule... contour 3/3"),
        (5.0, "[!] ACCES OBTENU SUR CINE-SRV-01 (environnement simule)"),
        (5.8, "[+] Extraction des plans de la scene 12 : 4.2 Go (fictifs)"),
        (7.0, "[OK] Sequence terminee. Aucune action reelle effectuee."),
    ],
    "2": [
        (0.0, "[*] Sequence DAHDI / CASCADE..."),
        (0.5, "[+] Rebond 1 : DALLE-VFX -> PROJ-MASTER (simule)"),
        (1.2, "[+] Rebond 2 : PROJ-MASTER -> STUDIO-NAS (simule)"),
        (2.0, "[+] Escalade de privileges simulee : utilisateur -> SYSTEM"),
        (3.0, "[>] Chiffrement des journaux simules..."),
        (4.2, "[!] PIVOT ETABLI - acces persistant SIMULE sur 3 noeuds"),
        (5.5, "[OK] Cascade terminee. Tout ceci n'a jamais quitte l'ecran."),
    ],
    "3": [
        (0.0, "[*] Sequence NUIDE DU RESEAU (simulation)..."),
        (0.8, "[+] 5 SSID detectes dans la zone (fictifs)"),
        (1.6, "[>] Ciblage : PLATEAU_5G"),
        (2.6, "[>] Capture de poignees de main simulees : 3/4"),
        (3.8, "[>] Capture de poignees de main simulees : 4/4"),
        (5.0, "[>] Cassage dictionnaire : 14 336 combinaisons/s (fictif)"),
        (6.4, "[!] CLE TROUVEE : 'Tr0mb3-L0ttE-1987!' (chaine aleatoire)"),
        (7.5, "[OK] Fin de sequence. Aucun reseau reel n'a ete touche."),
    ],
}

BANNER = r"""
  ____  _              __        ___
 | __ )| | ___ _ __ ___\ \      / (_)_ __ ___
 |  _ \| |/ _ \ '__/ __|\ \ /\ / /| | '_ ` _ \
 | |_) | |  __/ | | (__  \ V  V / | | | | | | |
 |____/|_|\___|_|  \___|  \_/\_/  |_|_| |_| |_|
        V9.4  --  CONSOLE DE SCENOGRAPHIE
      *** MODE SIMULATION : AUCUN EFFET REEL ***
"""


def fake_ip(net):
    base = net.rsplit(".", 1)[0]
    return f"{base}.{random.randint(2, 254)}"


def fake_mac():
    parts = [random.choice("0123456789ABCDEF") + random.choice("0123456789ABCDEF")
             for _ in range(6)]
    return ":".join(parts)


class SimEngine:
    """Moteur de simulation, entierement autonome, sans aucun effet de bord."""

    def __init__(self):
        self.current_room = None
        self.session = None
        self.sessions = {}
        self.keylog_on = False
        self.scanned = False
        self.nodes = {}
        self._init_nodes()

    def _init_nodes(self):
        idx = 1
        for room_key, room in ROOMS.items():
            for _ in range(room["nodes"]):
                hostname = random.choice(
                    [h for h in HOSTNAMES if h not in
                     [n["hostname"] for n in self.nodes.values()]]
                ) if any(h not in [n["hostname"] for n in self.nodes.values()]
                         for h in HOSTNAMES) else f"NODE-{idx:02d}"
                nid = f"N{idx:02d}"
                self.nodes[nid] = {
                    "id": nid,
                    "hostname": hostname,
                    "ip": fake_ip(room["net"]),
                    "mac": fake_mac(),
                    "os": random.choice(OS_POOL),
                    "room": room_key,
                    "online": random.random() > 0.15,
                }
                idx += 1

    def out(self, line):
        return [line]

    def cmd_help(self):
        return [
            "COMMANDES DISPONIBLES (simulation locale uniquement) :",
            "",
            "  salons                  Lister les salons simules",
            "  entrer <salon>          Entrer dans un salon",
            "  scan                    Scanner le reseau simule du salon",
            "  noeuds                  Lister les noeuds simules",
            "  connect <id|ip>         Ouvrir une session simulee",
            "  sessions                Lister les sessions simulees",
            "  ls                      Lister les fichiers simules",
            "  cat <fichier>           Lire un fichier simule",
            "  download <fichier>      Simuler un telechargement",
            "  keylog start|stop       Simuler un enregistreur de frappe",
            "  cam list|view           Simuler un flux camera",
            "  wifi                    Simuler une decouverte Wi-Fi",
            "  crack wifi|hash <x>     Simuler un cassage",
            "  exfiltrate <cible>      Simuler une exfiltration",
            "  run scene <1|2|3>       Jouer une sequence cinematique scriptee",
            "  status                  Etat de la simulation",
            "  whoami                  Identite simulee de l'operateur",
            "  clear                   Effacer l'ecran",
            "  about                   A propos / avertissement",
            "",
            "  Toutes les sorties sont fictives. Rien n'est execute sur le PC.",
        ]

    def cmd_rooms(self):
        lines = ["SALONS SIMULES :", ""]
        for key, room in ROOMS.items():
            marker = " *" if key == self.current_room else "  "
            lines.append(f"{marker} {key:<10} {room['label']:<35} {room['net']}")
        lines.append("")
        lines.append("Utilisez : entrer <nom_du_salon>")
        return lines

    def cmd_enter(self, arg):
        if not arg:
            return ["[!] Usage : entrer <salon>"]
        if arg not in ROOMS:
            return [f"[!] Salon inconnu : {arg} (salons : {', '.join(ROOMS)})"]
        self.current_room = arg
        room = ROOMS[arg]
        return [
            f"[+] Entree dans {room['label']}",
            f"    Plage reseau simulee : {room['net']}",
            f"    Noeuds en attente de scan : {room['nodes']}",
            "    Lancez 'scan' pour decouvrir les noeuds simules.",
        ]

    def cmd_scan(self):
        if not self.current_room:
            return ["[!] Aucun salon actif. Utilisez 'salons' puis 'entrer <salon>'."]
        room = ROOMS[self.current_room]
        return [
            f"[*] Scan ARP simule sur {room['net']} ...",
            "[+] 100% - paquets ARP injectes : 256 (fictifs)",
            "[+] Reponses analysees : %d (fictives)" % room["nodes"],
            "[!] Noeuds prets. Tapez 'noeuds' pour la liste.",
        ]

    def _room_nodes(self):
        return [n for n in self.nodes.values() if n["room"] == self.current_room]

    def cmd_nodes(self):
        if not self.current_room:
            return ["[!] Aucun salon actif."]
        nodes = self._room_nodes()
        if not nodes:
            return ["[!] Aucun noeud. Lancez 'scan' d'abord."]
        lines = [f"NOEUDS SIMULES DE {ROOMS[self.current_room]['label']} :", ""]
        lines.append(f"  {'ID':<4} {'IP':<16} {'HOTE':<16} {'OS':<24} {'ETAT'}")
        for n in nodes:
            state = "EN LIGNE" if n["online"] else "HORS LIGNE"
            lines.append(f"  {n['id']:<4} {n['ip']:<16} {n['hostname']:<16} "
                         f"{n['os']:<24} {state}")
        lines.append("")
        lines.append("connect <id|ip> pour ouvrir une session simulee.")
        return lines

    def cmd_connect(self, arg):
        if not arg:
            return ["[!] Usage : connect <id|ip>"]
        if not self.current_room:
            return ["[!] Aucun salon actif."]
        target = None
        for n in self._room_nodes():
            if n["id"] == arg or n["ip"] == arg:
                target = n
                break
        if target is None:
            return [f"[!] Noeud introuvable dans ce salon : {arg}"]
        if not target["online"]:
            return [f"[!] {target['hostname']} est hors ligne (simulation)."]
        self.session = target["id"]
        self.sessions[target["id"]] = {
            "ip": target["ip"],
            "started": time.strftime("%H:%M:%S"),
            "keylog": False,
        }
        return [
            f"[*] Connexion simulee vers {target['ip']} ...",
            "[+] Banner grabbing (fictif) ... OK",
            f"[+] Session SIMULEE etablie : {target['hostname']} "
            f"({target['os']})",
            f"    MAC : {target['mac']}",
            "    Vous pouvez maintenant utiliser : ls, cat, download,",
            "    keylog, cam, exfiltrate (toutes simulees).",
        ]

    def _require_session(self):
        if not self.session:
            return ["[!] Aucune session active. Utilisez 'connect <id|ip>'."]
        return None

    def cmd_ls(self):
        guard = self._require_session()
        if guard:
            return guard
        path = random.choice(list(FILE_TREE))
        lines = [f"REPERTOIRE SIMULE : {path}", ""]
        for item in FILE_TREE[path]:
            size = random.randint(2, 99000)
            kind = "DIR " if item.endswith("/") else "FILE"
            lines.append(f"  {kind} {size:>8} o   {item}")
        return lines

    def cmd_cat(self, arg):
        guard = self._require_session()
        if guard:
            return guard
        if not arg:
            return ["[!] Usage : cat <fichier>"]
        blob = "\n".join(
            "".join(random.choice(string.printable[:62]) for _ in range(64))
            for _ in range(4)
        )
        return [
            f"--- CONTENU SIMULE DE {arg} ---",
            blob,
            f"--- FIN ({random.randint(1, 400)} lignes fictives au total) ---",
        ]

    def cmd_download(self, arg):
        guard = self._require_session()
        if guard:
            return guard
        if not arg:
            return ["[!] Usage : download <fichier>"]
        size = random.uniform(1.2, 860.0)
        return [
            f"[*] Telechargement SIMULE : {arg}",
            f"    Taille fictive : {size:.1f} Mo",
            "[####################] 100%  -  terminee en "
            f"{random.uniform(0.8, 12.0):.1f}s (rien n'a ete ecrit sur disque)",
        ]

    def cmd_keylog(self, arg):
        guard = self._require_session()
        if guard:
            return guard
        if arg == "start":
            self.keylog_on = True
            self.sessions[self.session]["keylog"] = True
            return [
                "[+] Enregistreur de frappe SIMULE active.",
                "    (Aucune touche reelle n'est capturee : l'application",
                "     ne lit jamais le clavier systeme.)",
            ]
        if arg == "stop":
            self.keylog_on = False
            if self.session in self.sessions:
                self.sessions[self.session]["keylog"] = False
            return ["[+] Enregistreur de frappe SIMULE arrete."]
        return ["[!] Usage : keylog start|stop"]

    def keylog_line(self):
        chunk = "".join(random.choice(string.ascii_letters + string.digits)
                        for _ in range(random.randint(12, 42)))
        return f"[KEYLOG-SIM] {self.nodes[self.session]['hostname']}: {chunk}"

    def cmd_cam(self, arg):
        guard = self._require_session()
        if guard:
            return guard
        if arg == "list":
            return [
                "CAMERAS SIMULEES :",
                "  CAM-01  Dalle principale     [FLUX SIMULE]",
                "  CAM-02  Coulisses            [FLUX SIMULE]",
                "  CAM-03  Regie                [FLUX SIMULE]",
                "  'cam view <n>' pour afficher un flux fictif.",
            ]
        if arg == "view":
            frame = []
            for _ in range(10):
                frame.append("".join(
                    random.choice(" .:-=+*#%@") for _ in range(58)))
            return ["FLUX CAMERA SIMULE (CAM-01) - image fixe :"] + frame
        return ["[!] Usage : cam list|view"]

    def cmd_wifi(self):
        lines = ["RESEAUX WI-FI SIMULES DETECTES :", ""]
        lines.append(f"  {'SSID':<18} {'SECURITE':<10} {'SIGNAL'}")
        for ssid, sec, sig in WIFI_POOL:
            lines.append(f"  {ssid:<18} {sec:<10} {'#' * (sig // 10)} {sig}%")
        lines.append("")
        lines.append("crack wifi <ssid> pour simuler un cassage.")
        return lines

    def cmd_crack(self, args):
        if not args:
            return ["[!] Usage : crack wifi <ssid> | crack hash <empreinte>"]
        mode = args[0]
        target = " ".join(args[1:]) if len(args) > 1 else ""
        if mode == "wifi":
            pw = random.choice(PASSWORD_POOL)
            return [
                f"[*] Cassage SIMULE de '{target or 'PLATEAU_5G'}' ...",
                "[>] Dictionnaire : 14 336 cles/s (valeur fictive)",
                "[>] Progression : 48% ... 79% ... 100%",
                f"[!] CLE SIMULEE TROUVEE : {pw}",
                "    (chaine aleatoire, aucun reseau reel vise)",
            ]
        if mode == "hash":
            return [
                f"[*] Cassage SIMULE de l'empreinte '{target or random.choice(HASH_POOL)}' ...",
                "[>] Mode : dictionnaire + regles (fictif)",
                f"[!] MOT DE PASSE SIMULE : {random.choice(PASSWORD_POOL)}",
            ]
        return [f"[!] Mode inconnu : {mode}"]

    def cmd_exfiltrate(self, arg):
        guard = self._require_session()
        if guard:
            return guard
        total = random.uniform(2.0, 96.0)
        return [
            f"[*] Exfiltration SIMULEE depuis {self.nodes[self.session]['hostname']}",
            f"    Cible fictive : {arg or 'dalle-vfx'}  -  {total:.1f} Go (fictifs)",
            "[====================] 100%",
            "[+] Empreinte de verification (fictive) : "
            + "".join(random.choice("0123456789abcdef") for _ in range(16)),
            "[+] AUCUN octet n'a quitte cette application.",
        ]

    def cmd_status(self):
        room = ROOMS[self.current_room]["label"] if self.current_room else "-"
        session = "-"
        if self.session:
            n = self.nodes[self.session]
            session = f"{n['hostname']} ({n['ip']})"
        return [
            "ETAT DE LA SIMULATION :",
            f"  Salon actif    : {room}",
            f"  Session        : {session}",
            f"  Keylogger sim. : {'ACTIF' if self.keylog_on else 'inactif'}",
            f"  Sessions sim.  : {len(self.sessions)}",
            f"  Effet reel     : AUCUN (garantie par conception : aucun",
            f"                   module reseau n'est compile dans ce binaire)",
        ]

    def cmd_whoami(self):
        return [
            "operateur@bluemagic-sim",
            "  Role      : OPERATEUR SIMULE",
            "  Clearance : SCENE-12 / SIMULATION",
            "  Note      : identite fictive, affichee uniquement a l'ecran",
        ]

    def cmd_about(self):
        return [
            "BLUE MAGIC CONSOLE V9.4 - SIMULATION DE SCENOGRAPHIE",
            "",
            "Application creee comme accessoire de tournage pour des",
            "sequences de fiction. Toute la 'magie' est visuelle :",
            "  - pas de carte reseau utilisee",
            "  - pas de disque dur touche",
            "  - pas de peripherique lu",
            "  - pas de processus externe lance",
            "",
            "Ce programme ne peut pas nuire : il n'a aucune capacite",
            "d'agir en dehors de sa propre fenetre.",
        ]

    def scene_lines(self, scene_id):
        return SCENES.get(scene_id)

    def step(self, raw):
        """Traite une commande tapée. Retourne (lignes, commande_longue|None).
        Une commande longue est une sequence d'affichage minute (run scene)."""
        parts = raw.strip().split()
        if not parts:
            return [""], None
        cmd, args = parts[0].lower(), parts[1:]

        if cmd in ("help", "?", "aide"):
            return self.cmd_help(), None
        if cmd in ("salons", "rooms"):
            return self.cmd_rooms(), None
        if cmd in ("entrer", "enter"):
            return self.cmd_enter(args[0] if args else ""), None
        if cmd == "scan":
            return self.cmd_scan(), None
        if cmd in ("noeuds", "nodes"):
            return self.cmd_nodes(), None
        if cmd in ("connect", "connexion"):
            return self.cmd_connect(args[0] if args else ""), None
        if cmd == "sessions":
            if not self.sessions:
                return ["Aucune session simulee ouverte."], None
            lines = ["SESSIONS SIMULEES :", ""]
            for sid, s in self.sessions.items():
                n = self.nodes[sid]
                lines.append(f"  {sid}  {n['hostname']:<16} {s['ip']:<16} "
                             f"depuis {s['started']}")
            return lines, None
        if cmd == "ls":
            return self.cmd_ls(), None
        if cmd in ("cat", "type"):
            return self.cmd_cat(" ".join(args)), None
        if cmd in ("download", "dl"):
            return self.cmd_download(" ".join(args)), None
        if cmd == "keylog":
            return self.cmd_keylog(args[0] if args else ""), None
        if cmd == "cam":
            return self.cmd_cam(args[0] if args else ""), None
        if cmd == "wifi":
            return self.cmd_wifi(), None
        if cmd == "crack":
            return self.cmd_crack(args), None
        if cmd in ("exfiltrate", "exfil"):
            return self.cmd_exfiltrate(" ".join(args)), None
        if cmd == "run" and args and args[0] == "scene":
            if len(args) < 2 or args[1] not in SCENES:
                return [f"[!] Usage : run scene <1|2|3>"], None
            return [f"[*] Lecture de la sequence scriptee n°{args[1]} ..."], \
                ("scene", args[1])
        if cmd == "status":
            return self.cmd_status(), None
        if cmd == "whoami":
            return self.cmd_whoami(), None
        if cmd in ("clear", "cls"):
            return [], ("clear", None)
        if cmd in ("exit", "quit", "quitter"):
            return ["[+] Fermeture de la session simulee. (fenetre laissee ouverte)"], None
        if cmd == "about":
            return self.cmd_about(), None

        return [
            f"[!] Commande inconnue : {cmd}",
            "    Tapez 'help' pour la liste des commandes simulees.",
        ], None


if __name__ == "__main__":
    from cli import main
    main()
