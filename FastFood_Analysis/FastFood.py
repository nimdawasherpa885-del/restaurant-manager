
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# =====================================================
# 1. LOAD DATASET
# =====================================================

FILE = "fastfood.csv"
OUTPUT = "FastFood_Results"

os.makedirs(OUTPUT, exist_ok=True)
sns.set_theme(style="whitegrid")

df = pd.read_csv(FILE)

print("\n========== DATASET OVERVIEW ==========")
print("Shape:", df.shape)
print("\nColumns:", df.columns.tolist())
print("\nMissing Values:\n", df.isnull().sum())
print("\nDuplicate Rows:", df.duplicated().sum())

# =====================================================
# 2. DATA CLEANING
# =====================================================

df.drop_duplicates(inplace=True)

df["restaurant"] = df["restaurant"].astype(str).str.strip()
df["item"] = df["item"].astype(str).str.strip()
df["salad"] = df["salad"].astype(str).str.strip()

numeric_cols = [
    "calories", "cal_fat", "total_fat", "sat_fat",
    "trans_fat", "cholesterol", "sodium",
    "total_carb", "fiber", "sugar", "protein",
    "vit_a", "vit_c", "calcium"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Keep original missing-value information
print("\nMissing Values After Duplicate Removal:")
print(df.isnull().sum())

# Fill missing values in selected nutrition columns
# Median imputation is used for scoring calculations.
for col in numeric_cols:
    df[col] = df[col].fillna(df[col].median())

print("\nData Cleaning Completed!")
print("Cleaned Dataset Shape:", df.shape)

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def minmax(series):
    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:
        return pd.Series(0.0, index=series.index)

    return (series - minimum) / (maximum - minimum)


def save_bar(data, x, y, title, filename, color="steelblue"):
    plt.figure(figsize=(11, 6))

    sns.barplot(
        data=data,
        x=x,
        y=y,
        color=color
    )

    plt.title(title)
    plt.tight_layout()
    plt.savefig(f"{OUTPUT}/{filename}", dpi=300)
    plt.show()
    plt.close()


# =====================================================
# Q1. RESTAURANT WITH HIGHEST NUMBER OF FOOD ITEMS
# =====================================================

print("\n========== Q1: FOOD ITEMS BY RESTAURANT ==========")

q1 = df.groupby("restaurant").agg(
    Total_Items=("item", "count"),
    Unique_Items=("item", "nunique")
).reset_index()

q1 = q1.sort_values("Total_Items", ascending=False)

print(q1.to_string(index=False))

print("\nRestaurant with Highest Food Items:")
print(q1.iloc[0])

save_bar(
    q1,
    "Total_Items",
    "restaurant",
    "Number of Food Items by Restaurant",
    "Q1_Restaurant_Items.png"
)


# =====================================================
# Q2. TOP 10 FOOD ITEMS BY CALORIES
# =====================================================

print("\n========== Q2: TOP 10 HIGHEST CALORIE ITEMS ==========")

q2 = df.nlargest(10, "calories")[
    ["restaurant", "item", "calories"]
].copy()

print(q2.to_string(index=False))

save_bar(
    q2,
    "calories",
    "item",
    "Top 10 Highest Calorie Food Items",
    "Q2_Top_Calories.png",
    "darkred"
)


# =====================================================
# Q3. AVERAGE CALORIES FOR EACH RESTAURANT
# =====================================================

print("\n========== Q3: AVERAGE CALORIES ==========")

q3 = df.groupby("restaurant").agg(
    Average_Calories=("calories", "mean"),
    Total_Items=("item", "count")
).reset_index()

q3 = q3.sort_values(
    "Average_Calories",
    ascending=False
)

print(q3.round(2).to_string(index=False))

save_bar(
    q3,
    "Average_Calories",
    "restaurant",
    "Average Calories by Restaurant",
    "Q3_Average_Calories.png"
)


# =====================================================
# Q4. RESTAURANT WITH HIGHEST AVERAGE PROTEIN
# =====================================================

print("\n========== Q4: AVERAGE PROTEIN ==========")

q4 = df.groupby("restaurant").agg(
    Average_Protein=("protein", "mean")
).reset_index()

q4 = q4.sort_values(
    "Average_Protein",
    ascending=False
)

print(q4.round(2).to_string(index=False))

print("\nHighest Average Protein Restaurant:")
print(q4.iloc[0])

save_bar(
    q4,
    "Average_Protein",
    "restaurant",
    "Average Protein by Restaurant",
    "Q4_Average_Protein.png",
    "seagreen"
)


# =====================================================
# Q5. HIGHEST AND LOWEST AVERAGE TOTAL FAT
# =====================================================

print("\n========== Q5: TOTAL FAT ANALYSIS ==========")

q5 = df.groupby("restaurant").agg(
    Average_Total_Fat=("total_fat", "mean")
).reset_index()

q5 = q5.sort_values(
    "Average_Total_Fat",
    ascending=False
)

print(q5.round(2).to_string(index=False))

print("\nHighest Average Fat:")
print(q5.iloc[0])

print("\nLowest Average Fat:")
print(q5.iloc[-1])

save_bar(
    q5,
    "Average_Total_Fat",
    "restaurant",
    "Average Total Fat by Restaurant",
    "Q5_Total_Fat.png",
    "darkorange"
)


# =====================================================
# Q6. FOOD ITEMS WITH HIGHEST SUGAR
# =====================================================

print("\n========== Q6: HIGHEST SUGAR FOOD ITEMS ==========")

max_sugar = df["sugar"].max()

q6 = df[df["sugar"] == max_sugar][
    ["restaurant", "item", "sugar", "calories"]
].copy()

print("Maximum Sugar:", max_sugar)
print("\nFood Items with Highest Sugar:")
print(q6.to_string(index=False))

save_bar(
    q6,
    "sugar",
    "item",
    "Food Items with Highest Sugar",
    "Q6_Highest_Sugar.png",
    "purple"
)


# =====================================================
# Q7. SALAD VS OTHER NUTRITION COMPARISON
# =====================================================

print("\n========== Q7: SALAD VS OTHER ==========")

q7 = df.groupby("salad").agg(
    Average_Calories=("calories", "mean"),
    Average_Fat=("total_fat", "mean"),
    Average_Carbs=("total_carb", "mean"),
    Average_Protein=("protein", "mean"),
    Total_Items=("item", "count")
).reset_index()

print(q7.round(2).to_string(index=False))

categories = df["salad"].dropna().unique()

if "Salad" in categories and "Other" in categories:

    q7_plot = q7.melt(
        id_vars="salad",
        value_vars=[
            "Average_Calories",
            "Average_Fat",
            "Average_Carbs",
            "Average_Protein"
        ],
        var_name="Nutrition",
        value_name="Average_Value"
    )

    plt.figure(figsize=(11, 6))

    sns.barplot(
        data=q7_plot,
        x="Nutrition",
        y="Average_Value",
        hue="salad"
    )

    plt.title("Salad vs Other Nutrition Comparison")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT}/Q7_Salad_Comparison.png", dpi=300)
    plt.show()
    plt.close()

