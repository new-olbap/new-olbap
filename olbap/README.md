# olbap

Mon serveur personnel et son terminal web : capturer une idée, retrouver une note, et plus tard interroger mon IA locale, ouvrir mes médias et suivre l'état du serveur.

**Version actuelle : V1, la boîte à idées** (`/info`, `/i`, `/s`).

> **Nouveau cap (décembre 2026)** : olbap reste l'outil de capture et de recherche depuis l'iPhone. Le coffre se synchronise avec le ROG grâce à Syncthing (le partage Samba devient facultatif), et la suite est un parcours **MLOps et cybersécurité** : [FEUILLE-DE-ROUTE.md](FEUILLE-DE-ROUTE.md). L'installation du serveur est détaillée dans [INSTALL-SERVEUR.md](INSTALL-SERVEUR.md). Les mentions V2 à V5 ci-dessous correspondent à l'ancien plan.

## Les deux machines

```
        téléphone / PC (navigateur)
                  │  http://IP-ASUS:8080  (réseau local ; VPN en V4)
                  ▼
┌──────────── ASUS · Linux · toujours allumé ────────────┐
│ olbap  (Python, Flask + waitress, service systemd)     │
│   /i ── écrit ──► /srv/olbap/vault/Idées.md           │
│   /s ── lit ────► /srv/olbap/vault/**/*.md            │
│ Samba  \\IP-ASUS\olbap ──► le même dossier            │
│ V2 : /e, disque 4 To, Jellyfin, sauvegardes           │
└───────────────┬────────────────────────────────────────┘
                │ V3 : question + extraits de notes (réseau privé)
                ▼
┌──────────── ROG · Windows · parfois éteint ────────────┐
│ Ollama (RTX 5090, 24 Go) : génère les réponses de /ia │
│ Obsidian : ouvre \\IP-ASUS\olbap comme coffre          │
└────────────────────────────────────────────────────────┘
```

L'ASUS garde tout ce qui doit marcher en permanence : les notes, la recherche et les médias. Le ROG ne fournit que de la puissance de calcul. S'il est éteint, seule `/ia` s'arrête.

| Situation | `/i` | `/s` | `/ia` (V3) | Jellyfin (V2) |
|---|---|---|---|---|
| Maison, ROG allumé | oui | oui | oui | oui |
| Maison, ROG éteint | oui | oui | non, l'interface l'indique | oui |
| Voyage avec VPN (V4) | oui | oui | si le ROG est joignable | oui |
| Voyage sans connexion | non : écris dans ta copie locale | dans Obsidian | Ollama sur le ROG | fichiers copiés |

Hors ligne, n'écris pas directement dans `Idées.md` sur ta copie : mets tes idées dans une note séparée (`Voyage-2027-01.md`, par exemple), puis recopie-la dans le coffre à ton retour. Ainsi, aucune modification ne peut en écraser une autre. Un outil de synchronisation qui garde les conflits, comme Syncthing, viendra plus tard.

## Les fichiers

```
olbap/
├── app.py              serveur web : mot de passe, routes, une fonction par commande
├── notes.py            le coffre : ajouter une idée, lire les dernières, chercher (sans Flask)
├── templates/index.html
├── static/olbap.css    couleurs phénix, typographie de terminal
├── static/olbap.js     suggestions, clavier, historique, affichage des résultats
├── test_olbap.py       tests automatiques
├── requirements.txt    flask, waitress
└── deploy/             service systemd, configuration, partage Samba
```

## Les choix techniques

- **Flask** reçoit les requêtes du navigateur. **waitress** sert l'application en production : il est écrit en Python pur et fonctionne aussi bien sous Linux que sous Windows. Le serveur intégré à Flask est réservé au développement.
- **Une ligne = une donnée.** `app.py` découpe `/i texte` en un nom (`/i`) et un argument (`texte`), puis appelle la fonction Python associée dans `HANDLERS`. Une commande inconnue est refusée. Aucun shell n'est jamais lancé.
- **Une idée n'est confirmée qu'une fois écrite sur le disque.** `notes.add_idea` ajoute la ligne à la fin du fichier puis appelle `fsync`, ce qui force l'écriture physique. Le message « idée enregistrée » n'est envoyé qu'après. En cas d'échec, le texte est remis dans le champ de saisie pour ne pas le perdre.
- **Recherche simple et mesurable.** Le moteur parcourt les fichiers `.md` et garde ceux qui contiennent tous les mots, sans tenir compte des accents ni des majuscules. Le chemin du fichier compte aussi. Les dossiers cachés comme `.obsidian` sont ignorés. Pas d'index : avec quelques milliers de notes, c'est instantané, et la même fonction servira de base à `/ia`.
- **Sécurité dès la V1.** Un mot de passe est demandé par le navigateur (authentification HTTP Basic). Le serveur n'accepte que du JSON, ce qui empêche un autre site d'envoyer une commande à ta place (attaque CSRF). Une politique CSP interdit tout script externe. Le JavaScript affiche le texte reçu avec `textContent`, jamais `innerHTML`, pour qu'une note ne puisse pas injecter de code dans la page. Le service tourne sous un utilisateur dédié `olbap` qui ne peut écrire que dans le coffre (`ProtectSystem=strict`).
- **Limite connue.** Sans HTTPS, le mot de passe circule en clair sur le Wi-Fi de la maison. HTTPS arrive en V4, avec le VPN. D'ici là, n'ouvre jamais le port 8080 sur Internet depuis la box.

