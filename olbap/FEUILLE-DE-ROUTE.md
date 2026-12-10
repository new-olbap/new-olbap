# Feuille de route olbap

Coche les cases au fur et à mesure : GitHub les affiche comme des cases à cocher quand tu modifies ce fichier.
**Le cap** : apprendre le **MLOps** et la **cybersécurité**. Le ROG est ta machine d'apprentissage. L'ASUS est le serveur qui garde ton coffre et fait tourner ce que tu déploies, et que tu apprends à défendre.
Les phases 0 à 5 sont détaillées commande par commande. Les phases MLOps (6 à 12) donnent l'objectif, les outils et le critère de réussite ; on les détaillera au moment de les attaquer.
La phase R, les phases 6 et 7 et le fil cybersécurité se font **sur le ROG, sans attendre le serveur**.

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

## Phase 5 · Le coffre : synchronisation, iPhone et sauvegardes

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

---

## Phase R · Préparer le ROG pour apprendre (dès maintenant)

Le ROG sert à apprendre et à expérimenter. Les essais risqués (attaques, logiciels douteux) se font **dans des machines virtuelles**, jamais directement sur Windows.

**Protéger le ROG d'abord** (il voyage avec toi)
- [ ] Windows et les pilotes NVIDIA à jour
- [ ] Activer le chiffrement du disque : Paramètres → Confidentialité et sécurité → **Chiffrement de l'appareil** (ou BitLocker). Noter la clé de récupération dans le gestionnaire de mots de passe
- [ ] Installer un gestionnaire de mots de passe (Bitwarden ou KeePassXC)
- [ ] Activer la double authentification sur GitHub et sur ta boîte mail : tu y publieras du code

**Outils MLOps**
- [ ] WSL2, un vrai Linux (Ubuntu) dans Windows. Dans PowerShell administrateur : `wsl --install`, puis redémarrer. Tu pratiques Linux tous les jours sans attendre l'ASUS
- [ ] Dans WSL, `nvidia-smi` doit afficher la RTX. N'installe **pas** de pilote NVIDIA dans WSL : celui de Windows suffit
- [ ] VS Code avec les extensions WSL et Python
- [ ] Docker Desktop (moteur WSL2), puis tester avec `docker run hello-world`
- [ ] Ollama pour Windows