else:
    print("\nCOMPARISON NOT POSSIBLE!")
    print("The dataset does not contain both Salad and Other categories.")
    print("Available categories:", list(categories))


# =====================================================
# Q8. BEST COMBINATION OF LOW CALORIES AND HIGH PROTEIN
# =====================================================

print("\n========== Q8: LOW CALORIES AND HIGH PROTEIN ==========")

q8 = df.groupby("restaurant").agg(
    Average_Calories=("calories", "mean"),
    Average_Protein=("protein", "mean"),
    Average_Fat=("total_fat", "mean"),
    Average_Sugar=("sugar", "mean"),
    Average_Fiber=("fiber", "mean"),
    Total_Items=("item", "count")
).reset_index()

# Lower calories = better
q8["Calories_Score"] = 1 - minmax(
    q8["Average_Calories"]
)

# Higher protein = better
q8["Protein_Score"] = minmax(
    q8["Average_Protein"]
)

# Equal weight for calories and protein
q8["Nutrition_Score"] = (
    0.50 * q8["Calories_Score"] +
    0.50 * q8["Protein_Score"]
) * 100

q8 = q8.sort_values(
    "Nutrition_Score",
    ascending=False
)

print(q8.round(2).to_string(index=False))

print("\nBest Restaurant for Low Calories and High Protein:")
print(q8.iloc[0].to_string())

save_bar(
    q8,
    "Nutrition_Score",
    "restaurant",
    "Best Low Calories and High Protein Restaurant",
    "Q8_Nutrition_Score.png",
    "seagreen"
)


# =====================================================
# Q9. HEALTH RISK SCORE - 10 LEAST HEALTHY ITEMS
# =====================================================

print("\n========== Q9: HEALTH RISK SCORE ==========")

q9 = df[
    [
        "restaurant", "item", "calories",
        "total_fat", "sat_fat", "trans_fat",
        "cholesterol", "sodium"
    ]
].copy()

# Normalize all risk factors
risk_features = [
    "calories",
    "total_fat",
    "sat_fat",
    "trans_fat",
    "cholesterol",
    "sodium"
]

for col in risk_features:
    q9[col + "_Norm"] = minmax(q9[col])

# Custom weighted health risk formula
q9["Health_Risk_Score"] = (
    0.20 * q9["calories_Norm"] +
    0.15 * q9["total_fat_Norm"] +
    0.20 * q9["sat_fat_Norm"] +
    0.20 * q9["trans_fat_Norm"] +
    0.10 * q9["cholesterol_Norm"] +
    0.15 * q9["sodium_Norm"]
) * 100

q9 = q9.sort_values(
    "Health_Risk_Score",
    ascending=False
)

top_risk = q9.head(10)

print("\nTop 10 Least Healthy Food Items:")
print(
    top_risk[
        [
            "restaurant",
            "item",
            "calories",
            "total_fat",
            "sat_fat",
            "trans_fat",
            "cholesterol",
            "sodium",
            "Health_Risk_Score"
        ]
    ].round(2).to_string(index=False)
)

