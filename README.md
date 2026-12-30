<img src="icons/icon.png" alt="" width="96">

# Tegra RCM GUI Linux

Interface PyQt5 pour injecter des payloads sur une Nintendo Switch en mode RCM, sous Linux. Basée sur [Fusée Launcher](https://github.com/reswitched/fusee-launcher).

## Fonctions

- Injection d'un payload `.bin` (bouton ou glisser-déposer)
- Lancement de memloader pour accéder à la carte SD depuis le PC
- Favoris (Hekate est ajouté par défaut)
- Fenêtre de logs, thème sombre ou clair
- Interface en français, anglais, espagnol ou allemand

## Installation

Python 3 et libusb sont nécessaires.

```bash
git clone https://github.com/henri26mobu/tegra-rcm-gui-linux.git
cd tegra-rcm-gui-linux
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python app_qt.py
```

### Autoriser l'accès USB

Sans cette règle udev, l'injection échoue avec « USB Permission Denied » :

```bash
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="0955", ATTR{idProduct}=="7321", MODE="0666"' | sudo tee /etc/udev/rules.d/99-switch.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

## Utilisation

1. Mettez la Switch en mode RCM ([guide](https://switch.hacks.guide/user_guide/rcm/sending_payload.html)) et branchez-la au PC.
2. Choisissez un payload.
3. Cliquez sur **INJECT PAYLOAD**.

Pour la ligne de commande, voir [fusee-nano](https://github.com/DavidBuchanan314/fusee-nano).

## Raccourcis

| Raccourci | Action |
| --- | --- |
| Ctrl+O | Choisir un payload |
| Ctrl+I | Injecter |
| Ctrl+M | Monter la carte SD |
| Ctrl+F / Ctrl+R | Ajouter / retirer un favori |
| Ctrl+L | Logs |
| Ctrl+T | Changer de thème |

## Avertissement

À utiliser à vos risques et périls.

## Crédits

- [Kate Temkin](https://github.com/ktemkin), [Fusée Launcher](https://github.com/Cease-and-DeSwitch/fusee-launcher)
- [Rajkosto](https://github.com/rajkosto), [memloader](https://github.com/rajkosto/memloader)
- [nh-server](https://github.com/nh-server), [fusee-interfacee-tk](https://github.com/nh-server/fusee-interfacee-tk)
- [falquinho](https://github.com/falquinho), auteur original de [Fusée Launcher Interfacée](https://github.com/falquinho/fusee-interfacee-tk)

Licence : [GPL-2.0](LICENSE).
