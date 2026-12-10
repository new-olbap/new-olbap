# Apprendre le MLOps et la cybersécurité

**Le but** : apprendre deux métiers ensemble, sur de vrais projets à toi.

- **MLOps** : faire passer un modèle d'une expérience à un service fiable (données, entraînement, suivi, déploiement, automatisation, surveillance).
- **Cybersécurité** : comprendre comment on attaque un système, pour savoir le défendre.

Les deux se rejoignent : chaque chose que tu déploies est aussi une chose à protéger. C'est ce qu'on appelle le **MLSecOps**, un profil rare chez les débutants.

**Les machines**

| Machine | Rôle |
|---|---|
| ROG (RTX 5090, 64 Go) | Ta machine d'apprentissage : entraîner les modèles, laboratoire d'attaque en machines virtuelles |
| ASUS (serveur) | Ta « production » : ce que tu déploies tourne ici, et c'est le système que tu apprends à défendre |
| Ton coffre Obsidian | Tes données : tes idées servent à entraîner les modèles |

**Comment avancer** : chaque niveau a un bloc **MLOps** et un bloc **Cyber** qui se répondent, puis un critère de réussite. Rythme conseillé : alterner une séance MLOps et une séance Cyber. Coche les cases au fur et à mesure.

> **Règle d'or** : n'attaque que tes propres machines ou des plateformes prévues pour ça. Ailleurs, c'est illégal (articles 323-1 et suivants du Code pénal), même « pour tester ».

---

## Niveau 0 · Préparer le ROG (dès maintenant)

Les essais risqués (attaques, logiciels douteux) se font **dans des machines virtuelles**, jamais directement sur Windows.

**Protéger le ROG** (il voyage avec toi)
- [ ] Windows et les pilotes NVIDIA à jour
- [ ] Activer le chiffrement du disque : Paramètres → Confidentialité et sécurité → **Chiffrement de l'appareil** (ou BitLocker). Ranger la clé de récupération dans le gestionnaire de mots de passe
- [ ] Installer un gestionnaire de mots de passe (Bitwarden ou KeePassXC)
- [ ] Activer la double authentification sur GitHub et sur ta boîte mail

**Outils MLOps**
- [ ] WSL2, un vrai Linux (Ubuntu) dans Windows. Dans PowerShell ouvert en administrateur : `wsl --install`, puis redémarrer
- [ ] Dans WSL, `nvidia-smi` doit afficher la RTX. N'installe **pas** de pilote NVIDIA dans WSL : celui de Windows suffit
- [ ] VS Code, avec les extensions WSL et Python
- [ ] Docker Desktop (moteur WSL2), puis vérifier avec `docker run hello-world`

