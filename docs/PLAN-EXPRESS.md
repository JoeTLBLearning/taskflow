# Plan express – dimanche soir

Le temps est court, donc on change l'ordre : **on commence par le pipeline CI**, parce qu'il tourne sur les serveurs de GitHub. Il ne demande ni WSL, ni Docker sur ton PC, et il couvre ta lacune principale (le CI/CD).

| Heure | Étape | Indispensable ? |
|---|---|---|
| 19h30 – 20h00 | 1. Publier le projet sur GitHub depuis Windows | Oui |
| 20h00 – 20h45 | 2. Faire passer le pipeline au vert, puis la démo « pipeline rouge → vert » | Oui |
| 20h45 – 22h30 | 3. WSL, Ansible et Docker Compose en local (guide, blocs 1 et 2) | Bonus |
| 22h30 | Stop. Lecture de la fiche Linux au calme, puis dodo avant 23h30 | Oui |

Si l'étape 3 bloque, **ce n'est pas grave** : le pipeline vert sur GitHub suffit pour la démo de lundi.

---

## Étape 1 – Publier sur GitHub (sans WSL)

1. Dans **PowerShell**, vérifie que Git est installé :
   ```powershell
   git --version
   ```
   S'il ne l'est pas :
   ```powershell
   winget install --id Git.Git -e
   ```
   Puis ferme et rouvre VS Code.
2. Dézippe `taskflow.zip`, par exemple dans `C:\Users\TON_NOM\taskflow`.
3. Dans VS Code : **Fichier → Ouvrir le dossier** → `taskflow`.
4. Onglet **Source Control** (icône des branches à gauche) → **Publish to GitHub** → choisis **public**, nom `taskflow`. VS Code te connecte à GitHub par le navigateur.

Si VS Code propose plutôt « Initialize Repository », clique dessus, puis fais un commit (message : `feat: API TaskFlow, Docker et pipeline CI`), et enfin « Publish Branch ».

## Étape 2 – Le pipeline CI

1. Sur GitHub, ouvre ton dépôt, puis l'onglet **Actions**. Le workflow **CI** s'est lancé tout seul avec ton push.
2. Il contient deux jobs :
   - **Lint et tests** : ruff puis pytest (7 tests) ;
   - **Build, scan Trivy et push** : build de l'image, rapport Trivy, barrière de sécurité, puis push dans `ghcr.io/joetlblearning/taskflow`.
3. Quand tout est vert, va sur ton profil GitHub, onglet **Packages** : l'image `taskflow` y est, avec deux tags (le SHA du commit et `latest`).
4. Fais des **captures d'écran** : le pipeline vert, le détail des étapes, le rapport Trivy, le package. Elles te serviront de plan B si la démo en direct pose problème lundi.

### La démo « pipeline rouge → vert » (10 minutes, très parlante en entretien)

1. Dans `tests/test_api.py`, remplace `{"status": "ok"}` par `{"status": "KO"}` dans `test_health`.
2. Commit et push depuis VS Code (message : `test: casser volontairement un test`).
3. Dans Actions : le job « Lint et tests » est **rouge**, et le job de build **ne s'est pas lancé**. Aucune image cassée n'a été publiée.
4. Remets `"ok"`, commit (`fix: corriger le test`), push : tout repasse au vert.

Pendant l'entretien, tu peux le raconter ainsi : « Le pipeline bloque toute image si un test échoue. Je l'ai vérifié en cassant volontairement un test. »

### Si le pipeline est rouge sans que tu l'aies voulu

Clique sur le job rouge, puis sur l'étape en erreur, et copie-moi les 20 dernières lignes du log. On corrige ensemble.

## Étape 3 – En local avec WSL (bonus)

Suis `docs/GUIDE.md`, blocs 1 et 2, avec une seule différence : au lieu de copier le zip (étape 1.4), clone ton dépôt directement dans Ubuntu :

```bash
cd ~ && git clone https://github.com/JoeTLBLearning/taskflow.git && cd taskflow
```

Dans ce cas, saute l'étape 1.7 (GitHub est déjà fait) : tu continueras à commiter depuis VS Code sous Windows.

---

## Lundi matin

| Heure | Quoi |
|---|---|
| 8h30 – 9h30 | Fiche Linux puis QCM Linux (dans ton document de préparation) |
| 9h30 – 10h30 | Questions techniques probables, à voix haute |
| 10h30 – 11h30 | Présentation du projet à voix haute 3 fois (5 min), avec le pipeline ouvert |
| 11h30 – 12h00 | Dernières captures d'écran. Plus aucune modification du code après 12h. |
| 14h15 | Ouvrir l'onglet Actions, le package GHCR, le README et le schéma |
