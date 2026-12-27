import streamlit as st
import requests
from datetime import datetime

st.set_page_config(
    page_title="Test HDFS",
    page_icon="🚌",
    layout="wide"
)

st.title("🚌 Supervision en temps réel")
st.caption("Test de connexion entre HDFS et Streamlit")

URL = (
    "http://hadoop-master:9870/webhdfs/v1/"
    "projet/resultats/temps_reel/"
    "test_dashboard.json?op=OPEN&user.name=root"
)

@st.fragment(run_every="5s")
def afficher_resultats():
    try:
        response = requests.get(URL, timeout=4)
        response.raise_for_status()

        data = response.json()

        st.success("Connexion HDFS établie")

        st.subheader(f"Ligne {data['code_ligne']}")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Passages",
            data["passages"]
        )

        col2.metric(
            "Voyageurs montés",
            data["montees"]
        )

        col3.metric(
            "Retard moyen",
            f"{data['retard_moyen']} s"
        )

        col4.metric(
            "Ponctualité",
            f"{data['ponctualite']} %"
        )

        st.divider()

        st.caption(
            "Dernière lecture HDFS : "
            + datetime.now().strftime("%H:%M:%S")
        )

        st.info("Actualisation automatique toutes les 5 secondes.")

    except Exception as e:
        st.error(f"Erreur de lecture HDFS : {e}")


afficher_resultats()