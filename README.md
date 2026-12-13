# Blue Magic Console V9.4 — Accessoire de tournage (simulation)

Interface de « piratage » **fictive**, créée comme accessoire cinématographique
pour être filmée à l'écran. Terminal interactif, salons, nœuds, télémétrie
animée, séquences scriptées — tout se déroule **dans la fenêtre de
l'application** et rien d'autre.

## ⚠️ Ce que ce logiciel ne peut PAS faire (par conception)

Le code source est vérifiable en quelques secondes :

- **Aucune capacité réseau** : aucun import de `socket`, `requests`,
  `urllib`, etc. L'application n'ouvre aucune connexion, même locale.
- **Aucun accès disque** : aucun fichier réel n'est lu, écrit ou supprimé.
- **Aucun accès matériel** : clavier, caméra et micro réels ne sont jamais lus.
- **Aucune exécution système** : aucun processus externe n'est lancé.
- **Une seule application** : il n'existe ni agent ni composant à installer
  sur une autre machine. Il n'y a qu'un programme, pour l'opérateur.

Tous les nœuds, IP, fichiers, mots de passe et sessions affichés sont générés
aléatoirement à l'intérieur du programme.

## Lancement (sans installation)

Prérequis : [Python 3.10+](https://www.python.org/downloads/) (cocher
« Add Python to PATH » lors de l'installation sous Windows).

```bash
python ui.py        # interface graphique complète (fenêtre)
python cli.py       # mode console (léger, pour un second écran de décor)
python cli.py --demo --fast   # démo automatique des commandes
```

## Générer le `.exe` pour Windows

La compilation se fait **sur le PC Windows** (PyInstaller ne compile pas
multi-plateforme depuis un autre OS) :

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name BlueMagicV94_Simulation ui.py
```

Le fichier `BlueMagicV94_Simulation.exe` sera dans le dossier `dist/`.
Pour la version console de décor :

```bash
pyinstaller --onefile --name BlueMagicV94_Cli cli.py
```

## Guide express pour le tournage

1. `salons` — liste les salons fictifs (Plateau, Régie, Dakota/Sc.12).
2. `entrer studio-a` puis `scan` — « découvre » les nœuds du salon.
3. `noeuds` — table des machines fictives avec IP et OS.
4. `connect N01` — ouvre une « session » simulée.
5. En session : `ls`, `cat <fichier>`, `download <fichier>`, `keylog start`
   (pluie de frappes simulées), `cam view` (fausse image de surveillance),
   `crack wifi PLATEAU_5G`, `exfiltrate dalle-vfx`.
6. `run scene 1` (ou `2`, `3`) — séquence cinématique scriptée et minutée,
   prête à filmer : intrusion, cascade de rebonds, ou cassage Wi-Fi.
7. `status`, `whoami`, `help`, `clear`.

Astuce déco : lancez `python cli.py --demo` sur un second PC/écran — chaque
instance tourne de façon totalement indépendante (aucune communication entre
elles, aucune entre elles et le réseau).

## Structure

| Fichier         | Rôle                                              |
| --------------- | ------------------------------------------------- |
| `sim_engine.py` | Moteur de simulation (pur, testé, sans effets)    |
| `ui.py`         | Interface graphique Tkinter (terminal + télémétrie) |
| `cli.py`        | Mode console / démo                               |

## Licence d'usage

Usage personnel et de production cinématographique uniquement. Le programme
est délibérément incapable d'interagir avec un système ou un réseau : il est
un décor, pas un outil.
