# Installer le serveur (ASUS)

Le détail, commande par commande, du **niveau 3** de la [feuille de route](FEUILLE-DE-ROUTE.md).
Coche les cases au fur et à mesure.

> ⚠️ Les commandes qui **effacent** des données sont signalées par ⚠️. Relis le nom du disque avant de valider.

---

## Étape 0 · Maintenant, avant de recevoir le matériel

**Essayer olbap tout de suite**
- [ ] Lancer olbap sur le PC Windows et l'ouvrir depuis le téléphone (README, section « Essayer maintenant »)
- [ ] Capturer 3 idées avec `/i`, les retrouver avec `/s`, taper `/info`

**Connaître l'ASUS** (sur le Linux actuel, s'il démarre encore)
- [ ] Relever le modèle exact : regarde l'étiquette sous la machine, ou tape `sudo dmidecode -s system-product-name`
- [ ] Voir la RAM actuelle et les emplacements libres : `sudo dmidecode -t memory | grep -E "Size|Type:|Speed|Locator"`
- [ ] Vérifier que la RAM commandée correspond : même type (DDR4 ou DDR5), format SO-DIMM, capacité maximale acceptée par ce modèle (cherche « <modèle> max RAM »)
- [ ] Mesurer les températures **avant** de changer la pâte thermique, pour pouvoir comparer :
  ```bash
  sudo apt install -y lm-sensors stress-ng
  sensors                                    # au repos : note la température « Package » ou « Tctl »
  stress-ng --cpu 0 --timeout 5m & sleep 290; sensors   # en charge, après 5 minutes
  ```
  Températures notées : repos ____ °C · charge ____ °C

**Sauvegarder** (la réinstallation efface tout le disque interne)
- [ ] Parcourir `~/Documents`, `~/Images`, `~/Téléchargements` et le Bureau
- [ ] Copier ce qui compte sur le ROG ou sur une clé USB
- [ ] Vérifier que la copie s'ouvre bien depuis l'autre machine

**Préparer l'installation**
- [ ] Télécharger **Debian 13 « netinst » amd64** sur debian.org
- [ ] Vérifier l'empreinte du fichier : dans PowerShell, `Get-FileHash debian-13*.iso` doit donner la valeur SHA256 publiée sur le site
- [ ] Écrire l'image sur une clé USB de 4 Go ou plus avec **Rufus** (⚠️ la clé est effacée)
- [ ] Retrouver le mot de passe d'administration de la box (souvent sur l'étiquette de la box)
- [ ] Avoir un **câble Ethernet** et de **l'alcool isopropylique** (90 % ou plus) avec un chiffon microfibre ou des cotons-tiges, pour nettoyer l'ancienne pâte
- [ ] Choisir : le nom de la machine (`olbap`), ton nom d'utilisateur Linux et un mot de passe solide, à ranger dans un gestionnaire de mots de passe (Bitwarden, KeePassXC)

---

## Étape 1 · Le matériel

- [ ] Éteindre l'ASUS, débrancher le chargeur, toucher un objet métallique pour te décharger de l'électricité statique
- [ ] Ouvrir le capot. Si la batterie est interne, **débrancher sa nappe en premier**. Prendre une photo à chaque étape et ranger les vis par emplacement
- [ ] **RAM** : insérer la barrette inclinée à 45°, puis l'abaisser jusqu'au clic
- [ ] **Pâte thermique** :
  - dévisser le radiateur dans l'ordre des numéros gravés dessus ;
  - enlever l'ancienne pâte avec l'alcool, sur le processeur et sous le radiateur ;
  - déposer une goutte grosse comme un grain de riz au centre ;
  - revisser dans l'ordre des numéros, sans forcer
- [ ] Dépoussiérer le ventilateur et les grilles. Bloque l'hélice avec un doigt pendant que tu souffles
- [ ] Rebrancher la batterie, refermer le capot, rebrancher le chargeur
- [ ] Démarrer et entrer dans le BIOS (**F2** au démarrage sur les ASUS) : vérifier que **toute la RAM** est reconnue
- [ ] Dans le BIOS, si l'option existe, activer le démarrage automatique au retour du courant (« Restore on AC Power Loss »)

---

## Étape 2 · Installer Debian 13

