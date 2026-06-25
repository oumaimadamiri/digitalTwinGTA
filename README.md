# Digital Twin GTA — Plateforme de Supervision et Simulation

Jumeau numérique d'un **Groupe Turbo-Alternateur (GTA)** à vapeur, conçu pour la
supervision industrielle, la simulation de scénarios de marche et l'analyse
prédictive par intelligence artificielle.

Le projet reproduit le comportement thermodynamique et électrique d'un groupe
turbine-alternateur en régime permanent et transitoire, expose une interface de
type SCADA, et intègre une chaîne IA de détection d'anomalies et de prédiction.

> **Périmètre.** Plateforme développée à des fins académiques et de formation.
> Les paramètres de référence ci-dessous sont des **valeurs de simulation
> configurables**, à but illustratif, et ne décrivent aucune installation
> physique en exploitation. La calibration s'appuie sur un jeu de données
> **public** (UCI CCPP) ancré sur des spécifications nominales génériques.

---

## Fonctionnalités clés

- **Supervision temps réel** — synoptique dynamique et jauges interactives pour
  pressions, températures, débits, vitesse et grandeurs électriques, poussés en
  WebSocket (rafraîchissement 500 ms).
- **Simulation de scénarios** — bac à sable (*sandbox*) permettant de simuler des
  pannes et dérives (chute de pression, surchauffe, survitesse, perte de source
  vapeur) sans affecter le flux nominal.
- **Contrôle-commande** — machine d'états opérateur, séquence de démarrage
  guidée, régulateurs PID (vitesse / puissance / pression), régulation de tension
  (AVR) et statisme (*droop*).
- **Protections automatiques** — 21 protections multi-niveaux (TRIP / DISCONNECT /
  ALARM) avec temporisations et anti-rebond.
- **Intelligence artificielle**
  - *Détection d'anomalies* — autoencodeur dense entraîné sur le comportement
    nominal (repli statistique si TensorFlow indisponible).
  - *Prédiction court terme* — LSTM sur l'évolution des paramètres.
  - *Durée de vie résiduelle (RUL)* — estimation par modèle à gradient boosté.
- **Gestion des alertes** — détection automatique des dépassements de seuils,
  acquittement et journalisation.
- **Journal d'audit** — traçabilité horodatée des actions opérateur et système.
- **Analyse historique** — visualisation des tendances et export de données.

---

## Architecture technique

Architecture découplée à trois services :

| Couche | Technologies |
|--------|--------------|
| **Backend (API)** | FastAPI (Python), Redis (cache temps réel), SQLite (historique & alertes) |
| **Frontend (IHM)** | Dash by Plotly, Plotly.py |
| **IA & Physique** | IAPWS-IF97 (thermodynamique vapeur), TensorFlow / Keras, XGBoost, Scikit-learn |
| **Temps réel** | WebSocket (push snapshot), GZip |
| **Conteneurisation** | Docker, Docker Compose |

---

## Structure du projet

```
.
├── backend/
│   ├── main.py                  # Point d'entrée FastAPI + WebSocket
│   ├── core/config.py           # Configuration centrale (constantes, seuils)
│   ├── simulation/
│   │   ├── fake_api.py          # Boucle principale 500 ms (snapshot nominal + simulé)
│   │   ├── physics_model.py     # Modèle thermodynamique IAPWS-IF97 2 étages HP/BP
│   │   ├── controller.py        # Machine d'états, séquence de démarrage, PID
│   │   ├── dynamics.py          # RotorDynamics — inertie/amortissement rotor
│   │   ├── avr_controller.py    # Régulation de tension (AVR) + limiteurs OEL/UEL/SCL
│   │   ├── protection.py        # Catalogue des 21 protections multi-niveaux
│   │   ├── degradation.py       # Modèle de dégradation Weibull (k=2.5, λ=8000 h)
│   │   ├── sim_machine.py       # Machine isolée pour les scénarios (sandbox)
│   │   ├── attemperator.py      # PID température vapeur HP (désurchauffeur)
│   │   ├── condenser.py         # Contrôle vide condenseur + niveau bâche
│   │   ├── valve_controller.py  # Rampe d'actionnement doux des vannes
│   │   ├── scenarios.py         # Définitions des 10 scénarios de pannes
│   │   └── pid.py               # Régulateur PID générique
│   ├── ai/
│   │   ├── autoencoder.py       # Détection d'anomalies (7→4→2→4→7)
│   │   ├── lstm_predictor.py    # Prédiction court terme (séquence 20 pas)
│   │   ├── xgboost_rul.py       # Estimation durée de vie résiduelle (RUL)
│   │   └── train_models.py      # Entraînement / recalibration des modèles
│   ├── calibration/             # Calibrage hybride (dataset public CCPP + ancrage nominal)
│   ├── services/                # Gestion données Redis/SQLite, alertes, audit
│   └── api/                     # Routes REST (data, simulation, IA, contrôle, audit)
├── frontend/
│   ├── app.py                   # Application Dash — routing, stores globaux, WebSocket
│   ├── layouts/                 # 7 pages (Dashboard, Simulation, Contrôle-Commande…)
│   ├── components/              # Jauges, synoptique SVG, bandeaux d'alerte, sliders
│   ├── callbacks/               # Logique d'interaction (cb_data, cb_dashboard, cb_theme…)
│   └── assets/
│       ├── style.css            # Feuilles de style
│       ├── synoptic_patch.js    # Patcheur SVG JS (mis à jour à chaque tick WebSocket)
│       └── gta_schema.svg       # Synoptique GTA statique
├── docker-compose.yml
└── README.md
```

