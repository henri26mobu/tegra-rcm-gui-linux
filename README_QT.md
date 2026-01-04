# Interface Qt Moderne pour Fusée Launcher

## 🎨 Nouvelle Interface Moderne

L'application a été modernisée avec PyQt5 et propose maintenant :

### ✨ Fonctionnalités visuelles

- **Design glassmorphism** avec effets de transparence
- **Gradients animés** sur les boutons et l'interface
- **Ombres portées** pour un effet de profondeur
- **Animations fluides** lors de la détection de la Switch
- **Interface responsive** et intuitive
- **Palette de couleurs moderne** (bleu électrique, violet, rose)

### 🚀 Utilisation

#### Installation des dépendances

```bash
pip install -r requirements.txt
```

#### Lancer l'application moderne

```bash
python app_qt.py
```

#### Lancer l'ancienne version Tkinter (si nécessaire)

```bash
python app.py
```

### 📦 Dépendances

- **PyQt5** : Framework Qt pour Python
- **pyusb** : Communication USB avec la Switch

### 🎯 Fonctionnalités

1. **Détection automatique** de la Switch en mode RCM
2. **Sélection de payloads** avec dialogue de fichiers moderne
3. **Gestion des favoris** pour accès rapide aux payloads
4. **Injection de payloads** avec feedback visuel
5. **Montage de carte SD** directement sur le PC
6. **Messages d'erreur clairs** avec solutions

### 🎨 Personnalisation

Le fichier `styles.qss` contient tous les styles de l'interface. Vous pouvez le modifier pour personnaliser :

- Les couleurs des gradients
- Les effets de transparence
- Les tailles et polices
- Les animations

### 🖼️ Capture d'écran

L'interface présente :

- Un titre avec gradient animé
- Des conteneurs avec effet de verre (glassmorphism)
- Des boutons avec gradients colorés et effets au survol
- Une barre de progression moderne
- Une liste de favoris stylisée

### 🔧 Compatibilité

- Windows ✅
- Linux ✅
- macOS ✅

### ⚠️ Notes importantes

- L'interface Qt (`app_qt.py`) est maintenant le fichier principal recommandé
- L'ancienne interface Tkinter (`app.py`) est toujours disponible
- Toutes les fonctionnalités de l'ancienne version sont préservées
- Les favoris sont partagés entre les deux versions

### 🎭 Thème

L'interface utilise un thème sombre avec :

- Fond : Dégradé bleu foncé (#1a1a2e → #16213e → #0f3460)
- Accent : Gradients bleu/violet (#00d4ff → #7b2ff7)
- Boutons : Gradients animés avec effets au survol
- Transparence : Effet glassmorphism sur les conteneurs