## Où sont réellement les données

| Donnée | Emplacement | Sur quel disque |
|---|---|---|
| Tes idées | `/srv/olbap/vault/Idées.md`, un fichier texte | disque interne de l'ASUS |
| Tes notes | `/srv/olbap/vault/**` | disque interne de l'ASUS |
| Mot de passe et chemins | `/etc/olbap/olbap.env` | ASUS, lisible par root uniquement |
| Historique des commandes (↑) | `localStorage` du navigateur | chaque téléphone ou PC, séparément |

Il n'y a pas de base de données. Obsidian sous Windows ouvre directement ce dossier par le partage Samba. Les sauvegardes arrivent en V2.

## Essayer maintenant sur ton PC Windows, puis depuis le téléphone

Rien ne tourne tant que tu n'as pas lancé olbap sur une machine de la maison. Le code sur GitHub ne suffit pas.

**1. Installer Python et Git** (une seule fois). Ouvre PowerShell, puis ferme-le et rouvre-le après l'installation :

```powershell
winget install -e --id Python.Python.3.13
winget install -e --id Git.Git
```

**2. Récupérer et préparer olbap** (une seule fois) :

```powershell
cd $HOME
git clone -b claude/olbap-personal-server-jq1xgd https://github.com/new-olbap/new-olbap
cd new-olbap\olbap
py -m venv .venv
.venv\Scripts\Activate.ps1          # si PowerShell refuse : Set-ExecutionPolicy -Scope CurrentUser RemoteSigned, puis recommence
pip install -r requirements.txt
mkdir C:\olbap-coffre
```

**3. Lancer olbap** (à chaque fois) :

```powershell
cd $HOME\new-olbap\olbap
.venv\Scripts\Activate.ps1
$env:OLBAP_VAULT="C:\olbap-coffre"; $env:OLBAP_PASSWORD="dev"; python app.py
```

Le terminal affiche les deux adresses à utiliser. Laisse cette fenêtre ouverte : la fermer arrête olbap.
Si Windows demande d'autoriser Python dans le pare-feu, coche **Réseaux privés** puis valide.

**4. Tester sur le PC** : ouvre `http://localhost:8080`. N'importe quel nom d'utilisateur convient ; le mot de passe est `dev`.

**5. Tester sur le téléphone** : connecte-le **au même Wi-Fi**, pas en 4G/5G. Tape **à la main** l'adresse affichée, par exemple `http://192.168.1.42:8080`, en commençant bien par `http://` et non `https://`. Si le navigateur affiche « site non sécurisé », choisis « Continuer vers le site » : c'est normal tant que HTTPS n'est pas installé (V4).

**Si le téléphone n'arrive pas à se connecter :**

| Symptôme | Cause probable | Solution |
|---|---|---|
| Ça ne marche pas non plus sur le PC (`localhost`) | olbap n'est pas lancé | Regarde le message d'erreur dans PowerShell |
| Ça marche sur le PC mais pas sur le téléphone | pare-feu Windows | Dans PowerShell **ouvert en administrateur** : `New-NetFirewallRule -DisplayName "olbap" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Private` |
| Toujours bloqué | le Wi-Fi du PC est réglé en réseau « Public » | Paramètres → Réseau et Internet → ton Wi-Fi → Type de profil réseau : **Privé** |
| Toujours bloqué | le téléphone est sur le Wi-Fi invité de la box, qui isole les appareils | Connecte-le au Wi-Fi principal |
| La page ne charge pas | adresse en `https://`, ou `0.0.0.0` tapé | Tape exactement `http://IP:8080` |

**Lancer les tests :** `python -m unittest -v`. Sous Linux, remplace `.venv\Scripts\Activate.ps1` par `. .venv/bin/activate` et définis les variables ainsi : `OLBAP_VAULT=~/olbap-coffre OLBAP_PASSWORD=dev python app.py`.

## Installer sur l'ASUS

**0. Vérifie d'abord la machine.** Les commandes ci-dessous supposent Debian, Ubuntu ou Mint (`apt`). Envoie-moi le résultat de ces commandes si ta distribution est différente :