---

## Modèle physique & calibration

La simulation thermodynamique repose sur **IAPWS-IF97** (bibliothèque `iapws`) :

- **Détente en deux étages HP → BP**, où la sortie *réelle* de l'étage HP
  (entropie augmentée par l'irréversibilité) constitue l'entrée de l'étage BP.
- **Soutirage intermédiaire** vers un collecteur basse pression alimentant les
  procédés aval.
- **Pression BP** déterminée par la **loi de Stodola** (ellipse de turbine).

### Rendement vs performance — deux grandeurs distinctes

Le projet sépare explicitement deux indicateurs souvent confondus :

| Indicateur | Définition | Ordre de grandeur |
|------------|-----------|-------------------|
| **Rendement isentropique (η_is)** | Qualité interne de la détente : Δh_réel / Δh_idéal | ~ 60 % |
| **Performance machine** | Écart au point de conception : P_élec / P_design | ~ 90 % |

Le rendement isentropique est une grandeur **thermodynamique** (qualité de la
détente) ; la performance machine est une grandeur **d'exploitation** (proximité
au point nominal). Les deux ne doivent pas être additionnées ni confondues.

### Stratégie de calibration (hybride, deux étapes)

1. **Structure** — un jeu de données **public** (UCI *Combined Cycle Power
   Plant*) calibre les sensibilités relatives température / vide / débit →
   puissance.
2. **Ancrage** — recalage des coefficients absolus sur un **point nominal de
   référence** (spécifications génériques) pour fixer l'échelle de puissance.

> La calibration n'utilise **aucune donnée d'exploitation réelle** : elle combine
> un dataset public et un ancrage sur des valeurs nominales de conception.

---

## Modules IA

| Module | Rôle | Méthode |
|--------|------|---------|
| **Détection d'anomalies** | Repérer les écarts au comportement nominal | Autoencodeur dense (7-4-2-4-7) ; repli statistique normalisé si TensorFlow absent |
| **Prédiction** | Anticiper l'évolution court terme des paramètres | Réseau récurrent LSTM |
| **RUL** | Estimer la durée de vie résiduelle | Modèle à gradient boosté |

> **Validation.** Le seuil d'anomalie est calibré (μ + 4σ) sur des données
> nominales générées à partir des constantes du modèle, puis évalué sur des
> données anormales générées selon le même schéma. Il s'agit d'une **validation
> de cohérence interne**, à distinguer d'une validation sur données terrain.

---

## Contrôle-commande & protections

### Machine d'états

```
STOPPED → ROLLING → SYNCHRONIZING → GRID_CONNECTED
   │           │            │               │
   └───────────┴────────────┴───────────────┘
                            ▼
                         TRIPPED  (arrêt d'urgence — accessible depuis tout état)
```

La séquence de démarrage est guidée par phases (pré-checks → ouverture vapeur de
barrage → ESV → montée en vitesse → excitation → synchronisation → couplage),
avec régulation de vitesse puis de puissance puis de pression HP.

La **cible de régulation** (`regulation_target`) est orthogonale à la machine
d'états : en `GRID_CONNECTED`, l'opérateur peut basculer entre régulation
`POWER` (MW) et régulation `PRESSURE` (bar HP) via `POST /control/regulation-target`.

### Protections (21 au total)

| Niveau | Action | Nombre | Exemples |
|--------|--------|--------|----------|
| **Tier 1** | TRIP | 13 | Survitesse, pression huile basse, vibrations, surpression/surchauffe HP, surtension, surintensité, puissance inverse |
| **Tier 2** | DISCONNECT | 3 | Perte de synchronisme, écart de fréquence, perte d'excitation |
| **Tier 3** | ALARM | 5 | Alarme vibrations, température palier, niveau / filtre huile, sous-tension |

La régulation de tension (AVR) applique des **limiteurs OEL / UEL / SCL** avant
saturation matérielle.

---

## Installation et lancement

### Option 1 — Docker (recommandé)

```bash
git clone <url-du-repo>
cd digital-twin-gta
docker-compose up --build
```

- Frontend : `http://localhost:8050`
- Backend API : `http://localhost:8000`
- Documentation API (Swagger) : `http://localhost:8000/docs`

### Option 2 — Installation manuelle (développement)

