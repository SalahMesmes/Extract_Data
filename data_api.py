from fastapi import FastAPI
from datetime import datetime, timedelta
import random

app = FastAPI()

@app.get("/data")
def get_data():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=120)  # 4 derniers mois
    days = (end_date - start_date).days + 1
    data = []

    for i in range(days):
        date = start_date + timedelta(days=i)
        jour = date.strftime("%A")
        mois = date.month


        facteur_mois = {
            6: 0.5,
            7: 0.6,
            8: 0.35,
            9: 0.8,
            10: 0.7
        }.get(mois, 0.5)


        if jour == "LUNDI":
            fatigue = 0.8
        elif jour == "MARDI":
            fatigue = 0.9
        elif jour == "MERCREDI":
            fatigue = 1.0
        elif jour == "JEUDI":
            fatigue = 0.95
        elif jour == "VENDREDI":
            fatigue = 0.9
        elif jour == "SAMEDI":
            fatigue = 1.1
        else:  # Sunday
            fatigue = 1.0


        heures_de_cours = random.randint(3, 8) if jour not in ["Saturday", "Sunday"] else random.randint(0, 3)
        kilometres = round(random.uniform(3, 10) * fatigue, 1)
        sommeil = round(random.uniform(6.0, 9.0) * fatigue, 1)
        bpm_cours = random.randint(110, 170)
        bpm_relax = random.randint(55, 75)
        calories_brulees = int(kilometres * random.uniform(65, 90))
        calories_mangees = int(random.uniform(1800, 2700))
        recuperation_min = int(random.uniform(20, 60))


        score = 0

        # Sommeil décent
        if sommeil >= 7:
            score += 1
        # Ratio calories brûlées / mangées
        if calories_brulees > calories_mangees * 0.6:
            score += 1
        # Distance
        if kilometres >= 6:
            score += 1

        # Effet du mois sur la performance
        if random.random() < facteur_mois:
            score += 1


        if score >= 3:
            performance = "Performant"
            jour_performant = 1
        elif score == 2:
            performance = "Normal"
            jour_performant = 0
        else:
            performance = "Faible"
            jour_performant = 0


        data.append({
            "date": date.strftime("%Y-%m-%d"),
            "jour": jour,
            "heures_de_cours": heures_de_cours,
            "kilometres": kilometres,
            "calories_brulees": calories_brulees,
            "calories_mangees": calories_mangees,
            "bpm_cours": bpm_cours,
            "bpm_relax": bpm_relax,
            "sommeil_heures": round(sommeil, 1),
            "recuperation_min": recuperation_min,
            "performance": performance,
            "jour_performant": jour_performant
        })

    return {"data": data}
