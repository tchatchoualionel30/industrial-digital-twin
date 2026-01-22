#  Industrial Digital Twin: Predictive Maintenance & Anomaly Detection

##  Résumé 
Ce projet est une preuve de concept (PoC) répondant aux défis de l'**Industrie 4.0** et de la **Chaîne du Froid** .

Contrairement aux approches classiques qui analysent des historiques de pannes (Batch), ce projet implémente un **Jumeau Numérique (Digital Twin)** couplé à une IA de **Machine Learning Online** (Apprentissage continu).

**Objectif Technique :** Détecter le **Concept Drift** (usure progressive, fuite de gaz) en temps réel avant que la panne critique ne survienne.

**Stack Technique :**
* **Moteur Physique :** Simulation thermodynamique en Python (Loi de Newton).
* **ML Temps Réel :** Librairie **River** (Algorithme ADWIN pour la détection de drift).
* **Visualisation :** Dashboard **Streamlit** + **Plotly** (Graphiques dynamiques).
* **Infrastructure :** Architecture légère et déployable (Docker-ready).

##  Architecture du Système

1.  **Simulation Physique (The Asset):**
    * Modélisation d'une unité de réfrigération industrielle.
    * Simulation de cycle d'hystérésis (Compresseur ON/OFF).
    * Injection de fautes : Porte ouverte (choc thermique) et Fuite de fluide (baisse d'efficacité).

2.  **Détection d'Anomalies (The Brain):**
    * Utilisation de **River** pour le streaming data.
    * L'algorithme **ADWIN** (ADaptive WINdowing) surveille la distribution statistique de la température.
    * Il détecte automatiquement les changements de régime (Drift) sans avoir besoin d'un dataset d'entraînement labellisé ("Unsupervised").

3.  **Pilotage (The Dashboard):**
    * Interface Streamlit pour les opérateurs.
    * Alerting visuel immédiat en cas de détection de drift.

##  Comment lancer le projet

### Pré-requis
* Python 3.10, 3.11 ou 3.12 (Recommandé pour compatibilité River/C++).

### Installation
```bash
# 1. Cloner le dépôt
git clone [https://github.com/VOTRE-PSEUDO/industrial-digital-twin.git](https://github.com/VOTRE-PSEUDO/industrial-digital-twin.git)
cd industrial-digital-twin

# 2. Installer les dépendances
pip install streamlit pandas numpy plotly river scikit-learn

# 3. Lancer le Dashboard
streamlit run app_iot.py

Guide d'Utilisation (Simulation)
Une fois l'interface lancée (http://localhost:8501) :

Mode Nominal : Observez le cycle normal du compresseur (courbe bleue oscillant entre 3°C et 5°C).

Test "Porte Ouverte" : Cochez la case dans la sidebar. La température monte brutalement. -> Détection immédiate par seuil.

Test "Expert" (Fuite de Gaz) : Cliquez sur "Simuler Fuite de Gaz".

Au début, la température reste dans la zone verte (panne invisible).

Cependant, la dynamique de refroidissement change (pente plus douce).

L'IA (ADWIN) détecte ce changement statistique et déclenche l'alerte "DRIFT" rouge.

Structure du Code
app_iot.py : Application monolithique contenant le moteur physique, la logique ML (River) et l'interface UI.