**Prérequis :** Python 3.10+, serveur Redis (port 6379).

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate          # venv\Scripts\activate sous Windows
pip install -r requirements.txt
python main.py
```

```bash
# Frontend
cd frontend
python -m venv venv
source venv/bin/activate          # venv\Scripts\activate sous Windows
pip install -r requirements.txt
python app.py
```

---

## Configuration

Variables d'environnement (fichier `.env` à la racine) :

| Variable | Défaut | Description |
|----------|--------|-------------|
| `API_HOST` / `API_PORT` | `0.0.0.0` / `8000` | Adresse et port du backend |
| `BACKEND_URL` | `http://localhost:8000` | URL interne backend (réseau Docker : `http://backend:8000`) |
| `PUBLIC_BACKEND_URL` | `http://localhost:8000` | URL publique backend (WebSocket côté navigateur) |
| `REDIS_HOST` / `REDIS_PORT` | `localhost` / `6379` | Connexion au cache Redis |
| `SQLITE_PATH` | `data/gta_history.db` | Chemin vers la base SQLite |
| `AI_TRAIN_ON_STARTUP` | `true` | Entraîner l'autoencodeur au démarrage (500 points) |
| `AI_MODELS_DIR` | `ai/saved_models` | Répertoire des artefacts IA entraînés |
| `FAKE_API_INTERVAL_MS` | `500` | Cadence de la boucle de simulation (ms) |
| `NOISE_LEVEL` | `0.002` | Niveau de bruit gaussien appliqué au modèle physique |
| `TIMEZONE_OFFSET` | `1` | Décalage horaire des horodatages (UTC+1 Algérie) |
| `DEBUG` | `true` | Mode debug/rechargement du backend |
| `DASH_DEBUG` | `false` | Hot-reload frontend (mettre `true` en développement) |
| `ALLOWED_ORIGINS` | `*` | Liste blanche CORS (virgule-séparée ou `*`) |

> Sous Docker, `BACKEND_URL=http://backend:8000` (réseau interne) et
> `PUBLIC_BACKEND_URL=http://localhost:8000` (hôte). Les confondre casse le WebSocket.

---

## Paramètres de référence (simulation)

Valeurs **configurables** servant de point nominal au simulateur (illustratives,
non liées à une installation physique) :

| Paramètre | Valeur de référence |
|-----------|---------------------|
| Pression vapeur HP | 60 bar |
| Température HP — conception | 486 °C |
| Température HP — exploitation | 440 °C |
| Débit vapeur HP | 120 T/h |
| Vitesse turbine | 6435 RPM |
| Vitesse alternateur (via réducteur) | 1500 RPM (50 Hz) |
| Puissance active nominale | 24 MW |
| Tension alternateur | 10,5 kV |

> La turbine (6435 RPM) entraîne l'alternateur synchrone (1500 RPM, 50 Hz) via un
> **réducteur** ; il n'y a pas de couplage direct. Deux conditions thermiques de
> référence sont distinguées : **conception** (486 °C, rendement optimal) et
> **exploitation** (440 °C), cette dernière servant de centre aux tolérances
> d'alerte.

---

## Interface (7 pages)

| Page | Rôle |
|------|------|
| **Dashboard** | Vue d'ensemble temps réel (synoptique, jauges) |
| **Simulation** | Bac à sable & scénarios de marche |
| **Contrôle-Commande** | Cockpit opérateur (séquence, PID, AVR) |
| **Analyse** | Historique & tendances (modes LIVE / HISTORY) |
| **Module IA** | Détection d'anomalies, prédiction, RUL |
| **Journal** | Audit des actions opérateur & système |
| **Paramètres** | Réglages, seuils, configuration |

---

## Transport des données (dual-snapshot)

Le backend produit deux snapshots à chaque tick (500 ms) :

| Flux | Canal | Consommateur |
|------|-------|-------------|
| **Nominal** — machine physique seule | WebSocket `/ws/data` (push) | Dashboard, stores globaux |
| **Simulé** — nominal + vannes opérateur + scénarios actifs | HTTP `GET /data/simulated` (poll 1 s) | Page Simulation uniquement |

La page Simulation est un bac à sable isolé : les scénarios de pannes n'affectent
jamais le flux nominal affiché sur le Dashboard.

---

## Périmètre & limitations

- **Phase de validation hors-ligne** : la plateforme fonctionne en mode
  simulateur autonome. Une connexion à un système d'acquisition temps réel
  (p. ex. OPC-UA) constitue une étape ultérieure.
- **Calibration sur données publiques** : aucune donnée d'exploitation réelle
  n'est utilisée.
- **Données d'entraînement IA synthétiques** : générées à partir des constantes
  du modèle ; la génération d'un jeu de données quasi-réel sur longue durée est
  prévue pour renforcer la validation.

---

## Cadre

Projet de fin d'études — plateforme de jumeau numérique pour Groupe
Turbo-Alternateur. Développé dans un cadre académique de formation et de
recherche appliquée.