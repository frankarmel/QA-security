# QA Security Platform

Plateforme de test QA sécurité — OWASP ZAP + K6 + Locust + Next.js + FastAPI + PostgreSQL.

---

## Démarrage rapide

### Prérequis
- Docker Desktop (doit être lancé)
- Node.js 18+
- Python 3.10+

---

## 1. Lancer les services Docker (PostgreSQL + ZAP)

```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO"
docker-compose up -d postgres zap
```

Vérifier que les containers tournent :
```powershell
docker ps
```

---

## 2. Lancer le Backend (FastAPI)

```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO\backend"
venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

API disponible sur : http://localhost:8000  
Documentation Swagger : http://localhost:8000/docs

---

## 3. Lancer le Frontend (Next.js)

Ouvrir un **nouveau terminal** :

```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO"
npm run dev
```

Application disponible sur : http://localhost:3000

---

## 4. K6 (Load Testing)

K6 tourne via Docker automatiquement quand tu lances un scan K6 depuis l'interface.  
Pour télécharger l'image manuellement :

```powershell
docker pull grafana/k6:latest
```

---

## 5. Locust (Load Testing)

Locust tourne en subprocess Python automatiquement depuis le backend.  
Pas besoin de le lancer manuellement.

---

## Arrêter les services

### Arrêter le backend
Dans le terminal du backend : `CTRL+C`

### Arrêter le frontend
Dans le terminal du frontend : `CTRL+C`

### Arrêter les containers Docker
```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO"
docker-compose stop
```

### Arrêter ET supprimer les containers (libère plus de mémoire)
```powershell
docker-compose down
```

> **Note :** `docker-compose down` ne supprime pas les données PostgreSQL (elles sont dans un volume persistant).

---

## Quand tu fermes ta machine / fin de journée

1. Arrêter backend : `CTRL+C` dans le terminal backend
2. Arrêter frontend : `CTRL+C` dans le terminal frontend
3. Arrêter Docker :
```powershell
docker-compose down
```
4. Fermer Docker Desktop depuis la barre des tâches (clic droit → Quit Docker Desktop)

---

## Quand tu reprends le lendemain

1. Ouvrir Docker Desktop
2. Attendre que Docker soit prêt (icône dans la barre des tâches)
3. Lancer les containers :
```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO"
docker-compose up -d postgres zap
```
4. Lancer le backend :
```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO\backend"
venv\Scripts\activate
uvicorn main:app --reload --port 8000
```
5. Lancer le frontend dans un nouveau terminal :
```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO"
npm run dev
```

---

## Pousser le code sur GitHub

### Première fois (initialiser le repo)

```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO"
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/TON_USERNAME/TON_REPO.git
git push -u origin main
```

> Remplace `TON_USERNAME` et `TON_REPO` par ton nom d'utilisateur et le nom du repo GitHub.

### Les fois suivantes

```powershell
cd "C:\Users\youdo\Documents\Development\IT\QA PRO\QA PRO"
git add .
git commit -m "Description de tes changements"
git push
```

### Vérifier l'état des fichiers modifiés

```powershell
git status
```

### Voir l'historique des commits

```powershell
git log --oneline
```

---

## Identifiants par défaut

| Service | URL | Email | Password |
|---------|-----|-------|----------|
| Application | http://localhost:3000 | admin@qaplatform.com | admin123 |
| API Swagger | http://localhost:8000/docs | — | — |
| PostgreSQL | localhost:5432 | postgres | postgres |
| ZAP API | http://localhost:8080 | — | — |

---

## Structure du projet

```
QA PRO/
├── app/                    # Frontend Next.js
├── backend/                # Backend FastAPI
│   ├── app/
│   │   ├── api/routes/     # Endpoints API
│   │   ├── services/       # ZAP, K6, Locust
│   │   └── db/             # Modèles PostgreSQL
│   └── main.py
├── components/             # Composants UI
├── lib/                    # Auth context
├── docker-compose.yml
└── README.md
```