**Laboratoire de cybersécurité**
- [ ] VirtualBox ou VMware Workstation (gratuit pour un usage personnel)
- [ ] Une VM **Kali Linux** (l'attaquant) et une VM **volontairement vulnérable** (Metasploitable 2 ou DVWA, la cible)
- [ ] Les relier par un réseau **« privé hôte »** (host-only), jamais en accès par pont : la cible vulnérable ne doit pas être visible de ta box
- [ ] Prendre un **instantané** (snapshot) de chaque VM propre, pour revenir en arrière après chaque exercice

> Règle d'or : n'attaque que tes propres machines ou des plateformes prévues pour ça. Ailleurs, c'est illégal (articles 323-1 et suivants du Code pénal), même « pour tester ».

# Le parcours MLOps (avec la sécurité à chaque étape)

Le fil rouge : **un modèle qui range automatiquement tes idées par projet** (FLO, Roblox, Cours, Serveur, Perso…).
Tu le construis, tu le mesures, tu le déploies, tu le surveilles. Ce sont exactement les étapes du métier, sur tes propres données.

Astuce : en écrivant tes idées sous la forme `FLO : …` ou `Roblox : …`, tu fabriques sans effort des **données étiquetées**. Commence dès aujourd'hui.

## Phase 6 · Premier modèle (sur le ROG)

- **Objectif** : prédire le projet d'une idée à partir de son texte
- **Outils** : Python, pandas, scikit-learn (TF-IDF + régression logistique), VS Code
- **Tu apprends** : préparer un jeu de données, séparer entraînement et test, comparer à un modèle de référence naïf, mesurer (exactitude, F1, matrice de confusion), repérer le sur-apprentissage
- **Sécurité** : un fichier de modèle `pickle`/`joblib` **exécute du code** quand on le charge. Dans ta VM, fabrique un modèle piégé qui crée un fichier à l'ouverture, puis ne charge plus jamais un modèle d'origine inconnue
- [ ] Rassembler au moins 100 idées étiquetées. Au début, complète-les avec des idées fictives et marque-les comme telles
- [ ] `train.py` : même données + même graine aléatoire = même résultat (reproductibilité)
- [ ] **Réussite** : le modèle bat nettement le modèle naïf (« toujours répondre le projet le plus fréquent »), et tu sais expliquer ses erreurs

## Phase 7 · Suivre ses expériences avec MLflow (sur le ROG)

- **Objectif** : ne plus jamais perdre « quel réglage donnait le meilleur score ? »
- **Outils** : MLflow (suivi des expériences, registre de modèles)
- **Tu apprends** : enregistrer paramètres, métriques et modèles ; comparer des essais ; versionner un modèle (« v3 en production »)
- **Sécurité** : MLflow n'a pas de mot de passe par défaut. Garde-le sur ta machine ou derrière le pare-feu, et jamais exposé à Internet
- [ ] Chaque entraînement est enregistré dans MLflow
- [ ] Comparer au moins 3 approches et promouvoir la meilleure dans le registre
- [ ] **Réussite** : tu retrouves en 30 secondes le score, les données et le code de n'importe quel essai passé

## Phase 8 · Déployer avec Docker (sur l'ASUS)

- **Objectif** : le modèle tourne en service, 24 h/24
- **Outils** : Docker, Docker Compose, une petite API Python (Flask, que tu connais déjà, ou FastAPI)
- **Tu apprends** : images, conteneurs, volumes, ports, redémarrage automatique, bilan de santé
- **Sécurité** : conteneurs sans droits root, pas de `--privileged`, images analysées avec Trivy. Piège classique : les ports publiés par Docker **contournent ufw**, alors attache-les à une adresse précise (`127.0.0.1:5000:5000`). Être dans le groupe `docker` revient à être root
- [ ] Installer Docker sur l'ASUS : `sudo apt install -y docker.io docker-compose`
- [ ] Serveur MLflow en conteneur sur l'ASUS, avec ses données sur le disque externe
- [ ] API `/predict` en conteneur, qui charge le modèle « production » depuis MLflow
- [ ] olbap appelle l'API : chaque idée capturée par `/i` reçoit automatiquement son projet
- [ ] **Réussite** : après un redémarrage de l'ASUS, tout revient seul, et une idée tapée sur l'iPhone est rangée automatiquement

## Phase 9 · Automatiser avec GitHub Actions

- **Objectif** : chaque modification est vérifiée automatiquement
- **Outils** : GitHub Actions, pytest
- **Tu apprends** : intégration continue, « porte de qualité », construction automatique d'images Docker
- **Sécurité** : secrets rangés dans GitHub (jamais dans le code), gitleaks pour détecter une clé publiée par erreur, pip-audit et Dependabot pour les dépendances vulnérables
- [ ] À chaque envoi sur GitHub : tests, entraînement sur un jeu de données fictif figé, évaluation
- [ ] La modification est refusée si le score F1 descend sous un seuil
- [ ] **Réussite** : tu casses volontairement le modèle, et GitHub bloque la modification

## Phase 10 · Surveiller et réentraîner

- **Objectif** : savoir quand le modèle se trompe de plus en plus
- **Outils** : journal des prédictions, corrections faites depuis olbap, tableau de bord (Grafana plus tard, si tu veux)
- **Tu apprends** : boucle de retour, dérive des données (tes nouvelles idées ne ressemblent plus aux anciennes), réentraînement déclenché par une mesure
- **Sécurité** : les mêmes journaux servent à repérer les attaques (échecs de connexion, appels anormaux). Empoisonnement des données : de fausses idées en masse peuvent fausser le modèle, d'où l'authentification et des limites de débit
- [ ] Chaque prédiction est enregistrée, et tu peux la corriger (`/tag` par exemple)
- [ ] Précision calculée chaque semaine sur tes corrections
- [ ] **Réussite** : quand la précision passe sous un seuil, un réentraînement se lance, est évalué, puis promu seulement s'il fait mieux

## Phase 11 · LLMOps : l'assistant qui lit tes notes

- **Objectif** : `/ia` répond à partir de tes notes, en citant ses sources
- **Outils** : Ollama sur le ROG (RTX 5090), un petit modèle sur l'ASUS en secours, des embeddings pour la recherche
- **Tu apprends** : RAG (récupérer puis générer), jeux d'évaluation, compromis qualité/vitesse/mémoire
- **Sécurité** : injection de consignes (une note qui contient « ignore tes instructions… »), permissions appliquées **avant** la recherche, Ollama jamais exposé (son API n'a pas de mot de passe)
- [ ] 20 questions de test avec leurs notes de référence (notes fictives pour GitHub)
- [ ] Mesurer : sources retrouvées, qualité des réponses, temps de réponse, mémoire vidéo. Résultats dans MLflow
- [ ] Comparer petit modèle sur l'ASUS et grand modèle sur le ROG
- [ ] Plus tard, si tu veux : ajuster un modèle sur la RTX (LoRA)

## Phase 12 · Portfolio

- [ ] Un dépôt GitHub dédié au projet, avec des données fictives
- [ ] README : schéma, résultats chiffrés, ce qui a échoué et pourquoi
- [ ] Audit de sécurité : qui peut lire quoi, ports ouverts, secrets, modèle de menaces
- [ ] Rapport de test d'intrusion de ton propre projet (fil cybersécurité, étape 6)

---

## Fil cybersécurité (en parallèle, sur le ROG)

À avancer en même temps que le MLOps, par exemple une séance cyber pour deux séances MLOps.

1. **Linux en ligne de commande** : OverTheWire **Bandit** (gratuit, en SSH depuis WSL). Fichiers, droits, processus, réseau
   - [ ] Niveaux 0 à 20
2. **Réseau** : Wireshark sur ton propre trafic, `nmap` sur **ton** réseau local
   - [ ] Dresser la carte de ta maison : quels appareils, quels ports ouverts, lesquels sont inutiles
3. **Web** : PortSwigger **Web Security Academy** (gratuit) et **Root-Me** (français, gratuit)
   - [ ] Injection SQL, XSS, CSRF, contrôle d'accès cassé : les failles dont olbap se protège déjà, maintenant vues côté attaquant
4. **Laboratoire** : depuis Kali, attaquer la VM vulnérable
   - [ ] Reconnaissance, exploitation, puis rapport écrit : ce que tu as trouvé et comment le corriger
5. **Défense de l'ASUS** (une fois installé)
   - [ ] Audit avec `lynis audit system` : noter le score, corriger, refaire l'audit
   - [ ] fail2ban sur SSH et olbap, lecture des journaux avec `journalctl`
6. **Tester ton propre projet** : une copie d'olbap dans le laboratoire
   - [ ] Force brute sur le mot de passe, tentative de CSRF, note piégée contenant du HTML
   - [ ] Corriger ce qui cède, puis écrire le rapport (il ira dans ton portfolio)
7. **Plus tard** : parcours TryHackMe (Pre Security, puis SOC Level 1 ou Jr Penetration Tester), CTF en équipe

---

## Plus tard, si l'envie vient

- Accès en voyage : Tailscale (gratuit, appli iPhone) pour joindre olbap et Syncthing hors de la maison
- Jellyfin pour les films et la musique du disque externe
- Le terminal complet : jauge, étoile animée, météo, `/e`
- Minecraft, démo FLO
