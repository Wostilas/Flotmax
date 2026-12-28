# Flotmax

Application pédagogique de recherche opérationnelle permettant de saisir un graphe orienté, de calculer son flot maximal avec l'algorithme d'Edmonds-Karp (Ford-Fulkerson avec recherche BFS), puis de visualiser les chemins augmentants.

## Architecture

- **Backend** : Python 3.12, FastAPI, Pydantic et Uvicorn.
- **Frontend** : React, Axios et Vis Network.
- **Calcul** : matrice de capacités en mémoire ; aucune base de données n'est nécessaire pour le périmètre actuel.

## Prérequis

- Python 3.11 ou 3.12
- Node.js 20 ou plus récent et npm

## Lancement local (Windows PowerShell)

Depuis la racine du dépôt :

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn main_fastapi:app --reload --host 127.0.0.1 --port 8000
```

Dans un second terminal :

```powershell
cd frontend
npm ci
npm start
```

Le frontend utilise par défaut `http://127.0.0.1:8000`. Pour changer l'URL de l'API en local, créer `frontend/.env.local` à partir de `frontend/.env.example`.

- Interface : http://localhost:3000
- API : http://127.0.0.1:8000
- Documentation interactive : http://127.0.0.1:8000/docs
- Vérification de santé : http://127.0.0.1:8000/health

## Tests backend

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
```

## Application desktop historique (facultatif)

Le fichier racine `main.py` correspond à l'ancienne interface Tkinter. Ses dépendances sont séparées afin de ne pas alourdir le déploiement Web :

```powershell
pip install -r requirements-desktop.txt
python main.py
```

## Déploiement Render

Le fichier `render.yaml` déclare deux services :

1. **flotmax-api** : Web Service Python, racine du dépôt.
2. **flotmax-web** : Static Site React, répertoire racine `frontend`.

### Déploiement Blueprint

1. Pousser le dépôt sur GitHub.
2. Dans Render, choisir **New + → Blueprint**.
3. Connecter le dépôt `Wostilas/Flotmax` et sélectionner la branche `main`.
4. Render détectera `render.yaml` et proposera de créer les deux services.
5. Vérifier les journaux de build des deux services.
6. Tester `https://flotmax-api.onrender.com/health`, puis ouvrir l'URL du site statique.

Le domaine du frontend est autorisé par la variable `CORS_ORIGINS` du backend. L'URL de l'API côté React est définie à la compilation par `REACT_APP_API_URL` dans le Blueprint.

### Déploiement manuel

Si les services sont créés séparément, configurer :

**API (Web Service)**
- Root Directory : laisser vide
- Build Command : `pip install -r requirements.txt`
- Start Command : `uvicorn main_fastapi:app --host 0.0.0.0 --port $PORT`
- Health Check Path : `/health`
- Variable `CORS_ORIGINS` : URL exacte du frontend, par exemple `https://flotmax-web.onrender.com`, éventuellement suivie des origines locales séparées par des virgules.

**Frontend (Static Site)**
- Root Directory : `frontend`
- Build Command : `npm ci && npm run build`
- Publish Directory : `build`
- Variable de build `REACT_APP_API_URL` : URL publique de l'API, par exemple `https://flotmax-api.onrender.com`.

## Contrat API

`POST /process_data/`

```json
{
  "graph": [[0, 5], [0, 0]],
  "nodes": ["α", "ω"],
  "source": "α",
  "sink": "ω"
}
```

La matrice doit être carrée, sa taille doit correspondre au nombre de sommets (2 à 100), les noms doivent être uniques et les capacités doivent être des nombres finis positifs ou nuls. La source et le puits doivent être distincts et présents dans la liste des sommets. Les entrées invalides sont rejetées avec HTTP 422.

## Limites connues

- Les graphes et résultats sont traités en mémoire ; aucune donnée n'est persistée.
- Le service Render gratuit peut se mettre en veille après une période d'inactivité.
- React Scripts 5 (Create React App) est conservé pour limiter l'ampleur de la migration ; une migration vers Vite pourra être planifiée séparément.


## Flotmax V2

The versioned generic optimization API supports Assignment 1.0 (OR-Tools CP-SAT) and Max Flow 1.0 (the existing Edmonds–Karp implementation). See [the API v1 guide](docs/api-v1.md) and the [technical design specification](spec.md).
