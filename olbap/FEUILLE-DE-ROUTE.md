# Feuille de route olbap

Coche les cases au fur et à mesure : GitHub les affiche comme des cases à cocher quand tu modifies ce fichier.
Les phases 0 à 5 sont détaillées commande par commande. Les phases 6 à 9 seront détaillées au moment de les attaquer.

> ⚠️ Les commandes qui **effacent** des données sont signalées par ⚠️. Relis le nom du disque avant de valider.

---

## Phase 0 · Maintenant, avant de recevoir le matériel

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

## Phase 1 · Le matériel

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

## Phase 2 · Installer Debian 13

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

## Phase 3 · Premiers réglages (depuis le ROG, en SSH)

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
- [ ] Températures : `sensors` au repos et en charge (voir la phase 0), puis comparer
  Après : repos ____ °C · charge ____ °C
- [ ] Batterie : un portable toujours branché fatigue sa batterie. Si le fichier `/sys/class/power_supply/BAT0/charge_control_end_threshold` existe, on limitera la charge à 60 % (on le rendra permanent ensemble)

---

## Phase 4 · Le disque externe de 4 To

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

## Phase 5 · olbap V1 sur l'ASUS

- [ ] Suivre les étapes 2 à 5 de « Installer sur l'ASUS » dans le README
- [ ] Copier les idées capturées pendant tes essais sur Windows (`C:\olbap-coffre\Idées.md`) dans le partage `\\IP-ASUS\olbap`
- [ ] Valider les **7 points** de « Vérification de la V1 » du README

---

## Phase 6 · V2 : médias, suivi et sauvegardes

- [ ] `/e` : CPU, RAM, température, disques et services, en indiquant la machine de chaque mesure
- [ ] Jauge de stockage verticale, détail des disques, alerte « disque externe débranché »
- [ ] Les 3 lignes d'état en bas à gauche
- [ ] Jellyfin depuis le dépôt officiel, avec les bibliothèques `/mnt/data/Films` et `/mnt/data/Musique`, puis `/j`
- [ ] Sauvegarde automatique et nocturne du coffre et des photos vers `/mnt/data/Sauvegardes`, plus une deuxième copie à choisir ensemble (ROG ou autre)
- [ ] **Test de restauration** : effacer une note de test, la restaurer, vérifier son contenu

## Phase 7 · V3 : l'IA locale

- [ ] Installer Ollama sur le ROG et choisir un modèle qui tient dans les 24 Go de mémoire vidéo
- [ ] Rendre Ollama joignable depuis l'ASUS **uniquement** (pare-feu Windows limité à l'IP de l'ASUS)
- [ ] `/ia` : recherche dans les notes, extraits envoyés au modèle, réponse avec les fichiers sources
- [ ] Message clair si le ROG est éteint ou si les notes ne contiennent pas la réponse. Vérifier que `/s` marche toujours dans ce cas

## Phase 8 · V4 : interface complète et accès distant

- [ ] Étoile ASCII animée, mode à mouvement réduit, `/meteo` avec géolocalisation
- [ ] VPN (WireGuard ou Tailscale) et HTTPS
- [ ] Compte invité, avec des permissions appliquées **avant** la recherche et avant l'IA
- [ ] Limiter les essais de mot de passe (fail2ban)
- [ ] `/reprendre`, Minecraft (`/mc`) et démo FLO (`/flo-test`), selon la capacité réelle de l'ASUS

## Phase 9 · V5 : portfolio

- [ ] 20 questions de test avec leurs notes de référence (notes fictives)
- [ ] Comparer un petit modèle sur l'ASUS et un grand modèle sur le ROG : qualité des réponses, sources retrouvées, temps de réponse, mémoire vidéo utilisée
- [ ] Audit des droits d'accès
- [ ] Déplacer olbap dans un dépôt GitHub dédié et documenter les résultats
