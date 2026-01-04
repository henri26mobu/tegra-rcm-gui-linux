# Import des modules standards et des modules du projet
import sys
import os
import tkinter as tk  # Tkinter : bibliothèque GUI standard de Python
import tkinter.ttk as ttk  # ttk : widgets modernes pour Tkinter
from tkinter.filedialog import askopenfilename  # Pour ouvrir une boîte de dialogue de sélection de fichier
import fusee_launcher as fusee  # Module local pour l'envoi de payload
import mock_arguments  # Module local pour simuler les arguments
import tkinter.messagebox as messagebox  # Pour afficher des boîtes de dialogue d'information/erreur
import usb.core  # Pour détecter les erreurs USB


# Classe principale de l'application GUI
# Hérite de tk.Frame (un conteneur de widgets)
class App(tk.Frame):
    @staticmethod
    def resource_path(filename):
        if hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, filename)

    def __init__(self, master=None):
        # Initialisation de la fenêtre principale
        tk.Frame.__init__(self, master)
        self.grid()  # Place le frame dans la fenêtre

        # Gestion des favoris
        self.favorites_file = App.resource_path("favorites.txt")
        self.favorites = self.load_favorites()
        # Ajoute hekate.bin par défaut si présent et pas déjà dans les favoris
        hekate_path = App.resource_path("payloads/hekate.bin")
        if os.path.exists(hekate_path) and hekate_path not in self.favorites:
            self.favorites.insert(0, hekate_path)
            self.save_favorites()

        self.build_widgets()  # Création des widgets de l'interface
        self.payload_path = ''      # Chemin du payload sélectionné par l'utilisateur
        self.device_found = False   # Indique si la Switch est détectée
        self.lbl_length   = 22      # Longueur max d'affichage du chemin du payload
        # Initialisation du backend USB (utilisé pour détecter la Switch)
        self.usb_backend  = fusee.HaxBackend.create_appropriate_backend()

        # Mise à jour de l'interface
        self.update_favorites_listbox()  # Met à jour la liste des favoris
        root = self.winfo_toplevel()  # Récupère la fenêtre principale
        root.update()
        root.resizable(0, 0)  # Empêche le redimensionnement de la fenêtre

        self.do_update()  # Lance la boucle de détection de la Switch

    # Création et placement des widgets de l'interface
    def build_widgets(self):
        style = ttk.Style()
        style.configure('Horizontal.TProgressbar', background='#5eba21')
        # Barre de progression (centrée et étirée horizontalement)
        self.progress = ttk.Progressbar(self, mode='indeterminate', maximum=50)
        self.progress.grid(row=0, columnspan=2, sticky=tk.W+tk.E, padx=20, pady=(15, 5))
        self.progress.start(30)

        # Label d'état (centré)
        self.lbl_look = ttk.Label(self, text="Looking for Device...", anchor='center', justify='center')
        self.lbl_look.grid(row=1, column=0, columnspan=2, pady=8, sticky=tk.W+tk.E, padx=20)

        # Icône pour sélectionner le payload
        self.icon_open = tk.PhotoImage(file=App.resource_path("icons/open.png"))
        self.btn_open = ttk.Button(self, image=self.icon_open, command=self.btn_open_pressed)
        self.btn_open.grid(row=2, column=0, padx=(40, 5), pady=5, sticky=tk.W)

        # Chemin du payload sélectionné (texte)
        self.lbl_file = ttk.Label(self, text="No payload selected", anchor='w')
        self.lbl_file.grid(row=2, column=1, sticky=tk.W+tk.E, padx=(5, 40))

        # Bouton pour envoyer le payload (à droite)
        self.btn_send = ttk.Button(self, text="Send Payload!", command=self.btn_send_pressed)
        self.btn_send.grid(row=3, column=1, padx=(100, 100), pady=5, sticky=tk.W+tk.E)
        self.btn_send.state(('disabled',)) # Désactivé par défaut

        # Pour que la colonne du chemin s'étende
        self.columnconfigure(1, weight=1)

        # Liste des favoris
        self.listbox_fav = tk.Listbox(self, height=4)
        self.listbox_fav.grid(row=4, column=0, columnspan=2, sticky=tk.EW, padx=40)
        self.listbox_fav.bind('<<ListboxSelect>>', self.on_favorite_selected)

        # Bouton pour ajouter le payload courant aux favoris
        self.btn_favorite = ttk.Button(self, text="Add favorite", command=self.btn_favorite_pressed)
        self.btn_favorite.grid(row=5, column=0, sticky=tk.EW, padx=(60, 10), pady=8)

        # Bouton pour supprimer un favori sélectionné
        self.btn_del_fav = ttk.Button(self, text="Remove favorite", command=self.btn_remove_favorite)
        self.btn_del_fav.grid(row=6, column=1, sticky=tk.EW, padx=(10, 60), pady=8)

        # Bouton pour envoyer memloader.bin (centré et étiré)
        self.btn_mountusb = ttk.Button(self, text="Mount SD on PC", command=self.btn_mountusb_pressed)
        self.btn_mountusb.grid(row=7, column=0, columnspan=2, sticky=tk.W+tk.E, pady=8, padx=60)
        self.btn_mountusb.state(('disabled',)) # Désactivé par défaut

    # Favoris : chargement, sauvegarde, affichage
    def load_favorites(self):
        """Charge la liste des favoris depuis le fichier."""
        if os.path.exists(self.favorites_file):
            with open(self.favorites_file, "r") as f:
                return [line.strip() for line in f if line.strip()]
        return []

    def save_favorites(self):
        """Sauvegarde la liste des favoris dans le fichier."""
        with open(self.favorites_file, "w") as f:
            for fav in self.favorites:
                f.write(fav + "\n")

    def update_favorites_listbox(self):
        """Met à jour l'affichage de la liste des favoris."""
        self.listbox_fav.delete(0, tk.END)
        for fav in self.favorites:
            display = os.path.basename(fav)
            self.listbox_fav.insert(tk.END, display)

    # Boucle de détection de la Switch en RCM (mode recovery)
    def do_update(self):
        # Recherche la Switch v1 en mode RCM (USB : 0955:7321)
        device = self.usb_backend.find_device(0x0955, 0x7321)
        if device and not self.device_found:
            self.device_found = True
            self.lbl_look.configure(text='Device found!')  # Switch détectée
            self.progress.stop()
            self.progress.configure(mode='determinate', maximum=1000)
            self.progress.step(999)
        elif not device and self.device_found:
            self.device_found = False
            self.lbl_look.configure(text='Looking for device...')  # Switch non détectée
            self.progress.configure(mode='indeterminate', maximum=50)
            self.progress.start(30)

        self.validate_form()  # Active/désactive les boutons selon l'état
        self.after(333, self.do_update)  # Relance la détection toutes les 333 ms

    # Action lors du clic sur "Select Payload"
    def btn_open_pressed(self):
        # Ouvre une boîte de dialogue pour choisir un fichier .bin
        path = askopenfilename(filetypes=[('Binary', '*.bin')], title='Select Payload')
        if path:
            excess = len(path)-self.lbl_length
            self.payload_path = path
            # Affiche le chemin du payload sélectionné (tronqué si trop long)
            self.lbl_file.configure(text='..'+path[max(0, excess):])
        self.validate_form()

    # Action lors du clic sur " favorite" (non implémenté)

    # Action lors du clic sur "Send Payload!"
    def btn_send_pressed(self):
        # Prépare les arguments pour l'envoi du payload
        args = mock_arguments.MockArguments()
        args.payload   = self.payload_path  # Chemin du payload sélectionné
        args.relocator = self.build_relocator_path()  # Chemin du relocator (intermezzo.bin)
        try:
            # Envoie le payload à la Switch via fusee_launcher
            fusee.do_hax(args)
        except usb.core.USBError as e:
            # Gestion des erreurs de permission USB
            if e.errno == 13:  # Permission denied
                messagebox.showinfo(
                    "Permission USB refusée",
                    "Accès refusé au périphérique USB.\n\n"
                    "Solution recommandée :\n"
                    "1. Crée une règle udev :\n"
                    "   sudo nano /etc/udev/rules.d/99-switch.rules\n"
                    "   SUBSYSTEM==\"usb\", ATTR{idVendor}==\"0955\", ATTR{idProduct}==\"7321\", MODE=\"0666\"\n"
                    "2. Recharge les règles :\n"
                    "   sudo udevadm control --reload-rules\n"
                    "   sudo udevadm trigger\n"
                    "3. Débranche et rebranche la Switch.\n\n"
                    "Si la Switch ne réagit pas à l'envoi du payload, il est possible qu'elle soit patchée (non compatible RCM)."
                )
            else:
                messagebox.showerror("Erreur USB", str(e))
        except Exception as e:
            # Gestion des autres erreurs
            messagebox.showerror("Erreur", str(e))

    def btn_favorite_pressed(self):
        """Ajoute le payload courant aux favoris."""
        if self.payload_path and self.payload_path not in self.favorites:
            self.favorites.append(self.payload_path)
            self.save_favorites()
            self.update_favorites_listbox()

    def btn_remove_favorite(self):
        """Supprime un favori sélectionné de la liste."""
        selection = self.listbox_fav.curselection()
        if selection:
            idx = selection[0]
            del self.favorites[idx]
            self.save_favorites()
            self.update_favorites_listbox()

    def on_favorite_selected(self, event):
        """Action à effectuer lors de la sélection d'un favori."""
        selection = self.listbox_fav.curselection()
        if selection:
            idx = selection[0]
            path = self.favorites[idx]
            self.payload_path = path
            excess = len(path) - self.lbl_length
            self.lbl_file.configure(text='..' + path[max(0, excess):])
            self.validate_form()

    # Action lors du clic sur "Mount SD on PC"
    def btn_mountusb_pressed(self):
        # Prépare les arguments pour envoyer memloader.bin
        args = mock_arguments.MockArguments()
        args.payload   = self.build_mountusb_path()  # Chemin de memloader.bin
        args.relocator = self.build_relocator_path()  # Chemin du relocator
        try:
            # Envoie memloader pour monter la SD sur le PC
            fusee.do_hax(args)
        except usb.core.USBError as e:
            if e.errno == 13:  # Permission denied
                messagebox.showinfo(
                    "Permission USB refusée",
                    "Accès refusé au périphérique USB.\n\n"
                    "Solution recommandée :\n"
                    "1. Crée une règle udev :\n"
                    "   sudo nano /etc/udev/rules.d/99-switch.rules\n"
                    "   SUBSYSTEM==\"usb\", ATTR{idVendor}==\"0955\", ATTR{idProduct}==\"7321\", MODE=\"0666\"\n"
                    "2. Recharge les règles :\n"
                    "   sudo udevadm control --reload-rules\n"
                    "   sudo udevadm trigger\n"
                    "3. Débranche et rebranche la Switch.\n\n"
                    "Si la Switch ne réagit pas à l'envoi du payload, il est possible qu'elle soit patchée (non compatible RCM)."
                )
            else:
                messagebox.showerror("Erreur USB", str(e))
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    # Active/désactive les boutons selon l'état de l'appareil et du payload
    def validate_form(self):
        # Active le bouton "Send Payload!" si un payload est sélectionné et la Switch détectée
        if self.payload_path and self.device_found:
            self.btn_send.state(('!disabled',))
            self.btn_mountusb.state(('!disabled',))
        # Active seulement "Mount SD on PC" si la Switch est détectée
        elif self.device_found:
            self.btn_mountusb.state(('!disabled',))
        # Sinon, désactive les deux boutons
        else:
            self.btn_send.state(('disabled',))
            self.btn_mountusb.state(('disabled',))


    # Retourne le chemin du payload memloader.bin pour le montage SD
    def build_mountusb_path(self):
        try:
            path = sys._MEIPASS  # Pour PyInstaller (exécutable standalone)
        except Exception:
            path = os.path.abspath('.')  # Sinon, dossier courant
        return App.resource_path('memloader.bin')


    # Retourne le chemin du relocator intermezzo.bin
    def build_relocator_path(self):
        try:
            path = sys._MEIPASS  # Pour PyInstaller (exécutable standalone)
        except Exception:
            path = os.path.abspath('.')  # Sinon, dossier courant
        return App.resource_path('intermezzo.bin')


# Création et lancement de l'application
my_app = App()
my_app.master.title('Payload Injector - Switch RCM')
icon_path = App.resource_path("icons/icon.png")
my_app.master.iconphoto(True, tk.PhotoImage(file=icon_path))
my_app.mainloop()