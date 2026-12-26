import numpy as np
import pandas as pd

# FAKE data: 5 districts, 5 seasons
rng = np.random.default_rng(1)
rows = []
for district in ["A", "B", "C", "D", "E"]:
    usual = rng.integers(6000, 14000)
    for season in range(2021, 2026):
        plan = round(usual * rng.normal(1.08, 0.10))
        bought = round(usual * rng.normal(1.00, 0.08))
        rows.append({"district": district, "season": season,
                     "plan_qt": plan, "bought_qt": bought})
df = pd.DataFrame(rows)

df["gap_qt"] = df["plan_qt"] - df["bought_qt"]   # like .map() over every row
print(df.head(10))

error = df["gap_qt"].abs().sum() / df["bought_qt"].sum()
print(f"\nThe plan is off by {error:.1%}")

print("\nAverage gap per district (+ means planned too much):")
print(df.groupby("district")["gap_qt"].mean().round())

#questions

# Guess: each district buys what it bought last season
df["last_qt"] = df.groupby("district")["bought_qt"].shift(1)

# The first season has no previous one, so leave it out
known = df.dropna(subset=["last_qt"])

last_error = (known["last_qt"] - known["bought_qt"]).abs().sum() /  known["bought_qt"].sum()
plan_error = known["gap_qt"].abs().sum() / known["bought_qt"].sum()

print(f"\nLast season's guess is off by {last_error:.1%}")
print(f"The plan is off by {plan_error:.1%} (same seasons)")

def wape(actual, guess):
    return (guess - actual).abs().sum() / actual.sum()

for season in [2023, 2024, 2025]:
    past, test = df[df.season < season], df[df.season == season]
    print(season, *(f"{wape(test.bought_qt, g):.1%}" for g in [
        test.district.map(past.groupby("district").bought_qt.mean()),
        test.district.map(df[df.season == season-1].set_index("district").bought_qt),
        test.plan_qt,
    ]))

for season in [2023, 2024, 2025]:
    past, test = df[df.season < season], df[df.season == season]
    print(season, *(f"{wape(test.bought_qt, g):.1%}" for g in [
        test.district.map(past.groupby("district").bought_qt.mean()),
        test.district.map(df[df.season == season-1].set_index("district").bought_qt),
        test.plan_qt,
    ]))

result = test[["district", "forecast", "stock", "send"]].round()
result.to_json("forecast.json", orient="records")