# Guide – Blocs 1 et 2

Objectif à la fin de ces deux blocs : ton poste est installé par Ansible, l'API TaskFlow tourne dans Docker avec Redis, et le code est sur GitHub.

Durée estimée : 1h pour le bloc 1, 1h30 pour le bloc 2.

---

## Bloc 1 – Installer WSL2 et lancer le playbook Ansible

### 1.1 Installer Ubuntu sous WSL2 (Windows)

Ouvre **PowerShell en administrateur** (clic droit, « Exécuter en tant qu'administrateur ») :

```powershell
wsl --install -d Ubuntu-24.04
```

Redémarre le PC quand Windows le demande. Au redémarrage, Ubuntu s'ouvre et te demande un **nom d'utilisateur** et un **mot de passe**. Retiens bien ce mot de passe : c'est ton mot de passe `sudo`, Ansible te le demandera.

Vérifie dans PowerShell que c'est bien la version 2 :

```powershell
wsl -l -v
```

La colonne VERSION doit afficher `2`.

### 1.2 Relier VS Code à Ubuntu

Dans VS Code, installe l'extension **WSL** (éditeur : Microsoft). Ensuite, depuis le terminal Ubuntu, la commande `code .` ouvre VS Code directement dans Ubuntu.

### 1.3 Installer Ansible et Git

Dans le terminal **Ubuntu** :

```bash
sudo apt update && sudo apt install -y ansible git unzip
ansible --version
```

### 1.4 Récupérer le projet

Le zip est dans ton dossier Téléchargements de Windows. Windows est visible depuis Ubuntu sous `/mnt/c`. Remplace `TON_NOM_WINDOWS` par ton nom d'utilisateur Windows :

```bash
cp /mnt/c/Users/TON_NOM_WINDOWS/Downloads/taskflow.zip ~
cd ~ && unzip taskflow.zip && cd taskflow
code .
```

Pourquoi copier dans `~` plutôt que travailler dans `/mnt/c` : le système de fichiers Linux est beaucoup plus rapide pour Docker et Git, et les permissions Linux y fonctionnent normalement.

### 1.5 Lancer le playbook

```bash
cd ~/taskflow/ansible
ansible-playbook bootstrap.yml -K
```

`-K` demande ton mot de passe sudo (`become: true` dans le playbook). Compte 5 à 10 minutes. À la fin, tu dois voir les versions de Docker, kubectl, Helm, kind, Terraform et Trivy, puis un récapitulatif avec `failed=0`.

**Relance-le une deuxième fois** et compare le récapitulatif : presque tout est en `ok`, rien en `changed`. C'est l'**idempotence**. Fais une capture d'écran des deux récapitulatifs : c'est une très bonne illustration pour l'entretien.

### 1.6 Utiliser Docker sans sudo

Le playbook t'a ajouté au groupe `docker`, mais ce groupe n'est pris en compte qu'à la prochaine connexion. Dans PowerShell :

```powershell
wsl --shutdown
```

Rouvre Ubuntu, puis :

```bash
docker run hello-world
```

### 1.7 Mettre le code sur GitHub

Configure Git et crée une clé SSH :

```bash
git config --global user.name "Youcef-Amine Taleb"
git config --global user.email "ton-email@exemple.com"
ssh-keygen -t ed25519 -C "ton-email@exemple.com"   # Entrée à chaque question
cat ~/.ssh/id_ed25519.pub
```

Copie la ligne affichée dans GitHub : **Settings → SSH and GPG keys → New SSH key**. Teste :

```bash
ssh -T git@github.com
```

Sur GitHub, crée un dépôt **public** nommé `taskflow`, **vide** (sans README ni .gitignore). Puis :

```bash
cd ~/taskflow
git init -b main
git add .
git commit -m "feat: bootstrap Ansible et API TaskFlow"
git remote add origin git@github.com:JoeTLBLearning/taskflow.git
git push -u origin main
```

### Si ça coince (bloc 1)

| Symptôme | Cause probable | Solution |
|---|---|---|
| `System has not been booted with systemd` | systemd désactivé dans WSL | Ajoute `[boot]` puis `systemd=true` dans `/etc/wsl.conf`, puis `wsl --shutdown` |
| `permission denied ... docker.sock` | Groupe docker pas encore pris en compte | `wsl --shutdown` puis rouvrir Ubuntu |
| Erreur sur `deb822_repository` | `python3-debian` absent | `sudo apt install -y python3-debian`, puis relancer |
| Le playbook échoue en plein milieu | Coupure réseau, dépôt lent | Relance-le : il reprend sans refaire ce qui est fait |

---

## Bloc 2 – L'API TaskFlow, les tests et Docker

### 2.1 Lancer les tests en local

```bash
cd ~/taskflow
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check .
pytest -v
```

Résultat attendu : `7 passed`.

### 2.2 Lancer l'API et Redis avec Docker Compose

```bash
cp .env.example .env
nano .env            # change le mot de passe, puis Ctrl+O, Entrée, Ctrl+X
docker compose up -d --build
docker compose ps    # les deux services doivent être "healthy"
```

### 2.3 Tester l'API

```bash
curl localhost:8000/health
curl localhost:8000/ready
curl -X POST localhost:8000/tasks -H "Content-Type: application/json" -d '{"title": "Préparer l entretien"}'
curl -s localhost:8000/tasks | jq
curl -s localhost:8000/metrics | grep taskflow
```

Ouvre aussi **http://localhost:8000/docs** dans ton navigateur Windows : FastAPI génère une documentation interactive (Swagger).

### 2.4 Voir la différence entre liveness et readiness

```bash
docker compose stop redis
curl -i localhost:8000/health   # 200 : le processus est vivant
curl -i localhost:8000/ready    # 503 : il ne peut pas servir de trafic
docker compose start redis
```

C'est exactement ce que Kubernetes utilisera au bloc 5 : si `/ready` répond 503, le pod ne reçoit plus de trafic, sans être redémarré.

### 2.5 Vérifier l'image

```bash
docker images taskflow-api             # taille de l'image
docker compose exec api whoami         # doit afficher appuser, pas root
trivy image --severity HIGH,CRITICAL taskflow-api:local
docker compose logs api --tail 20
```

Note le nombre de vulnérabilités HIGH et CRITICAL trouvées par Trivy : on en reparlera au bloc 3, quand le scan sera dans le pipeline.

### 2.6 Arrêter et sauvegarder

```bash
docker compose down        # ajoute -v pour supprimer aussi les données Redis
git status                 # .env et .venv ne doivent PAS apparaître
```

---

## Questions d'entretien sur les blocs 1 et 2

Essaie d'y répondre à voix haute avant de lire les réponses.

1. **Qu'est-ce que l'idempotence et comment l'as-tu vérifiée ?**
   Relancer le playbook ne change rien si la machine est déjà dans l'état voulu. Je l'ai vérifié en le lançant deux fois : la deuxième fois, aucune tâche en `changed`.

2. **Pourquoi des rôles Ansible plutôt qu'un seul gros playbook ?**
   Chaque rôle a une responsabilité (Docker, outils Kubernetes, Terraform, Trivy). On peut les réutiliser, par exemple le rôle `docker` pour une VM sur AWS, et les tester séparément.

3. **À quoi sert `signed_by` dans les dépôts APT ?**
   À vérifier avec une clé GPG que les paquets viennent bien de l'éditeur officiel et n'ont pas été modifiés.

4. **Pourquoi `/health` et `/ready` sont-ils différents ?**
   `/health` dit seulement que le processus répond (liveness). `/ready` vérifie aussi Redis (readiness). Si Redis tombe, redémarrer l'API ne servirait à rien : il faut juste arrêter de lui envoyer du trafic.

5. **Pourquoi un build multi-stage et un utilisateur non-root ?**
   Le multi-stage donne une image finale plus petite, sans les outils de build, donc avec moins de failles potentielles. Le non-root limite les dégâts si l'application est compromise.

6. **Comment le mot de passe Redis arrive-t-il dans le conteneur sans être dans Git ?**
   Il est dans `.env`, exclu par `.gitignore`. Compose le lit et le passe en variable d'environnement. Sur Kubernetes, ce sera un Secret.

7. **Pourquoi `fakeredis` dans les tests ?**
   Les tests unitaires ne doivent dépendre d'aucun service extérieur : ils sont rapides, reproductibles et tournent tels quels dans la CI.
