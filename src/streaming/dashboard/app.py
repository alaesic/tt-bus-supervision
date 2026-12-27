"""Écran en direct • Préparation sur une copie locale du flux."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st
import plotly.express as px

SOURCE = Path(__file__).with_name("flux_jour.jsonl")
GROUPES = ["≤ 1 min", "Plus de 1 à 15 min", "Plus de 15 min"]
COULEURS = ["#149785", "#D79522", "#D75546"]


def fr(n, decimals=0):
    return f"{n:,.{decimals}f}".replace(",", " ").replace(".", ",")


@st.cache_data
def charger(path, modification):
    with open(path, encoding="utf-8-sig") as fichier:
        data = [json.loads(l) for l in fichier if l.strip()]
    if not data:
        raise ValueError("Le fichier est vide.")
    df = pd.DataFrame(data)
    for c in ("horodatage", "recu_a"):
        df[c] = pd.to_datetime(df[c], errors="raise")
    for c in ("montees", "retard_s"):
        df[c] = pd.to_numeric(df[c], errors="raise")
    if df[["code_ligne","horodatage","recu_a","montees","retard_s"]].isna().any().any():
        raise ValueError("Des champs obligatoires sont vides.")
    df["delai_s"] = (df.recu_a - df.horodatage).dt.total_seconds()
    if (df.delai_s < 0).any():
        raise ValueError("Au moins une réception précède le passage.")
    df["doublon"] = pd.Series([json.dumps(x, sort_keys=True) for x in data]).duplicated()
    return df


def fenetre(df, maintenant):
    debut = maintenant - pd.Timedelta(minutes=15)
    passages = df[(df.horodatage >= debut) & (df.horodatage < maintenant)]
    return passages[passages.recu_a <= maintenant], passages


def indicateurs(df, marge):
    return (df.assign(ponctuel=df.retard_s.abs() <= marge)
            .groupby("code_ligne", as_index=False)
            .agg(Passages=("montees","size"), Montées=("montees","sum"),
                 Retard=("retard_s","mean"), Ponctualité=("ponctuel","mean"))
            .rename(columns={"code_ligne":"Ligne"}))


def main():
    st.set_page_config(page_title="Tan-Tan Mobilité", page_icon="🚌", layout="wide")
    st.title("Tan-Tan Mobilité")
    st.caption("SUPERVISION DU RÉSEAU   /   Fichier local • Simulation hors ligne")
    try:
        df = charger(SOURCE, SOURCE.stat().st_mtime_ns)
    except (OSError, ValueError, KeyError, TypeError) as e:
        st.error(f"Lecture impossible de {SOURCE.name} — {e}")
        return
    lignes = sorted(df.code_ligne.unique())
    choix = st.sidebar.selectbox("Ligne", ["Toutes les lignes"] + lignes)
    if choix != "Toutes les lignes":
        df = df[df.code_ligne == choix]
    st.sidebar.caption("Le filtre s’applique aux deux vues. Les doublons restent dans les calculs.")
    analyse, simulation = st.tabs(["Analyse du flux", "Simulation sur 15 minutes"])
    with analyse:
        d = df.delai_s
        st.subheader("Délai de transmission")
        st.caption("Temps écoulé entre le passage du bus et la réception du message.")
        for col, (label,val) in zip(st.columns(4), [
            ("Messages",fr(len(df))), ("Délai moyen",fr(d.mean(),2)+" s"),
            ("Plus de 15 min",fr((d>900).sum())), ("Doublons exacts",fr(df.doublon.sum()))]):
            col.metric(label,val)
        effectifs = [(d<=60).sum(), ((d>60)&(d<=900)).sum(), (d>900).sum()]
        gauche,droite = st.columns([3,2])
        fig = px.pie(names=GROUPES, values=effectifs, hole=.72, color_discrete_sequence=COULEURS)
        fig.update_traces(sort=False,textinfo="none",hovertemplate="%{label} · %{value}<extra></extra>")
        fig.update_layout(height=260,showlegend=False,margin=dict(t=12,b=12,l=5,r=5))
        fig.add_annotation(text=fr(100*effectifs[0]/len(df),2)+" %<br>en 1 min ou moins",showarrow=False)
        gauche.plotly_chart(fig,width="stretch")
        droite.table(pd.DataFrame({"Délai":GROUPES,"Messages":[fr(n) for n in effectifs]}).set_index("Délai"))
        droite.write(f"**{fr((d>60).sum())}** messages dépassent une minute. Délai maximal de **{fr(d.max())} s**.")
        st.subheader("Messages les plus tardifs")
        st.dataframe(df.nlargest(10,"delai_s")[["code_ligne","id_bus","code_arret","horodatage","recu_a","delai_s"]]
                     .rename(columns=dict(code_ligne="Ligne",id_bus="Bus",code_arret="Arrêt",horodatage="Passage",recu_a="Réception",delai_s="Délai (s)")),hide_index=True)
    with simulation:
        jour = df.horodatage.min().normalize()
        st.subheader("Que savait le poste de régulation à cette heure ?")
        minute = st.select_slider("Heure de fin", options=list(range(15,1441)), value=540, format_func=lambda m: f"{m//60:02d}:{m%60:02d}")
        fin = jour + pd.Timedelta(minutes=minute)
        debut = fin - pd.Timedelta(minutes=15)
        st.write(f"**{debut:%d/%m/%Y à %H:%M} inclus → {fin:%H:%M} exclu**")
        marge = st.number_input("Tolérance de ponctualité proposée (± secondes)",0,3600,60)
        vus,tous = fenetre(df,fin)
        st.caption("Seuls les messages déjà reçus à la fin de la fenêtre entrent dans le tableau. Le retard moyen inclut les avances avec un signe négatif.")
        if vus.empty:
            st.info("Aucun message reçu pour cet intervalle.")
        else:
            tab = indicateurs(vus,marge)
            tab["Ponctualité"] = tab["Ponctualité"].map(lambda x: fr(x*100,1)+" %")
            tab["Retard"] = tab.Retard.map(lambda x: fr(x,1)+" s")
            st.dataframe(tab.rename(columns={"Retard":"Retard moyen"}),hide_index=True,width="stretch")
        st.subheader("Montées enregistrées dans la même fenêtre")
        for col,label,v in zip(st.columns(3), ["À l’heure choisie","Après toutes les réceptions","Montées manquantes"],
                                 [vus.montees.sum(),tous.montees.sum(),tous.montees.sum()-vus.montees.sum()]):
            col.metric(label,fr(v))
        st.caption("Cette comparaison utilise le même fichier local. Elle sert à comprendre les retards avant la comparaison avec le bilan du rôle 3.")

if __name__ == "__main__":
    main()
