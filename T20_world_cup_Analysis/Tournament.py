
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# ==========================================
# 1. LOAD DATASET
# ==========================================

file = "MatchResults_refined_cleaned_2026_T20_World_Cup.xlsx"

bat = pd.read_excel(file, sheet_name="Batting")
team = pd.read_excel(file, sheet_name="TeamBat")
bowl = pd.read_excel(file, sheet_name="Bowling")

os.makedirs("Results", exist_ok=True)

sns.set_theme(style="whitegrid")

print("\n========== DATASET OVERVIEW ==========")

for name, data in [("Batting", bat), ("TeamBat", team), ("Bowling", bowl)]:
    print("\n", name)
    print("Rows and Columns:", data.shape)
    print("Missing Values:", data.isnull().sum().sum())
    print("Duplicate Rows:", data.duplicated().sum())

# ==========================================
# 2. DATA CLEANING
# ==========================================

for data in [bat, team, bowl]:

    data.dropna(how="all", inplace=True)

    for col in data.select_dtypes(include="object").columns:
        data[col] = data[col].str.strip()

    data["Date"] = pd.to_datetime(
        data["Date"], dayfirst=True, errors="coerce"
    )

numeric_columns = {
    "bat": ["R", "B", "M", "4s", "6s", "SR", "Chase", "Win"],
    "team": ["R", "B", "M", "4s", "6s", "SR", "Chase", "Total", "Win"],
    "bowl": ["O", "M", "R", "W", "Econ", "Dots", "4s", "6s", "Wide", "NB", "Win"]
}

for col in numeric_columns["bat"]:
    bat[col] = pd.to_numeric(bat[col], errors="coerce")

for col in numeric_columns["team"]:
    team[col] = pd.to_numeric(team[col], errors="coerce")

for col in numeric_columns["bowl"]:
    bowl[col] = pd.to_numeric(bowl[col], errors="coerce")

# Remove incomplete records

bat.dropna(subset=["Date", "Team", "Vs", "Player", "R", "B"], inplace=True)

team.dropna(subset=["Date", "Team", "Vs", "Total", "Win"], inplace=True)

bowl.dropna(subset=["Date", "Team", "Bowler", "O", "R", "W"], inplace=True)

# Missing boundary counts are treated as zero
# only for records with otherwise valid batting/bowling data.

bat[["4s", "6s"]] = bat[["4s", "6s"]].fillna(0)
team[["4s", "6s"]] = team[["4s", "6s"]].fillna(0)
bowl[["4s", "6s"]] = bowl[["4s", "6s"]].fillna(0)

# Recalculate strike rate

bat["SR"] = np.where(bat["B"] > 0, bat["R"] / bat["B"] * 100, 0)

team["SR"] = np.where(team["B"] > 0, team["R"] / team["B"] * 100, 0)

# Clean player names

bat["Player"] = bat["Player"].str.replace(r"\s*\(c\)", "", regex=True)
bat["Player"] = bat["Player"].str.replace("†", "", regex=False).str.strip()

bowl["Bowler"] = bowl["Bowler"].str.replace(r"\s*\(c\)", "", regex=True)
bowl["Bowler"] = bowl["Bowler"].str.replace("†", "", regex=False).str.strip()

# Match ID

def create_match_id(row):
    teams = sorted([str(row["Team"]), str(row["Vs"])])
    return f"{row['Date'].date()}_{teams[0]}_{teams[1]}"

for data in [bat, team, bowl]:
    data["MatchID"] = data.apply(create_match_id, axis=1)

print("\nData Cleaning Completed!")

# ==========================================
# 3. EXPLORATORY DATA ANALYSIS
# ==========================================

print("\n========== STATISTICAL ANALYSIS ==========")

print("\nBatting Statistics:")
print(bat[["R", "B", "4s", "6s", "SR"]].describe())

print("\nBowling Statistics:")
print(bowl[["O", "R", "W", "Econ"]].describe())

# Correlation Heatmap

plt.figure(figsize=(10, 7))

