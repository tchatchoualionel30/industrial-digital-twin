# 🏭 Industrial Digital Twin: Predictive Maintenance & Anomaly Detection

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)

## 📋Résumé Exécutif (Executive Summary)
Ce projet est une démonstration technique ("Proof of Concept") ciblant les défis de l'**Industrie 4.0** (Smart Factory, Énergie, Chaîne du froid).

Il répond aux besoins d'acteurs comme **Valorem, Epta ou Cemafroid** en simulant un environnement IoT industriel pour anticiper les pannes avant qu'elles ne surviennent.

**Objectif :** Détecter le **Concept Drift** (usure mécanique, fuite de gaz, porte ouverte) en temps réel sur des flux de données de capteurs, sans nécessiter d'historique de panne pré-étiqueté.

##  Architecture Technique
Ce projet repose sur une approche **Online Machine Learning** (Apprentissage en continu), plus adaptée aux flux IoT que le Machine Learning statique traditionnel.

* **Moteur Physique (Simulation) :** Script Python modélisant la thermodynamique d'une unité de réfrigération (Loi de refroidissement de Newton, Cycle d'hystérésis).
* **Intelligence Artificielle :** Utilisation de la bibliothèque **River** et de l'algorithme **ADWIN** (ADaptive WINdowing) pour la détection automatique de changement de distribution (Drift).
* **Visualisation :** Dashboard temps-réel interactif développé avec **Streamlit** et **Plotly**.

##  Fonctionnalités Clés
1.  **Jumeau Numérique :** Simulation réaliste du comportement thermique et de la consommation d'un compresseur.
2.  **Injection de Pannes :** Possibilité pour l'utilisateur de provoquer des incidents (Porte ouverte, Perte d'efficacité du gaz) via l'interface.
3.  **Alerte Intelligente :** Le système déclenche une alerte visuelle "DRIFT" dès que la dynamique du système change, souvent avant que la température ne devienne critique.

##  Guide d'Installation Local

```bash
# 1. Cloner le dépôt
git clone [https://github.com/VOTRE-PSEUDO/industrial-digital-twin.git](https://github.com/VOTRE-PSEUDO/industrial-digital-twin.git)
cd industrial-digital-twin

# 2. Créer un environnement virtuel (Recommandé : Python 3.10 ou 3.11)
python -m venv venv_iot
source venv_iot/bin/activate  # Sur Windows: .\venv_iot\Scripts\Activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'application
streamlit run app_iot.py