- [ ] **⚠️ Débrancher le disque externe** pendant toute l'installation, pour ne pas l'effacer par erreur
- [ ] Brancher le câble Ethernet et la clé USB
- [ ] Au démarrage, appuyer sur **Échap** (menu de démarrage ASUS) et choisir la clé USB
- [ ] Choisir « Graphical install », puis :
  - langue Français, pays France, clavier français ;
  - nom de machine `olbap`, domaine vide ;
  - **mot de passe root : laisser vide**. Ton utilisateur pourra alors utiliser `sudo`, ce qui est plus sûr ;
  - ton nom d'utilisateur et ton mot de passe
- [ ] Partitionnement : « Assisté – utiliser un disque entier », choisir le **disque interne** (⚠️ il sera effacé), puis « Tout dans une seule partition »
- [ ] Sélection des logiciels : **décocher** « environnement de bureau Debian » et « GNOME », **cocher** « serveur SSH » et « utilitaires usuels du système »
- [ ] Installer GRUB sur le disque interne, retirer la clé, redémarrer
- [ ] Se connecter, puis taper `ip a` : noter l'adresse affichée après `inet` (exemple : 192.168.1.50)

---

## Étape 3 · Premiers réglages (depuis le ROG, en SSH)

**Adresse fixe et connexion à distance**
- [ ] Dans l'interface de la box, réserver l'adresse IP de l'ASUS (« bail DHCP statique »)
- [ ] Depuis PowerShell sur le ROG : `ssh ton_user@192.168.1.50`. À partir de là, tu travailles depuis le ROG

**Mises à jour et outils**
- [ ] Installer les mises à jour et les outils de base :
  ```bash
  sudo apt update && sudo apt full-upgrade -y
  sudo apt install -y unattended-upgrades lm-sensors smartmontools memtester stress-ng ufw git python3-venv samba htop
  sudo dpkg-reconfigure -plow unattended-upgrades   # répondre Oui : mises à jour de sécurité automatiques
  ```