sns.heatmap(
    bat[["R", "B", "4s", "6s", "SR", "Chase", "Win"]].corr(),
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title("Batting Correlation Heatmap")
plt.tight_layout()
plt.savefig("Results/Correlation_Heatmap.png")
plt.show()

# Runs Distribution

plt.figure(figsize=(8, 5))
plt.hist(bat["R"], bins=25, edgecolor="black")
plt.title("Runs Distribution")
plt.xlabel("Runs")
plt.ylabel("Frequency")
plt.savefig("Results/Runs_Distribution.png")
plt.show()

# ==========================================
# Q1. TOP 10 BATSMEN BY TOTAL RUNS
# ==========================================

print("\n========== Q1: TOP 10 BATSMEN ==========")

q1 = bat.groupby("Player").agg(
    Total_Runs=("R", "sum"),
    Balls=("B", "sum")
).reset_index()

q1 = q1.sort_values("Total_Runs", ascending=False).head(10)

print(q1.to_string(index=False))

plt.figure(figsize=(10, 6))
sns.barplot(data=q1, x="Total_Runs", y="Player", color="steelblue")
plt.title("Top 10 Batsmen by Total Runs")
plt.tight_layout()
plt.savefig("Results/Q1_Top_Batsmen.png")
plt.show()

# ==========================================
# Q2. TOP 10 STRIKE RATE (MINIMUM 50 BALLS)
# ==========================================

print("\n========== Q2: TOP STRIKE RATE ==========")

q2 = bat.groupby("Player").agg(
    Runs=("R", "sum"),
    Balls=("B", "sum")
).reset_index()

q2 = q2[q2["Balls"] >= 50].copy()

q2["Strike_Rate"] = q2["Runs"] / q2["Balls"] * 100

q2 = q2.sort_values("Strike_Rate", ascending=False).head(10)

print(q2.to_string(index=False))

plt.figure(figsize=(10, 6))
sns.barplot(data=q2, x="Strike_Rate", y="Player", color="steelblue")
plt.title("Top 10 Strike Rates")
plt.tight_layout()
plt.savefig("Results/Q2_Strike_Rate.png")
plt.show()

# ==========================================
# Q3. MOST FOURS AND SIXES
# ==========================================

print("\n========== Q3: MOST FOURS AND SIXES ==========")

q3 = bat.groupby("Player").agg(
    Fours=("4s", "sum"),
    Sixes=("6s", "sum")
).reset_index()

print("\nTop 10 Fours:")
print(q3.nlargest(10, "Fours").to_string(index=False))

print("\nTop 10 Sixes:")
print(q3.nlargest(10, "Sixes").to_string(index=False))

plt.figure(figsize=(10, 6))
sns.barplot(data=q3.nlargest(10, "Fours"), x="Fours", y="Player")
plt.title("Top 10 Players by Fours")
plt.tight_layout()
plt.savefig("Results/Q3_Fours.png")
plt.show()

plt.figure(figsize=(10, 6))
sns.barplot(data=q3.nlargest(10, "Sixes"), x="Sixes", y="Player")
plt.title("Top 10 Players by Sixes")
plt.tight_layout()
plt.savefig("Results/Q3_Sixes.png")
plt.show()

# ==========================================
# Q4. TEAM WITH MOST MATCH WINS
# ==========================================

print("\n========== Q4: TEAM MATCH WINS ==========")

team_results = team[
    ["MatchID", "Team", "Win"]
].drop_duplicates(["MatchID", "Team"])

q4 = team_results.groupby("Team").agg(
    Matches=("MatchID", "nunique"),
    Wins=("Win", "sum")
).reset_index()

q4 = q4.sort_values("Wins", ascending=False)

print(q4.to_string(index=False))

plt.figure(figsize=(10, 6))
sns.barplot(data=q4.head(10), x="Wins", y="Team", color="steelblue")
plt.title("Team-wise Match Wins")
plt.tight_layout()
plt.savefig("Results/Q4_Team_Wins.png")
plt.show()

# ==========================================
# Q5. HIGHEST RUN SCORER IN EACH MATCH
# ==========================================

print("\n========== Q5: HIGHEST RUN SCORER ==========")

idx = bat.groupby("MatchID")["R"].idxmax()

q5 = bat.loc[idx, ["Date", "Player", "Team", "Vs", "R"]].copy()

q5.rename(columns={"R": "Highest_Runs"}, inplace=True)

q5 = q5.sort_values("Date")

print(q5.to_string(index=False))

plt.figure(figsize=(10, 6))

top_scores = bat.nlargest(15, "R")

sns.barplot(data=top_scores, x="R", y="Player", color="steelblue")

plt.title("Top 15 Individual Scores")
plt.tight_layout()
plt.savefig("Results/Q5_Highest_Scores.png")
plt.show()

# ==========================================
# Q6. CHASING VS BATTING FIRST
# ==========================================

print("\n========== Q6: CHASING VS BATTING FIRST ==========")

innings = team.groupby(["MatchID", "Team"]).agg(
    Total_Runs=("Total", "max"),
    Chase=("Chase", "max"),
    Win=("Win", "max")
).reset_index()

q6 = innings.groupby("Chase").agg(
    Average_Runs=("Total_Runs", "mean"),
    Total_Matches=("Total_Runs", "count"),
    Wins=("Win", "sum"),
    Win_Rate=("Win", "mean")
).reset_index()

q6["Win_Rate"] = q6["Win_Rate"] * 100

q6["Situation"] = q6["Chase"].map({
    0: "Batting First",
    1: "Chasing"
})

print(q6.to_string(index=False))

plt.figure(figsize=(8, 5))
sns.barplot(data=q6, x="Situation", y="Average_Runs")
plt.title("Average Runs: Chasing vs Batting First")
plt.savefig("Results/Q6_Average_Runs.png")
plt.show()

plt.figure(figsize=(8, 5))
sns.barplot(data=q6, x="Situation", y="Win_Rate")
plt.title("Win Rate: Chasing vs Batting First")
plt.ylabel("Win Rate (%)")
plt.savefig("Results/Q6_Win_Rate.png")
plt.show()

# ==========================================
# Q7. TOP 10 BOWLERS
# ==========================================

print("\n========== Q7: TOP 10 BOWLERS ==========")

q7 = bowl.groupby("Bowler").agg(
    Wickets=("W", "sum"),
    Runs_Conceded=("R", "sum"),
    Overs=("O", "sum")
).reset_index()

# Convert cricket overs notation into legal balls

def overs_to_balls(value):
    whole = int(value)
    extra = round((value - whole) * 10)
    return whole * 6 + extra

q7["Legal_Balls"] = q7["Overs"].apply(overs_to_balls)

q7["Economy"] = np.where(
    q7["Legal_Balls"] > 0,
    q7["Runs_Conceded"] / (q7["Legal_Balls"] / 6),
    np.nan
)

top_bowlers = q7.sort_values(
    ["Wickets", "Economy"],
    ascending=[False, True]
).head(10)

print("\nTop Bowlers by Wickets:")
print(top_bowlers.to_string(index=False))

best_economy = q7[q7["Legal_Balls"] >= 72].nsmallest(10, "Economy")

print("\nBest Economy Bowlers (Minimum 12 Overs):")
print(best_economy.to_string(index=False))

plt.figure(figsize=(10, 6))
sns.barplot(data=top_bowlers, x="Wickets", y="Bowler")
plt.title("Top 10 Bowlers by Wickets")
plt.tight_layout()
plt.savefig("Results/Q7_Top_Bowlers.png")
plt.show()

# ==========================================
# Q8. BOUNDARY PERFORMANCE
# ==========================================

print("\n========== Q8: BOUNDARY PERFORMANCE ==========")

q8 = bat.groupby("Player").agg(
    Runs=("R", "sum"),
    Balls=("B", "sum"),
    Fours=("4s", "sum"),
    Sixes=("6s", "sum")
).reset_index()

q8["Boundary_Runs"] = q8["Fours"] * 4 + q8["Sixes"] * 6

q8["Boundary_Percentage"] = np.where(
    q8["Runs"] > 0,
    q8["Boundary_Runs"] / q8["Runs"] * 100,
    0
)

q8["Strike_Rate"] = np.where(
    q8["Balls"] > 0,
    q8["Runs"] / q8["Balls"] * 100,
    0
)

q8 = q8.sort_values("Boundary_Runs", ascending=False)

print(q8.head(10).to_string(index=False))

plt.figure(figsize=(10, 6))
sns.barplot(data=q8.head(10), x="Boundary_Runs", y="Player")
plt.title("Top Players by Boundary Runs")
plt.tight_layout()
plt.savefig("Results/Q8_Boundary_Runs.png")
plt.show()

plt.figure(figsize=(8, 6))
sns.scatterplot(data=q8, x="Boundary_Runs", y="Strike_Rate")
plt.title("Boundary Runs vs Strike Rate")
plt.savefig("Results/Q8_Scatter.png")
plt.show()

# ==========================================
# Q9. PLAYER PERFORMANCE SCORE
# ==========================================

print("\n========== Q9: PLAYER PERFORMANCE RANKING ==========")

q9 = bat.groupby("Player").agg(
    Runs=("R", "sum"),
    Balls=("B", "sum"),
    Fours=("4s", "sum"),
    Sixes=("6s", "sum")
).reset_index()

q9["Strike_Rate"] = np.where(
    q9["Balls"] > 0,
    q9["Runs"] / q9["Balls"] * 100,
    0
)

features = ["Runs", "Strike_Rate", "Fours", "Sixes", "Balls"]

for col in features:
    minimum = q9[col].min()
    maximum = q9[col].max()

    if maximum != minimum:
        q9[col + "_Norm"] = (q9[col] - minimum) / (maximum - minimum)
    else:
        q9[col + "_Norm"] = 0

q9["Performance_Score"] = (
    0.30 * q9["Runs_Norm"] +
    0.25 * q9["Strike_Rate_Norm"] +
    0.15 * q9["Fours_Norm"] +
    0.15 * q9["Sixes_Norm"] +
    0.15 * q9["Balls_Norm"]
) * 100

q9 = q9.sort_values("Performance_Score", ascending=False)

print(q9.head(20).to_string(index=False))

plt.figure(figsize=(11, 7))
sns.barplot(data=q9.head(20), x="Performance_Score", y="Player")
plt.title("Top 20 Player Performance Ranking")
plt.tight_layout()
plt.savefig("Results/Q9_Performance.png")
plt.show()

# ==========================================
# Q10. ALL-ROUNDER PERFORMANCE
# ==========================================

print("\n========== Q10: ALL-ROUNDER ANALYSIS ==========")

bat_stats = bat.groupby("Player").agg(
    Batting_Runs=("R", "sum"),
    Batting_Balls=("B", "sum"),
    Fours=("4s", "sum"),
    Sixes=("6s", "sum")
).reset_index()

bat_stats["Batting_SR"] = np.where(
    bat_stats["Batting_Balls"] > 0,
    bat_stats["Batting_Runs"] / bat_stats["Batting_Balls"] * 100,
    0
)

bowl_stats = bowl.groupby("Bowler").agg(
    Wickets=("W", "sum"),
    Runs_Conceded=("R", "sum"),
    Overs=("O", "sum")
).reset_index()

bowl_stats["Legal_Balls"] = bowl_stats["Overs"].apply(overs_to_balls)

bowl_stats["Economy"] = np.where(
    bowl_stats["Legal_Balls"] > 0,
    bowl_stats["Runs_Conceded"] / (bowl_stats["Legal_Balls"] / 6),
    np.nan
)

allrounder = pd.merge(
    bat_stats,
    bowl_stats,
    left_on="Player",
    right_on="Bowler",
    how="inner"
)

allrounder = allrounder[
    (allrounder["Batting_Runs"] > 0) &
    (allrounder["Wickets"] > 0)
].copy()

if not allrounder.empty:

    score_cols = [
        "Batting_Runs", "Batting_SR", "Wickets",
        "Economy", "Fours", "Sixes"
    ]

    for col in score_cols:
        minimum = allrounder[col].min()
        maximum = allrounder[col].max()

        if maximum > minimum:
            allrounder[col + "_Norm"] = (
                (allrounder[col] - minimum) / (maximum - minimum)
            )
        else:
            allrounder[col + "_Norm"] = 0

    allrounder["Allrounder_Score"] = (
        0.25 * allrounder["Batting_Runs_Norm"] +
        0.15 * allrounder["Batting_SR_Norm"] +
        0.25 * allrounder["Wickets_Norm"] +
        0.15 * (1 - allrounder["Economy_Norm"]) +
        0.10 * allrounder["Fours_Norm"] +
        0.10 * allrounder["Sixes_Norm"]
    ) * 100

    allrounder = allrounder.sort_values(
        "Allrounder_Score", ascending=False
    )

    print(allrounder[[
        "Player", "Batting_Runs", "Batting_SR",
        "Wickets", "Economy", "Allrounder_Score"
    ]].head(10).to_string(index=False))

    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=allrounder.head(10),
        x="Allrounder_Score",
        y="Player"
    )
    plt.title("Top 10 All-Rounders")
    plt.tight_layout()
    plt.savefig("Results/Q10_Allrounder.png")
    plt.show()

else:
    print("No players found with both batting and bowling contributions.")

# ==========================================
# 4. SAVE ALL RESULTS
# ==========================================

results = {
    "Q1_Top_Batsmen": q1,
    "Q2_Strike_Rate": q2,
    "Q3_Boundaries": q3,
    "Q4_Team_Wins": q4,
    "Q5_Highest_Scorer": q5,
    "Q6_Chasing": q6,
    "Q7_Bowlers": q7,
    "Q8_Boundary": q8,
    "Q9_Performance": q9,
    "Q10_Allrounder": allrounder
}

with pd.ExcelWriter("Results/Complete_Analysis.xlsx") as writer:
    for name, data in results.items():
        data.to_excel(writer, sheet_name=name[:31], index=False)

print("\n==========================================")
print("ALL 10 QUESTIONS ANALYSIS COMPLETED")
print("Results saved in the Results folder.")
print("==========================================")
