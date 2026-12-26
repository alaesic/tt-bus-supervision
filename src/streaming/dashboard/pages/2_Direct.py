import os
from datetime import datetime
import requests
import plotly.graph_objects as go
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Tan-Tan • Régulation", page_icon="🚌", layout="wide")
URL = os.getenv("ROLE4_URL", "http://hadoop-master:9870/webhdfs/v1/projet/resultats/role4/direct.json")
st.caption("TAN-TAN   /   POSTE DE RÉGULATION")
st.title("État du réseau")
seuil = st.sidebar.slider("Alerte de retard moyen (min)", 1, 15, 8)
st.sidebar.caption("Orange à partir de la moitié du seuil. Rouge dès que le seuil est atteint. Ce réglage ne change pas la ponctualité calculée par Spark.")

def fr(x, digits=0):
    return f"{x:,.{digits}f}".replace(",", " ").replace(".", ",")

@st.fragment(run_every="5s")
def afficher():
    try:
        r = requests.get(URL, params={"op":"OPEN","user.name":os.getenv("HDFS_USER","root")}, timeout=4)
        if r.status_code == 404:
            st.info("En attente de la première publication de Spark.")
            return
        r.raise_for_status()
        s = r.json()
        end = datetime.fromisoformat(s["fin"])
        start = datetime.fromisoformat(s["debut"])
        demo = s["source"].startswith("role4_demo_")
        rows = s["lignes"]
        if any(len(v)!=4 or v[0]<=0 for v in rows.values()):
            raise ValueError("Agrégat de ligne invalide")
    except (requests.RequestException, ValueError, KeyError, TypeError, AttributeError) as exc:
        st.error(f"Publication indisponible. Nouvelle tentative dans 5 secondes. {exc}")
        return
    mode = "REJEU DE TEST" if demo else "FLUX KAFKA"
    st.subheader(f"{start:%H:%M} → {end:%H:%M}   ·   {end:%d/%m/%Y}")
    st.caption(f"{mode}   /   Lot {s['lot']}   •   Heure simulée, fin exclue   •   Ponctualité ±{s['tolerance']} s   •   Résultats provisoires")
    if not rows:
        st.info("Aucun passage reçu pour cette fenêtre.")
        return
    n, b, d, p = map(sum, zip(*rows.values()))
    metrics = [("Passages",fr(n)),("Montées",fr(b)),("Retard moyen",fr(d/n,1)+" s"),("Ponctualité",fr(100*p/n,1)+" %")]
    for col, (label, val) in zip(st.columns(4),metrics):
        col.metric(label,val,border=True)
    delay = "Retard moyen (s)"
    pct = "À l’heure (%)"
    df = pd.DataFrame([(line,k,m,h/k,100*q/k) for line,(k,m,h,q) in sorted(rows.items())],
                      columns=["Ligne","Passages","Montées",delay,pct])
    high = df[df[delay]>=60*seuil].sort_values(delay,ascending=False)
    if len(high):
        alerts = "   ·   ".join(f"{v['Ligne']} ({fr(v[delay],1)} s)" for _,v in high.iterrows())
        st.warning(f"Retard moyen d’au moins {seuil} min sur {len(high)} ligne(s) — {alerts}")
    else:
        st.success(f"Aucune ligne observée n’atteint {seuil} min de retard moyen.")
    chart, detail = st.columns([5,4], gap="large")
    with chart:
        metric = st.selectbox("Comparer les lignes",list(df.columns[1:]),index=2)
        plot = df.sort_values(metric, ascending=True)
        vals = plot[metric]
        colors = ["#E46554" if v>=60*seuil else "#E6A337" if v>=30*seuil else "#16A595" for v in vals] if metric==delay else "#16A595"
        fig = go.Figure(go.Bar(y=plot.Ligne,x=vals,orientation="h",marker_color=colors,
                 text=[fr(x,int(metric in (delay,pct))) for x in vals], textposition="outside",
                 cliponaxis=False,hovertemplate="%{y} · %{text}<extra></extra>"))
        fig.update_layout(height=315,margin=dict(l=0,r=52,t=10,b=5),bargap=.35,
                          xaxis=dict(range=[min(0,min(vals)*1.25),max(1,max(vals)*1.22)],showticklabels=False))
        st.plotly_chart(fig,width="stretch")
        if metric==delay:
            st.caption(f"Seuils proposés • Orange dès {seuil*30} s   /   Rouge dès {seuil*60} s")
    with detail:
        st.markdown("#### Détail par ligne")
        st.dataframe(df.round(1),hide_index=True,width="stretch")
        st.caption("Seules les lignes avec des passages reçus apparaissent. Les avances comptent en négatif.")
        st.download_button("Exporter ce tableau",df.to_csv(index=False,sep=";",decimal=",").encode("utf-8-sig"),
                           file_name=f"passages_{end:%Y%m%d_%H%M}.csv", mime="text/csv",on_click="ignore")
    if demo and end.hour==9 and end.minute==0:
        st.info(f"L4   •   08 h – 09 h   /   {fr(s['l4'])} montées connues à 09 h sur l’heure entière.")
    st.caption(f"WebHDFS   •   {s['source']}   •   Lecture toutes les 5 s. L’heure simulée avance avec les messages.")
afficher()
