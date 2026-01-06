#Changment linux it's a fork

Utiliser fusee nano pour une version en ligne de commande

- Guide: https://switch.hacks.guide/user_guide/rcm/sending_payload.html
- Project: https://github.com/DavidBuchanan314/fusee-nano

---

![A cute rocket in outerspace!](icon.png)

# Fusée Launcher Interfacée - PyQt5 Version (Nintendo Homebrew Version)

Une interface moderne PyQt5 pour [Team {Re}Switched Fusée Launcher script](https://github.com/reswitched/fusee-launcher) avec support du montage SD sur PC.

## Fonctionnalités

✨ **Interface moderne:**

- Design glassmorphisme avec gradient rouge/noir
- Thème sombre/clair/système adaptable
- Détection automatique du thème Windows
- Interface responsive 1400x900

🎯 **Caractéristiques principales:**

- Injection de payload sur Switch en RCM mode
- Montage de la carte SD sur le PC
- Système de favoris pour les payloads
- Validation complète des fichiers (extension, taille, accessibilité)
- Drag & drop pour charger les payloads
- Fenêtre de logs détaillée en temps réel

🔔 **Notifications et sons:**

- Notifications système Windows 10+
- Sons de succès/erreur/avertissement
- Exécution asynchrone sans freeze

## Installation

### Prérequis

- Python 3.7+
- PyUSB
- PyQt5

### Installation rapide

```bash
pip install -r requirements.txt
python app_qt.py
```

## Raccourcis clavier

| Raccourci  | Action                                    |
| ---------- | ----------------------------------------- |
| **Ctrl+O** | Sélectionner un payload                   |
| **Ctrl+I** | Injecter le payload                       |
| **Ctrl+M** | Monter la SD sur PC                       |
| **Ctrl+F** | Ajouter aux favoris                       |
| **Ctrl+R** | Supprimer des favoris                     |
| **Ctrl+L** | Afficher la fenêtre des logs              |
| **Ctrl+T** | Basculer thème (Système → Sombre → Clair) |

## Utilisation

### 1. Sélectionner un payload

- Cliquez sur le bouton "Select Payload" (Ctrl+O) ou glissez-déposez un fichier `.bin`
- Le fichier sera validé automatiquement
- La taille du fichier s'affichera

### 2. Connecter la Switch en RCM

- Connectez votre Switch en mode RCM au PC
- L'application détecte automatiquement le périphérique
- Le bouton "INJECT PAYLOAD" devient actif

### 3. Injecter le payload

- Cliquez sur "INJECT PAYLOAD" (Ctrl+I)
- Le payload s'injecte automatiquement
- Notification de succès avec son

### 4. Monter la SD (optionnel)

- Cliquez sur "MOUNT SD ON PC" (Ctrl+M) pour monter la carte SD
- Accédez directement aux fichiers depuis votre explorateur

### 5. Gérer les favoris

- "Add" (Ctrl+F) : Ajoute le payload courant aux favoris
- "Remove" (Ctrl+R) : Supprime le favori sélectionné
- Les favoris sont persistants d'une session à l'autre

## Validation des payloads

L'application valide automatiquement:

- ✅ Extension `.bin` obligatoire
- ✅ Taille minimale: 50 KB
- ✅ Taille maximale: 10 MB
- ✅ Accessibilité du fichier (lecture binaire)

## Système de thèmes

L'application propose 3 modes d'affichage :

- 🖥️ **Mode Système** (par défaut) : Détecte et applique automatiquement le thème Windows
- 🌙 **Mode Sombre** : Thème sombre avec gradient rouge/noir
- ☀️ **Mode Clair** : Thème clair avec tons clairs

Utilisez **Ctrl+T** pour cycler entre les modes : Système → Sombre → Clair → Système

## Dépannage

### "USB Permission Denied"

Sur Linux, créez une règle udev:

```bash
sudo nano /etc/udev/rules.d/99-switch.rules
```

Ajoutez:

```
SUBSYSTEM=="usb", ATTR{idVendor}=="0955", ATTR{idProduct}=="7321", MODE="0666"
```

Puis:

```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## Notes importantes

- Cette application est conçue pour **Nintendo Switch uniquement**
- Utilisez à vos risques et périls - pas de responsabilité en cas de dégâts
- Assurez-vous de bien comprendre le processus RCM avant utilisation
- Testée sur Ubuntu 20.04+ et Windows 10+

## Freezing

If the binary executable won't run in your machine you can build it yourself. The tool I used was [pyinstaller](https://www.pyinstaller.org/).

### A note on freezing on Linux:

If you want to freeze using `pyinstaller` on linux there's a bug on the pip version of it that prevents the `libusb` to
be bundled. You need to donwload [the develop branch of pyinstaller](https://github.com/pyinstaller/pyinstaller/tree/develop) and use it as a script.

## Credits

- [Kate Temkin](https://github.com/ktemkin) / [Fusée Launcher](https://github.com/Cease-and-DeSwitch/fusee-launcher)
- [Rajkosto](https://github.com/rajkosto) / [memloader](https://github.com/rajkosto/memloader), Mounting Tool
- [nh-server](https://github.com/nh-server) / [Archive publique Fuséee launcher tk](https://github.com/nh-server/fusee-interfacee-tk.git)
- [falquinho](https://github.com/falquinho) / [Fusée Launcher Interfacée](https://github.com/falquinho/fusee-interfacee-tk), Original Author