save_bar(
    top_risk,
    "Health_Risk_Score",
    "item",
    "Top 10 Least Healthy Food Items",
    "Q9_Health_Risk.png",
    "darkred"
)


# =====================================================
# Q10. HEALTHIEST RESTAURANT OVERALL
# =====================================================

print("\n========== Q10: OVERALL RESTAURANT HEALTH SCORE ==========")

q10 = df.groupby("restaurant").agg(
    Calories=("calories", "mean"),
    Total_Fat=("total_fat", "mean"),
    Sugar=("sugar", "mean"),
    Sodium=("sodium", "mean"),
    Fiber=("fiber", "mean"),
    Protein=("protein", "mean"),
    Vitamin_A=("vit_a", "mean"),
    Vitamin_C=("vit_c", "mean"),
    Calcium=("calcium", "mean"),
    Total_Items=("item", "count")
).reset_index()

# Lower values are healthier for these nutrients
negative_features = [
    "Calories",
    "Total_Fat",
    "Sugar",
    "Sodium"
]

# Higher values are preferred for these nutrients
positive_features = [
    "Fiber",
    "Protein",
    "Vitamin_A",
    "Vitamin_C",
    "Calcium"
]

for col in negative_features:
    q10[col + "_Score"] = 1 - minmax(q10[col])

for col in positive_features:
    q10[col + "_Score"] = minmax(q10[col])

# Custom weighted health scoring system
q10["Health_Score"] = (
    0.20 * q10["Calories_Score"] +
    0.15 * q10["Total_Fat_Score"] +
    0.10 * q10["Sugar_Score"] +
    0.15 * q10["Sodium_Score"] +
    0.10 * q10["Fiber_Score"] +
    0.15 * q10["Protein_Score"] +
    0.05 * q10["Vitamin_A_Score"] +
    0.05 * q10["Vitamin_C_Score"] +
    0.05 * q10["Calcium_Score"]
) * 100

q10 = q10.sort_values(
    "Health_Score",
    ascending=False
).reset_index(drop=True)

q10["Rank"] = q10.index + 1

print("\nRestaurant Health Ranking:")
print(
    q10[
        [
            "Rank",
            "restaurant",
            "Calories",
            "Total_Fat",
            "Sugar",
            "Sodium",
            "Fiber",
            "Protein",
            "Health_Score"
        ]
    ].round(2).to_string(index=False)
)

print("\nHealthiest Restaurant:")
print(q10.iloc[0].to_string())

save_bar(
    q10,
    "Health_Score",
    "restaurant",
    "Overall Restaurant Health Ranking",
    "Q10_Healthiest_Restaurant.png",
    "seagreen"
)


# =====================================================
# 11. ADDITIONAL STATISTICAL ANALYSIS
# =====================================================

print("\n========== ADDITIONAL STATISTICAL ANALYSIS ==========")

print("\nNutrition Summary:")
print(df[numeric_cols].describe().round(2))

# Correlation Heatmap
plt.figure(figsize=(12, 9))

correlation = df[numeric_cols].corr()

sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5
)

plt.title("Nutritional Correlation Heatmap")
plt.tight_layout()
plt.savefig(
    f"{OUTPUT}/Correlation_Heatmap.png",
    dpi=300
)
plt.show()
plt.close()

# Calories Distribution
plt.figure(figsize=(9, 5))

sns.histplot(
    df["calories"],
    bins=25,
    kde=True
)

plt.title("Calories Distribution")
plt.xlabel("Calories")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig(
    f"{OUTPUT}/Calories_Distribution.png",
    dpi=300
)
plt.show()
plt.close()


# =====================================================
# 12. SAVE ALL RESULTS
# =====================================================

print("\n========== SAVING RESULTS ==========")

results = {
    "Q1_Restaurant_Items": q1,
    "Q2_Top_Calories": q2,
    "Q3_Average_Calories": q3,
    "Q4_Average_Protein": q4,
    "Q5_Total_Fat": q5,
    "Q6_Highest_Sugar": q6,
    "Q7_Salad_Comparison": q7,
    "Q8_Nutrition_Score": q8,
    "Q9_Health_Risk": q9,
    "Q10_Health_Ranking": q10
}

for name, data in results.items():
    data.to_csv(
        f"{OUTPUT}/{name}.csv",
        index=False
    )

# Save all results into one Excel workbook
with pd.ExcelWriter(
    f"{OUTPUT}/Complete_FastFood_Analysis.xlsx"
) as writer:

    for name, data in results.items():
        data.to_excel(
            writer,
            sheet_name=name[:31],
            index=False
        )

# Save cleaned dataset
df.to_csv(
    f"{OUTPUT}/Cleaned_FastFood_Dataset.csv",
    index=False
)

print("\n==========================================")
print("ALL 10 QUESTIONS ANALYSIS COMPLETED!")
print("==========================================")

print("\nResults Folder:", OUTPUT)
print("All CSV files saved successfully.")
print("Complete Excel Report saved successfully.")
print("All Graphs saved successfully.")

print("\nTHANK YOU!")