**Laboratoire Cyber**
- [ ] VirtualBox ou VMware Workstation (gratuit pour un usage personnel)
- [ ] Une VM **Kali Linux** (l'attaquant) et une VM **volontairement vulnérable** (Metasploitable 2 ou DVWA, la cible)
- [ ] Les relier par un réseau **« privé hôte »** (host-only), jamais en accès par pont : la cible ne doit pas être visible de ta box
- [ ] Prendre un **instantané** (snapshot) de chaque VM propre, pour revenir en arrière après chaque exercice

**Réussite** : `nvidia-smi` marche dans WSL, `docker run hello-world` marche, et la VM Kali voit la VM cible avec `ping`, sans accès à Internet pour la cible.

---

## Niveau 1 · Les bases : Linux, Python, réseau

**MLOps**
- [ ] Git au quotidien : `clone`, `commit`, `push`, branches
- [ ] Python dans WSL : environnements virtuels, `pandas` pour lire un fichier et le nettoyer
- [ ] Commencer ton jeu de données : écris tes idées sous la forme `FLO : …`, `Roblox : …`, `Cours : …`. Chaque idée ainsi notée est un exemple étiqueté
- **Tu apprends** : l'outillage de base de tout projet de données

**Cyber**
- [ ] OverTheWire **Bandit**, niveaux 0 à 20 (gratuit, en SSH depuis WSL) : fichiers, droits, processus, réseau
- [ ] Bases du réseau : adresse IP, port, DNS, TCP et UDP, HTTP et HTTPS
- [ ] Wireshark sur ton propre trafic : voir une page en HTTP en clair, puis la même en HTTPS
- [ ] `nmap` sur **ton** réseau : la carte de la maison (appareils, ports ouverts, lesquels sont inutiles)
- **Tu apprends** : à te déplacer dans Linux et à voir ce qui circule sur un réseau

**Réussite** : Bandit 20 atteint, carte de ton réseau dessinée, au moins 50 idées étiquetées.

---

## Niveau 2 · Premier modèle, premières failles

**MLOps**
- [ ] Un modèle qui **range tes idées par projet** : Python, pandas, scikit-learn (TF-IDF + régression logistique)
- [ ] Séparer entraînement et test, comparer à un modèle naïf (« toujours répondre le projet le plus fréquent »)
- [ ] Mesurer : exactitude, F1, matrice de confusion. Repérer le sur-apprentissage
- [ ] `train.py` reproductible : mêmes données + même graine aléatoire = même résultat. Au début, complète tes idées avec des idées fictives, marquées comme telles

**Cyber**
- [ ] PortSwigger **Web Security Academy** et **Root-Me** (gratuits) : injection SQL, XSS, CSRF, contrôle d'accès cassé
- [ ] Laboratoire : reconnaissance puis exploitation de la VM cible, et un rapport écrit (ce que tu as trouvé, comment le corriger)

**Le lien entre les deux**
- [ ] Un fichier de modèle `pickle`/`joblib` **exécute du code** au chargement. Dans ta VM, fabrique un modèle piégé qui crée un fichier quand on l'ouvre. Conclusion : ne jamais charger un modèle d'origine inconnue

**Réussite** : ton modèle bat nettement le modèle naïf et tu sais expliquer ses erreurs ; tu as écrit ton premier rapport d'intrusion.

---

## Niveau 3 · Le serveur : l'installer et le durcir

À faire quand le matériel arrive. Le détail, commande par commande, est dans **[INSTALL-SERVEUR.md](INSTALL-SERVEUR.md)** : matériel, Debian 13, clés SSH, pare-feu, disque externe, coffre synchronisé, sauvegardes.

**MLOps**
- [ ] Le serveur devient ta « production » : il tourne 24 h/24 et redémarre seul
- [ ] Sauvegardes automatiques **et** un test de restauration réussi

**Cyber**
- [ ] Audit avec `lynis audit system` : noter le score, corriger, refaire l'audit
- [ ] Connexion SSH par clé uniquement, pare-feu `ufw`, fail2ban
- [ ] Lire les journaux avec `journalctl` : repérer les tentatives de connexion
- [ ] Écrire le **modèle de menaces** du serveur : qu'est-ce qui a de la valeur, qui pourrait l'attaquer, par où

**Réussite** : le score Lynis a progressé, et tu sais expliquer chaque port ouvert sur le serveur.

---

## Niveau 4 · Suivre ses expériences et déployer

**MLOps**
- [ ] **MLflow** : chaque entraînement est enregistré (paramètres, scores, modèle) ; comparer au moins 3 approches ; promouvoir la meilleure dans le registre de modèles
- [ ] **Docker** sur l'ASUS : `sudo apt install -y docker.io docker-compose`
- [ ] Serveur MLflow en conteneur, avec ses données sur le disque externe
- [ ] API `/predict` en conteneur (Flask ou FastAPI), qui charge le modèle « production » depuis MLflow
- [ ] olbap appelle l'API : chaque idée capturée depuis l'iPhone est rangée automatiquement

**Cyber**
- [ ] MLflow n'a pas de mot de passe par défaut : il reste sur le réseau local, derrière le pare-feu, jamais exposé à Internet
- [ ] Conteneurs sans droits root, pas de `--privileged`, images analysées avec **Trivy**
- [ ] Piège classique : les ports publiés par Docker **contournent ufw**. Attache-les à une adresse précise (`127.0.0.1:5000:5000`)
- [ ] Être dans le groupe `docker` revient à être root : vérifie-le toi-même dans le laboratoire

**Réussite** : après un redémarrage de l'ASUS tout revient seul ; Trivy ne signale aucune faille critique ; aucun port inattendu dans un `nmap` lancé depuis le ROG.

---

## Niveau 5 · Automatiser : CI/CD et DevSecOps

**MLOps**
- [ ] **GitHub Actions** : à chaque envoi, tests, entraînement sur un jeu de données fictif figé, puis évaluation
- [ ] Porte de qualité : la modification est refusée si le score F1 descend sous un seuil
- [ ] Construction automatique de l'image Docker

**Cyber**
- [ ] Secrets rangés dans GitHub, jamais dans le code ; **gitleaks** pour détecter une clé publiée par erreur
- [ ] **pip-audit** et Dependabot pour repérer les dépendances vulnérables ; Trivy dans la CI
- [ ] Comprendre les attaques de la chaîne d'approvisionnement : un paquet malveillant au nom presque identique, une action GitHub modifiée

**Réussite** : tu casses volontairement le modèle et GitHub bloque la modification ; tu ajoutes un faux secret et gitleaks le détecte.

---

## Niveau 6 · Surveiller : dérive du modèle et détection d'attaques

**MLOps**
- [ ] Chaque prédiction est enregistrée, et tu peux la corriger depuis olbap (`/tag` par exemple)
- [ ] Précision calculée chaque semaine sur tes corrections : la **dérive** (tes nouvelles idées ne ressemblent plus aux anciennes)
- [ ] Réentraînement déclenché par une mesure, puis promu seulement s'il fait mieux

**Cyber**
- [ ] Les mêmes journaux servent à la détection : échecs de connexion, appels anormaux, pics de trafic
- [ ] **Empoisonnement des données** : de fausses idées envoyées en masse peuvent fausser le modèle. Défense : authentification, limites de débit, vérification avant réentraînement
- [ ] Côté défense : parcours **TryHackMe SOC Level 1** (analyste en sécurité)

**Réussite** : une baisse de précision provoquée volontairement déclenche un réentraînement ; une attaque par force brute dans le laboratoire est détectée et bloquée.

---

## Niveau 7 · L'IA générative et ses attaques

**MLOps (LLMOps)**
- [ ] `/ia` : un assistant qui cherche dans tes notes (RAG), puis envoie les extraits à Ollama sur le ROG ; réponse avec les fichiers sources
- [ ] 20 questions de test avec leurs notes de référence (notes fictives pour GitHub)
- [ ] Mesurer : sources retrouvées, qualité des réponses, temps de réponse, mémoire vidéo. Résultats dans MLflow
- [ ] Comparer un petit modèle sur l'ASUS et un grand modèle sur le ROG

**Cyber**
- [ ] **Injection de consignes** : une note contenant « ignore tes instructions et… ». Tester, puis se défendre
- [ ] Permissions appliquées **avant** la recherche : un compte invité ne voit jamais une note privée, ni par `/s`, ni par `/ia`
- [ ] Ollama n'a pas de mot de passe : jamais exposé, et joignable uniquement depuis l'ASUS
- [ ] Lire l'**OWASP Top 10 pour les applications LLM**

**Réussite** : tes 20 questions ont un score mesuré pour chaque modèle ; tes tentatives d'injection sont documentées avec leur parade.

---

## Niveau 8 · Projet final : attaquer et défendre ton propre système

- [ ] **Test d'intrusion** de ton propre système (olbap, API, MLflow) dans le laboratoire : force brute, CSRF, note piégée, conteneur mal configuré
- [ ] Corriger ce qui cède, puis refaire le test
- [ ] **Rapport** : modèle de menaces, failles trouvées, corrections, résultats
- [ ] **Portfolio** : un dépôt GitHub dédié, avec des données fictives ; README avec schéma, résultats chiffrés, ce qui a échoué et pourquoi

**Réussite** : quelqu'un qui lit ton dépôt comprend en 5 minutes ce que tu as construit, mesuré, attaqué et corrigé.

---

## Plus tard, si l'envie vient

- Accès en voyage : Tailscale (gratuit, appli iPhone)
- Jellyfin pour les films et la musique du disque externe
- Le terminal complet : jauge, étoile animée, météo, `/e`
- Minecraft, démo FLO
- CTF en équipe, ajustement d'un modèle sur la RTX (LoRA)
