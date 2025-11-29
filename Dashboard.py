import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import locale
from datetime import datetime


try:
    locale.setlocale(locale.LC_TIME, "fr_FR.UTF-8")  # Linux / macOS
except:
    locale.setlocale(locale.LC_TIME, "French_France.1252")  # Windows


st.set_page_config(page_title="Dashboard Performance", page_icon="🔥", layout="wide")
st.title("Dashboard de Performance Personnelle (3 derniers mois)")


try:
    res = requests.get("http://127.0.0.1:8000/data")
    data = res.json()["data"]
    df = pd.DataFrame(data)
except Exception as e:
    st.error("Impossible de charger les données depuis l’API. Lance-la avec : uvicorn data_api:app --reload")
    st.stop()


df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date")


df["perf_norm"] = (
    df["performance"].astype(str)
    .str.normalize("NFKC")
    .str.strip()
    .str.lower()
)


map_labels = {"performant": "Performant", "normal": "Normal", "faible": "Faible"}
df["performance_clean"] = df["perf_norm"].map(map_labels).fillna(df["performance"])


if "jour_performant" in df.columns:
    df["jour_performant"] = pd.to_numeric(df["jour_performant"], errors="coerce").fillna(0).astype(int)
else:
    df["jour_performant"] = (df["perf_norm"] == "performant").astype(int)


df["mois"] = df["date"].dt.strftime("%B %Y").str.capitalize()
df["annee_mois"] = df["date"].dt.strftime("%Y-%m")


col1, col2 = st.columns(2)
mois_selectionne = col1.selectbox("🗓 Sélectionne un mois :", sorted(df["mois"].unique()))
etat_selectionne = col2.multiselect(
    "État de performance :",
    options=sorted(df["performance_clean"].unique()),
    default=sorted(df["performance_clean"].unique())
)

df_filtre = df[(df["mois"] == mois_selectionne) & (df["performance_clean"].isin(etat_selectionne))]


st.subheader(f"Statistiques du mois de {mois_selectionne}")

jours_perf = int(df_filtre["jour_performant"].sum())

colA, colB, colC, colD = st.columns(4)
colA.metric("Jours performants", f"{jours_perf} jours")
colB.metric("Sommeil moyen", f"{df_filtre['sommeil_heures'].mean():.1f} h")
colC.metric("Distance moyenne", f"{df_filtre['kilometres'].mean():.1f} km")
colD.metric("BPM moyen (cours)", f"{df_filtre['bpm_cours'].mean():.0f}")


st.markdown("### Évolution quotidienne de la performance")
fig_perf = px.scatter(
    df_filtre,
    x="date",
    y="sommeil_heures",
    color="performance_clean",
    size="kilometres",
    hover_data=["calories_brulees", "bpm_cours", "heures_de_cours"],
    title="Sommeil et activité par jour",
    color_discrete_map={
        "Performant": "#00cc96",
        "Normal": "#ffa15a",
        "Faible": "#ff4b4b"
    }
)
st.plotly_chart(fig_perf, use_container_width=True)

st.markdown("### Répartition des états de performance")
fig_etat = px.pie(
    df_filtre,
    names="performance_clean",
    title="Proportion de jours performants, normaux et faibles",
    color_discrete_map={
        "Performant": "#00cc96",
        "Normal": "#ffa15a",
        "Faible": "#ff4b4b"
    }
)
st.plotly_chart(fig_etat, use_container_width=True)

st.markdown("### Sommeil (heures par nuit)")
fig_sleep = px.area(
    df_filtre,
    x="date",
    y="sommeil_heures",
    color="performance_clean",
    title="Qualité du sommeil selon la performance",
    color_discrete_map={
        "Performant": "#00cc96",
        "Normal": "#ffa15a",
        "Faible": "#ff4b4b"
    }
)
st.plotly_chart(fig_sleep, use_container_width=True)


st.markdown("## Évolution mensuelle sur les 3 derniers mois")

df_mois = (
    df.groupby("mois")
    .agg({
        "sommeil_heures": "mean",
        "kilometres": "mean",
        "calories_brulees": "mean",
        "jour_performant": "sum"
    })
    .reset_index()
)
df_mois.rename(columns={"jour_performant": "jours_performants"}, inplace=True)


ordre_mois = sorted(df_mois["mois"].unique(), key=lambda x: datetime.strptime(x, "%B %Y"))
df_mois["mois"] = pd.Categorical(df_mois["mois"], categories=ordre_mois, ordered=True)
df_mois = df_mois.sort_values("mois")


st.markdown("### Jours performants par mois")
cols = st.columns(len(df_mois))
for i, row in df_mois.iterrows():
    cols[i].metric(f"{row['mois']}", f"{int(row['jours_performants'])} jours")

st.divider()


colX, colY = st.columns(2)

fig_sommeil = px.bar(
    df_mois,
    x="mois",
    y="sommeil_heures",
    title="Sommeil moyen par mois (heures)",
    text_auto=".1f"
)
colX.plotly_chart(fig_sommeil, use_container_width=True)

fig_perf_mois = px.line(
    df_mois,
    x="mois",
    y="jours_performants",
    markers=True,
    title="Évolution du nombre de jours performants"
)
colY.plotly_chart(fig_perf_mois, use_container_width=True)


st.markdown("### Détails des journées")
st.dataframe(
    df_filtre[[
        "date", "jour", "performance_clean", "heures_de_cours", "kilometres",
        "calories_brulees", "calories_mangees", "bpm_cours", "bpm_relax",
        "sommeil_heures", "recuperation_min"
    ]],
    use_container_width=True,
    hide_index=True
)

