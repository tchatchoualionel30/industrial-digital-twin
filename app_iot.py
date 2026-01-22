import streamlit as st
import pandas as pd
import numpy as np
import time
import plotly.graph_objects as go
from river import drift

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(page_title="Industrial Digital Twin", layout="wide")

st.title(" Jumeau Numérique : Maintenance Prédictive d'une Unité de Réfrigération Industrielle ")
st.markdown("""
**Scénario :** Surveillance temps-réel d'une unité de réfrigération industrielle.
**Objectif :** Détecter les anomalies (Porte ouverte) et la dérive (Fuite de gaz/Usure) via Machine Learning.
""")

# --- 1. LE MOTEUR PHYSIQUE (SIMULATEUR) ---
class FrigoSimulateur:
    def __init__(self):
        self.temp_actuelle = 4.0  # Température cible (4°C)
        self.temp_externe = 20.0 # Température de l'entrepôt
        self.statut_compresseur = False
        self.efficacite = 1.0     # 1.0 = Parfait, 0.5 = Fuite de gaz
        self.porte_ouverte = False

    def update(self):
        # Loi physique simplifiée (Newton's Law of Cooling)
        
        # Si la porte est ouverte, la chaleur rentre très vite
        facteur_isolation = 0.05 if not self.porte_ouverte else 0.2
        
        # Réchauffement naturel (vers la temp externe)
        delta_chauffe = (self.temp_externe - self.temp_actuelle) * facteur_isolation
        self.temp_actuelle += delta_chauffe

        # Refroidissement (Si compresseur ON)
        # Se déclenche si > 5°C, s'arrête si < 3°C (Hystérésis)
        if self.temp_actuelle > 5.0:
            self.statut_compresseur = True
        elif self.temp_actuelle < 3.0:
            self.statut_compresseur = False

        if self.statut_compresseur:
            # L'efficacité impacte la vitesse de refroidissement (Drift)
            puissance_froid = 0.8 * self.efficacite
            self.temp_actuelle -= puissance_froid
            
        # Ajout d'un peu de bruit capteur (réaliste)
        bruit = np.random.normal(0, 0.1)
        return self.temp_actuelle + bruit, self.statut_compresseur

# --- 2. INITIALISATION DE L'ÉTAT (SESSION STATE) ---
if 'simulateur' not in st.session_state:
    st.session_state.simulateur = FrigoSimulateur()
if 'historique' not in st.session_state:
    st.session_state.historique = pd.DataFrame(columns=['Temps', 'Temperature', 'Compresseur', 'Anomalie'])
if 'drift_detector' not in st.session_state:
    # ADWIN est un algo puissant pour détecter quand la moyenne change (Drift)
    st.session_state.drift_detector = drift.ADWIN(delta=0.002)

# --- 3. INTERFACE DE CONTRÔLE (SIDEBAR) ---
st.sidebar.header(" Panneau de Contrôle")
vitesse = st.sidebar.slider("Vitesse de simulation (pause entre mesures)", 0.05, 1.0, 0.5)

st.sidebar.subheader("Simuler des Pannes")
if st.sidebar.checkbox(" LAISSER LA PORTE OUVERTE"):
    st.session_state.simulateur.porte_ouverte = True
else:
    st.session_state.simulateur.porte_ouverte = False

if st.sidebar.button(" Simuler Fuite de Gaz (Baisse Efficacité)"):
    st.session_state.simulateur.efficacite = 0.6
    st.sidebar.warning("Fuite injectée ! Le compresseur va peiner...")

if st.sidebar.button(" Réparer / Reset"):
    st.session_state.simulateur.efficacite = 1.0
    st.session_state.simulateur.porte_ouverte = False
    st.session_state.drift_detector = drift.ADWIN(delta=0.002) # Reset du détecteur
    st.sidebar.success("Système réparé.")

# --- 4. BOUCLE PRINCIPALE ---
placeholder = st.empty()
simulateur = st.session_state.simulateur

# On génère une nouvelle donnée à chaque rechargement
# (Streamlit relance le script, mais on garde l'historique grâce à session_state)
temp, comp_on = simulateur.update()
current_time = pd.Timestamp.now().strftime('%H:%M:%S')

# Détection de Drift (Concept Drift) avec RIVER
st.session_state.drift_detector.update(temp)
drift_detected = st.session_state.drift_detector.drift_detected

# Enregistrement
new_row = {
    'Temps': current_time, 
    'Temperature': temp, 
    'Compresseur': 1 if comp_on else 0,
    'Anomalie': drift_detected
}
st.session_state.historique = pd.concat([st.session_state.historique, pd.DataFrame([new_row])], ignore_index=True)

# On garde seulement les 100 derniers points pour que le graph reste lisible
if len(st.session_state.historique) > 100:
    st.session_state.historique = st.session_state.historique.iloc[1:]

# --- 5. VISUALISATION (DASHBOARD) ---
with placeholder.container():
    # Indicateurs Clés (KPI)
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("Température Actuelle", f"{temp:.2f} °C", delta_color="inverse")
    kpi2.metric("Compresseur", "MARCHE" if comp_on else "ARRÊT")
    
    status_color = "normal"
    if drift_detected:
        status_color = "off"
        st.error(" ALERTE DRIFT : Le comportement thermique a changé anormalement !")
    elif simulateur.porte_ouverte:
        st.warning(" ATTENTION : Porte Ouverte détectée")
    else:
        st.success(" Système Nominal")

    # Graphique Dynamique avec Plotly
    fig = go.Figure()
    
    # Courbe de Température
    fig.add_trace(go.Scatter(
        x=st.session_state.historique['Temps'], 
        y=st.session_state.historique['Temperature'],
        mode='lines+markers',
        name='Température (°C)',
        line=dict(color='blue')
    ))

    # Zone Idéale (3°C - 5°C)
    fig.add_hrect(y0=3, y1=5, line_width=0, fillcolor="green", opacity=0.1, annotation_text="Zone Cible")

    # Si Drift détecté, on marque la zone
    if st.session_state.historique['Anomalie'].iloc[-1]:
        # On trace la ligne rouge SANS le paramètre 'annotation_text' qui fait planter
        fig.add_vline(x=current_time, line_width=2, line_dash="dash", line_color="red")
        
        # On ajoute le texte "Drift!" manuellement, un peu en hauteur (y=20)
        fig.add_annotation(x=current_time, y=20, text="DRIFT!", showarrow=False, font=dict(color="red", size=15))

    fig.update_layout(title="Surveillance Thermique Temps Réel", yaxis_range=[0, 25])
    st.plotly_chart(fig, use_container_width=True)

    st.caption("Le graphique se met à jour automatiquement. Utilisez le menu à gauche pour casser le frigo.")

# Petite astuce pour faire une boucle infinie propre dans Streamlit
time.sleep(vitesse)
st.rerun()