```bash
cat /etc/os-release; free -h; lscpu | grep -E 'Model name|^CPU\(s\)'; lsblk -f; hostname -I; timedatectl
```

**1. Prépare un ordinateur portable pour servir de serveur.**

```bash
sudo timedatectl set-timezone Europe/Paris           # les idées sont datées à l'heure du serveur
sudo sed -i 's/^#\?HandleLidSwitch=.*/HandleLidSwitch=ignore/' /etc/systemd/logind.conf
sudo sed -i 's/^#\?HandleLidSwitchExternalPower=.*/HandleLidSwitchExternalPower=ignore/' /etc/systemd/logind.conf
sudo systemctl restart systemd-logind                # l'écran peut se refermer sans mettre l'ASUS en veille
```

Dans l'interface de ta box, réserve une adresse IP fixe à l'ASUS (bail DHCP statique) pour que l'adresse ne change pas.

**2. Installe les paquets, puis crée l'utilisateur de service et le coffre.**

```bash
sudo apt update && sudo apt install -y git python3-venv samba
sudo useradd --system --home-dir /srv/olbap --shell /usr/sbin/nologin olbap
sudo mkdir -p /srv/olbap/vault/{Projets/FLO,Projets/Roblox,Cours,Serveur}
sudo chown -R olbap:olbap /srv/olbap && sudo chmod -R 2770 /srv/olbap
sudo usermod -aG olbap $USER        # ton compte peut lire le coffre (reconnecte-toi)
```

**3. Installe le code.**

```bash
sudo git clone -b claude/olbap-personal-server-jq1xgd https://github.com/new-olbap/new-olbap /opt/olbap
sudo python3 -m venv /opt/olbap/olbap/.venv
sudo /opt/olbap/olbap/.venv/bin/pip install -r /opt/olbap/olbap/requirements.txt
```

**4. Configure olbap et lance le service.**

```bash
sudo mkdir -p /etc/olbap
sudo cp /opt/olbap/olbap/deploy/olbap.env.example /etc/olbap/olbap.env
sudo nano /etc/olbap/olbap.env                       # choisis un vrai mot de passe
sudo chmod 600 /etc/olbap/olbap.env
sudo cp /opt/olbap/olbap/deploy/olbap.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now olbap
systemctl status olbap                               # « active (running) » attendu
```

**5. Partage le coffre avec Windows.**

```bash
sed "s/TON_UTILISATEUR/$USER/" /opt/olbap/olbap/deploy/smb-olbap.conf | sudo tee -a /etc/samba/smb.conf
sudo smbpasswd -a $USER                              # mot de passe utilisé par Windows
sudo systemctl restart smbd
# Seulement si le pare-feu ufw est actif (sudo ufw status) :
sudo ufw allow from 192.168.0.0/16 to any port 8080 proto tcp
sudo ufw allow from 192.168.0.0/16 to any app Samba
```

Sous Windows, ouvre l'Explorateur de fichiers, clique sur « Ce PC », puis sur « Connecter un lecteur réseau ». Indique `\\IP-ASUS\olbap` et ton utilisateur Linux. Dans Obsidian, choisis ensuite « Ouvrir un dossier comme coffre » et sélectionne ce lecteur.

**Mettre à jour :** `sudo git -C /opt/olbap pull && sudo systemctl restart olbap`.

**Dépanner :** `journalctl -u olbap -n 50` affiche les erreurs du serveur. Si tu vois `OLBAP_VAULT doit pointer…`, vérifie `/etc/olbap/olbap.env`. Si tu vois `Permission denied`, lance `ls -l /srv/olbap/vault` : les fichiers doivent appartenir à `olbap`.

## Vérification de la V1

1. Sur ton téléphone, connecté au Wi-Fi de la maison, ouvre `http://IP-ASUS:8080` et saisis ton mot de passe.
2. Tape `/` : au maximum trois suggestions apparaissent. Touches-en une.
3. Tape `/i FLO : tester une relance automatique trois jours après un devis`. Le message « idée enregistrée dans Idées.md » doit apparaître en ambre.
4. Tape `/s relance devis` : tu dois voir `Idées.md:` suivi d'un numéro de ligne, puis l'extrait.
5. Sous Windows, dans Obsidian, ouvre `Idées.md` : l'idée y figure avec sa date. Si elle n'apparaît pas tout de suite, change de note puis reviens : Obsidian détecte parfois les changements avec un léger retard sur un partage réseau.
6. Dans Obsidian, ajoute à la main une ligne `- test Obsidian`, puis tape `/i` sur le téléphone : elle apparaît dans la liste.
7. Redémarre l'ASUS avec `sudo reboot`, sans ouvrir de session ensuite. Recharge la page sur le téléphone, puis tape `/i` : les deux idées sont toujours là.

Si ces sept étapes passent, la V1 est validée et tu peux passer à la V2.