- [ ] Fuseau horaire et capot fermé sans mise en veille (README, étape 1 de « Installer sur l'ASUS »)

**Clés SSH** (plus sûr qu'un mot de passe)
- [ ] Sur le ROG, créer une clé : `ssh-keygen -t ed25519` (appuie sur Entrée aux questions, ou choisis une phrase de passe)
- [ ] L'envoyer à l'ASUS :
  `type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh ton_user@192.168.1.50 "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"`
- [ ] Vérifier que `ssh ton_user@192.168.1.50` ne demande plus le mot de passe Linux
- [ ] Interdire les connexions par mot de passe :
  ```bash
  printf 'PasswordAuthentication no\nPermitRootLogin no\n' | sudo tee /etc/ssh/sshd_config.d/olbap.conf
  sudo systemctl restart ssh
  ```
  ⚠️ **Avant** de fermer ta session, ouvre une **deuxième** fenêtre et vérifie que `ssh` marche encore.

**Pare-feu** (remplace 192.168.1.0/24 par le réseau de ta box)
- [ ] Autoriser SSH avant d'activer le pare-feu, sinon tu te bloques dehors :
  ```bash
  sudo ufw allow from 192.168.1.0/24 to any port 22 proto tcp
  sudo ufw enable && sudo ufw status
  ```

**Vérifier le matériel**
- [ ] RAM : `free -h` doit afficher la nouvelle capacité. Puis `sudo memtester 4G 1` doit se terminer sans « FAILURE »
- [ ] Températures : `sensors` au repos et en charge (voir l'étape 0), puis comparer
  Après : repos ____ °C · charge ____ °C
- [ ] Batterie : un portable toujours branché fatigue sa batterie. Si le fichier `/sys/class/power_supply/BAT0/charge_control_end_threshold` existe, on limitera la charge à 60 % (on le rendra permanent ensemble)

---

## Étape 4 · Le disque externe de 4 To

- [ ] Le brancher, puis taper `lsblk -f` : repérer le disque d'environ 3,6 T, par exemple `sdb`. **Note bien son nom**
- [ ] Vérifier sa santé : `sudo smartctl -H /dev/sdb` (ajoute `-d sat` si la commande se plaint). Le résultat attendu est « PASSED »
- [ ] ⚠️ Le formater en ext4, ce qui l'efface :
  ```bash
  sudo parted /dev/sdb --script mklabel gpt mkpart data ext4 0% 100%
  sudo mkfs.ext4 -L data /dev/sdb1
  ```
- [ ] Le monter automatiquement au démarrage. L'option `nofail` évite que le serveur reste bloqué au démarrage si le disque est débranché :
  ```bash
  sudo mkdir -p /mnt/data
  echo 'LABEL=data /mnt/data ext4 defaults,nofail,x-systemd.device-timeout=10s 0 2' | sudo tee -a /etc/fstab
  sudo systemctl daemon-reload && sudo mount -a && df -h /mnt/data
  sudo mkdir -p /mnt/data/{Films,Musique,Sauvegardes}
  ```
- [ ] Redémarrer **sans** le disque branché : le serveur doit démarrer normalement. Rebrancher le disque, puis `sudo mount -a`

L'ext4 n'est pas lisible directement par Windows. Ce n'est pas un problème : tu accèderas aux fichiers par le réseau (Samba, Jellyfin).

---

## Étape 5 · Le coffre : synchronisation, iPhone et sauvegardes

**Comment ça s'organise**

```
   ROG (Obsidian)  ◄── Syncthing ──►  ASUS : /srv/olbap/vault  ◄── olbap (Safari) ──  iPhone
   copie locale,                      copie de référence,                             capture et
   marche hors ligne                  sauvegardée chaque nuit                         recherche
```

Sur iPhone, Syncthing n'existe pas en version gratuite. olbap, déjà prêt, joue ce rôle dans Safari : `/i` pour capturer une idée, `/s` pour chercher. Si un jour tu veux tout le coffre dans l'app Obsidian de l'iPhone, ce sera Möbius Sync (payant, synchronise quand l'app est ouverte) ou Obsidian Sync (abonnement).

**olbap sur l'ASUS**
- [ ] Faire les étapes 2 à 4 de « Installer sur l'ASUS » dans le README. L'étape 5 (Samba) est **inutile** avec Syncthing
- [ ] Ouvrir le port d'olbap au réseau local : `sudo ufw allow from 192.168.1.0/24 to any port 8080 proto tcp`
- [ ] Sur l'iPhone, ouvrir `http://IP-ASUS:8080` dans Safari, puis Partager → **Sur l'écran d'accueil**

**Syncthing entre l'ASUS et le ROG**
- [ ] Sur l'ASUS, faire tourner Syncthing sous l'utilisateur `olbap`, pour qu'olbap et Syncthing possèdent les mêmes fichiers :
  ```bash
  sudo apt install -y syncthing
  sudo systemctl enable --now syncthing@olbap
  sudo ufw allow from 192.168.1.0/24 to any port 22000 proto tcp
  ```
- [ ] Ouvrir l'interface de Syncthing de l'ASUS depuis le ROG à travers SSH : `ssh -L 8385:localhost:8384 ton_user@IP-ASUS`, puis `http://localhost:8385` dans le navigateur du ROG
- [ ] Sur le ROG, installer Syncthing (téléchargement sur syncthing.net) et appairer les deux appareils
- [ ] Partager le dossier `/srv/olbap/vault` côté ASUS, et `C:\Users\…\Coffre` côté ROG
- [ ] Sur l'ASUS, dans les options du dossier, activer **Gestion des versions → Échelonnée** : une note effacée ou abîmée par erreur reste récupérable
- [ ] Dans Obsidian sur le ROG : « Ouvrir un dossier comme coffre » → `C:\Users\…\Coffre`
- [ ] Copier les idées de tes essais Windows (`C:\olbap-coffre\Idées.md`) dans le coffre

> Syncthing n'est **pas** une sauvegarde : une note effacée sur le ROG est aussi effacée sur l'ASUS. C'est pourquoi il faut la gestion des versions **et** la sauvegarde ci-dessous.

**Sauvegarde nocturne vers le disque externe**
- [ ] Mettre en place restic, des copies chiffrées et datées du coffre (et de tes photos) dans `/mnt/data/Sauvegardes`, lancées chaque nuit par un minuteur systemd. Les commandes seront détaillées ensemble ce jour-là
- [ ] **Test de restauration** : supprimer une note de test, la restaurer depuis la sauvegarde, vérifier son contenu
- [ ] Photos et projets importants : vérifier qu'ils existent sur **deux** supports (disque externe et disque du ROG, par exemple)

**Vérification**
- [ ] Une idée tapée sur l'iPhone avec `/i` apparaît dans Obsidian sur le ROG en moins d'une minute
- [ ] Une note modifiée sur le ROG hors connexion se synchronise dès le retour à la maison
- [ ] Après `sudo reboot` de l'ASUS, olbap et Syncthing redémarrent sans que tu ouvres de session
