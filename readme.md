# Flotmax - Guide de démarrage

Ce document explique comment démarrer l'environnement backend (FastAPI) et frontend (React) du projet Flotmax.

---

## ✅ Prérequis

- Python 3.x installé
- Environnement virtuel Python (`venv`)
- Node.js et npm installés (pour le frontend)
- Uvicorn installé (`pip install uvicorn`)

---

## ⚙️ 1. Activation de l’environnement virtuel Python

```bash
cd C:\Users\Wost\flotmax\venv\Scripts
activate
```

Une fois activé, tu verras `(venv)` dans le terminal.

---

## 📁 2. Retour à la racine du projet

```bash
cd ../../
```

---

## 🚀 3. Lancer le backend FastAPI

```bash
uvicorn main_fastapi:app --reload
```

- `main_fastapi` : nom du fichier Python (sans `.py`)
- `app` : nom de l'instance FastAPI dans ce fichier
- `--reload` : permet de recharger automatiquement le serveur lors de changements de code

Accès : [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## 🌐 4. Lancer le frontend React

Dans **un nouveau terminal**, lance :

```bash
cd C:\Users\Wost\flotmax\frontend
npm start
```

⚠️ Si le dossier `frontend` n’existe pas, crée-le ou vérifie son emplacement.

---

## 🧪 Résumé des commandes

```bash
# Terminal 1 : Backend
    cd C:\Users\Wost\flotmax\venv\Scripts
    activate
    cd ../../
ou
    cd C:\Users\Wost\flotmax
    venv\Scripts\activate

uvicorn main_fastapi:app --reload

# Terminal 2 : Frontend
cd C:\Users\Wost\flotmax\frontend
npm start
```

---

## 📌 Notes complémentaires

- Installe les dépendances Python si nécessaire :

  ```bash
  pip install -r requirements.txt
  ```

- Installe les dépendances React :

  ```bash
  cd frontend
  npm install
  ```

---

## 📅 Dernière mise à jour : 03 juillet 2025

---
