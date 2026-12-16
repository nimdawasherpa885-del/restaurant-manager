
# ============================================================
# MOBILE SALES DATASET ANALYSIS (Q1-Q10)
# ============================================================

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")

# ============================================================
# 1. LOAD DATASET
# ============================================================

FILE = "mobile_sales.xlsx"
OUTPUT = "Mobile_Sales_Results"

os.makedirs(OUTPUT, exist_ok=True)

df = pd.read_excel(FILE, sheet_name="Sales")

print("\n========== DATASET OVERVIEW ==========")
print("Original Shape:", df.shape)
print("\nColumns:", df.columns.tolist())
print("\nMissing Values:\n", df.isnull().sum())
print("\nDuplicate Rows:", df.duplicated().sum())

# ============================================================
# 2. DATA CLEANING
# ============================================================

df.drop_duplicates(inplace=True)

text_columns = ["Brands", "Models", "Colors", "Mobile"]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()

numeric_columns = [
    "Memory",
    "Storage",
    "Selling Price",
    "Original Price",
    "Discount",
    "Rating"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove invalid essential records
df.dropna(
    subset=[
        "Brands",
        "Models",
        "Mobile",
        "Selling Price",
        "Original Price",
        "Rating"
    ],
    inplace=True
)

# Remove invalid prices and ratings
df = df[
    (df["Selling Price"] > 0) &
    (df["Original Price"] > 0) &
    (df["Rating"] >= 0) &
    (df["Rating"] <= 5)
].copy()

# Invalid specifications remain missing
df.loc[df["Memory"] <= 0, "Memory"] = np.nan
df.loc[df["Storage"] <= 0, "Storage"] = np.nan

# Calculate discount using original and selling prices
df["Calculated_Discount"] = (
    df["Original Price"] - df["Selling Price"]
).clip(lower=0)

df["Discount_Percentage"] = (
    df["Calculated_Discount"] /
    df["Original Price"] * 100
)

# Check original discount column consistency
df["Discount_Difference"] = (
    df["Discount"] - df["Calculated_Discount"]
)

print("\nCleaned Dataset Shape:", df.shape)
print("\nMissing Values After Cleaning:")
print(df.isnull().sum())

print("\nData Cleaning Completed!")

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def minmax(series):
    minimum = series.min()
    maximum = series.max()

    if maximum == minimum:
        return pd.Series(0.0, index=series.index)

    return (series - minimum) / (maximum - minimum)


def save_chart(filename):
    plt.tight_layout()
    plt.savefig(
        os.path.join(OUTPUT, filename),
        dpi=300,
        bbox_inches="tight"
    )
    plt.show()
    plt.close()


# ============================================================
# Q1. BRAND WITH HIGHEST NUMBER OF MOBILE MODELS
# ============================================================

print("\n========== Q1: BRAND-WISE MODEL COUNT ==========")

q1 = df.groupby("Brands").agg(
    Total_Records=("Models", "count"),
    Unique_Models=("Models", "nunique")
).reset_index()

q1 = q1.sort_values(
    "Unique_Models",
    ascending=False
)

print(q1.to_string(index=False))

print("\nBrand with Highest Unique Models:")
print(q1.iloc[0].to_string())

plt.figure(figsize=(12, 7))

sns.barplot(
    data=q1,
    x="Unique_Models",
    y="Brands",
    color="steelblue"
)

plt.title("Mobile Models by Brand")
plt.xlabel("Number of Unique Models")
plt.ylabel("Brand")

save_chart("Q1_Brand_Model_Count.png")


# ============================================================
# Q2. TOP 10 MOBILE MODELS BY SELLING PRICE
# ============================================================

print("\n========== Q2: TOP 10 EXPENSIVE MOBILES ==========")

q2 = df.nlargest(
    10,
    "Selling Price"
)[
    [
        "Brands",
        "Models",
        "Mobile",
        "Selling Price",
        "Original Price",
        "Rating"
    ]
].copy()

print(q2.to_string(index=False))

plt.figure(figsize=(12, 7))

sns.barplot(
    data=q2,
    x="Selling Price",
    y="Mobile",
    color="darkorange"
)

plt.title("Top 10 Expensive Mobile Models")
plt.xlabel("Selling Price (INR)")
plt.ylabel("Mobile Model")

save_chart("Q2_Top_10_Expensive.png")


# ============================================================
# Q3. AVERAGE SELLING PRICE BY BRAND
# ============================================================

print("\n========== Q3: AVERAGE SELLING PRICE ==========")

q3 = df.groupby("Brands").agg(
    Average_Price=("Selling Price", "mean"),
    Minimum_Price=("Selling Price", "min"),
    Maximum_Price=("Selling Price", "max"),
    Total_Models=("Models", "nunique")
).reset_index()

q3 = q3.sort_values(
    "Average_Price",
    ascending=False
)

print(q3.round(2).to_string(index=False))

plt.figure(figsize=(12, 7))

sns.barplot(
    data=q3,
    x="Average_Price",
    y="Brands",
    color="seagreen"
)

plt.title("Average Selling Price by Brand")
plt.xlabel("Average Price (INR)")
plt.ylabel("Brand")

save_chart("Q3_Average_Price.png")


# ============================================================
# Q4. HIGHEST AVERAGE DISCOUNT BY BRAND
# ============================================================

print("\n========== Q4: AVERAGE DISCOUNT ==========")

q4 = df.groupby("Brands").agg(
    Average_Discount=("Calculated_Discount", "mean"),
    Average_Discount_Percentage=("Discount_Percentage", "mean"),
    Total_Models=("Models", "count")
).reset_index()

q4 = q4.sort_values(
    "Average_Discount",
    ascending=False
)

print(q4.round(2).to_string(index=False))

print("\nHighest Average Discount Brand:")
print(q4.iloc[0].to_string())

plt.figure(figsize=(12, 7))

sns.barplot(
    data=q4,
    x="Average_Discount",
    y="Brands",
    color="purple"
)

plt.title("Average Discount by Brand")
plt.xlabel("Average Discount (INR)")
plt.ylabel("Brand")

save_chart("Q4_Average_Discount.png")


# ============================================================
# Q5. CUSTOMER RATING VS SELLING PRICE
# ============================================================

print("\n========== Q5: RATING AND PRICE ANALYSIS ==========")

q5 = df.groupby("Brands").agg(
    Average_Rating=("Rating", "mean"),
    Average_Selling_Price=("Selling Price", "mean"),
    Total_Models=("Models", "nunique")
).reset_index()

q5 = q5.sort_values(
    "Average_Rating",
    ascending=False
)

print(q5.round(2).to_string(index=False))

print("\nHighest Rated Brand:")
print(q5.iloc[0].to_string())

plt.figure(figsize=(12, 7))

sns.scatterplot(
    data=q5,
    x="Average_Selling_Price",
    y="Average_Rating",
    hue="Brands",
    size="Total_Models",
    sizes=(50, 250)
)

plt.title("Brand Rating vs Average Selling Price")
plt.xlabel("Average Selling Price (INR)")
plt.ylabel("Average Rating")

save_chart("Q5_Rating_vs_Price.png")


# ============================================================
# Q6. STORAGE CAPACITY VS AVERAGE SELLING PRICE
# ============================================================

print("\n========== Q6: STORAGE ANALYSIS ==========")

storage_data = df.dropna(
    subset=["Storage"]
).copy()

q6 = storage_data.groupby("Storage").agg(
    Average_Selling_Price=("Selling Price", "mean"),
    Average_Rating=("Rating", "mean"),
    Total_Mobiles=("Mobile", "count")
).reset_index()

q6 = q6.sort_values("Storage")

print(q6.round(2).to_string(index=False))

plt.figure(figsize=(12, 7))

sns.lineplot(
    data=q6,
    x="Storage",
    y="Average_Selling_Price",
    marker="o"
)

plt.title("Storage Capacity vs Average Selling Price")
plt.xlabel("Storage Capacity (GB)")
plt.ylabel("Average Selling Price (INR)")

save_chart("Q6_Storage_vs_Price.png")

plt.figure(figsize=(12, 7))

sns.boxplot(
    data=storage_data,
    x="Storage",
    y="Selling Price"
)

plt.title("Selling Price Distribution by Storage")
plt.xlabel("Storage (GB)")
plt.ylabel("Selling Price (INR)")
plt.xticks(rotation=45)

save_chart("Q6_Storage_Boxplot.png")


# ============================================================
# Q7. HIGHEST DISCOUNT AMOUNT AND PERCENTAGE
# ============================================================

print("\n========== Q7: DISCOUNT ANALYSIS ==========")

q7 = df[
    [
        "Brands",
        "Models",
        "Mobile",
        "Original Price",
        "Selling Price",
        "Calculated_Discount",
        "Discount_Percentage"
    ]
].copy()

top_discount_amount = q7.nlargest(
    10,
    "Calculated_Discount"
)

top_discount_percentage = q7.nlargest(
    10,
    "Discount_Percentage"
)

print("\nTop 10 Discount Amounts:")
print(top_discount_amount.round(2).to_string(index=False))

print("\nTop 10 Discount Percentages:")
print(top_discount_percentage.round(2).to_string(index=False))

plt.figure(figsize=(12, 7))

sns.barplot(
    data=top_discount_amount,
    x="Calculated_Discount",
    y="Mobile",
    color="crimson"
)

plt.title("Top 10 Discount Amounts")
plt.xlabel("Discount Amount (INR)")
plt.ylabel("Mobile")

save_chart("Q7_Discount_Amount.png")

plt.figure(figsize=(12, 7))

sns.barplot(
    data=top_discount_percentage,
    x="Discount_Percentage",
    y="Mobile",
    color="darkorange"
)

plt.title("Top 10 Discount Percentages")
plt.xlabel("Discount Percentage (%)")
plt.ylabel("Mobile")

save_chart("Q7_Discount_Percentage.png")


# ============================================================
# Q8. BEST MEMORY AND STORAGE COMBINATION
# ============================================================

print("\n========== Q8: MEMORY AND STORAGE ==========")

spec_data = df.dropna(
    subset=["Memory", "Storage"]
).copy()

q8 = spec_data.groupby(
    ["Memory", "Storage"]
).agg(
    Average_Selling_Price=("Selling Price", "mean"),
    Average_Rating=("Rating", "mean"),
    Total_Mobiles=("Mobile", "count")
).reset_index()

# Avoid groups with too few records
q8 = q8[
    q8["Total_Mobiles"] >= 3
].copy()

if not q8.empty:

    q8["Rating_Score"] = minmax(
        q8["Average_Rating"]
    )

    q8["Price_Score"] = 1 - minmax(
        q8["Average_Selling_Price"]
    )

    q8["Balance_Score"] = (
        0.60 * q8["Rating_Score"] +
        0.40 * q8["Price_Score"]
    ) * 100

    q8 = q8.sort_values(
        "Balance_Score",
        ascending=False
    )

    print(q8.round(2).to_string(index=False))

    print("\nBest Combination:")
    print(q8.iloc[0].to_string())

    q8_top = q8.head(10).copy()

    q8_top["Configuration"] = q8_top.apply(
        lambda row:
        f"{row['Memory']}GB RAM / {row['Storage']}GB",
        axis=1
    )

    plt.figure(figsize=(12, 7))

    sns.barplot(
        data=q8_top,
        x="Balance_Score",
        y="Configuration",
        color="seagreen"
    )

    plt.title("Best Memory and Storage Combination")
    plt.xlabel("Balance Score")
    plt.ylabel("Configuration")

    save_chart("Q8_Memory_Storage.png")

else:
    print("Insufficient valid memory-storage combinations.")


# ============================================================
# Q9. TOP 10 VALUE FOR MONEY MOBILE MODELS
# ============================================================

print("\n========== Q9: VALUE FOR MONEY ANALYSIS ==========")

q9 = df.dropna(
    subset=["Memory", "Storage"]
).copy()

# Lower selling price is better
q9["Price_Score"] = 1 - minmax(
    q9["Selling Price"]
)

# Higher discount is better
q9["Discount_Score"] = minmax(
    q9["Discount_Percentage"]
)

# Higher storage is better
q9["Storage_Score"] = minmax(
    q9["Storage"]
)

# Higher memory is better
q9["Memory_Score"] = minmax(
    q9["Memory"]
)

# Higher customer rating is better
q9["Rating_Score"] = minmax(
    q9["Rating"]
)

# Weighted Value Score
#
# Selling Price = 20%
# Discount = 15%
# Storage = 20%
# Memory = 15%
# Rating = 30%

q9["Value_Score"] = (
    0.20 * q9["Price_Score"] +
    0.15 * q9["Discount_Score"] +
    0.20 * q9["Storage_Score"] +
    0.15 * q9["Memory_Score"] +
    0.30 * q9["Rating_Score"]
) * 100

q9 = q9.sort_values(
    "Value_Score",
    ascending=False
)

top_value = q9.head(10).copy()

print("\nTop 10 Best Value-for-Money Mobiles:")

print(
    top_value[
        [
            "Brands",
            "Mobile",
            "Memory",
            "Storage",
            "Selling Price",
            "Discount_Percentage",
            "Rating",
            "Value_Score"
        ]
    ].round(2).to_string(index=False)
)

plt.figure(figsize=(13, 7))

sns.barplot(
    data=top_value,
    x="Value_Score",
    y="Mobile",
    color="steelblue"
)

plt.title("Top 10 Best Value-for-Money Mobiles")
plt.xlabel("Value Score (0-100)")
plt.ylabel("Mobile Model")

save_chart("Q9_Value_For_Money.png")


# ============================================================
# Q10. GOOD PRODUCT CLASSIFICATION
# ============================================================

print("\n========== Q10: GOOD PRODUCT ANALYSIS ==========")

# The dataset does not provide a clearly documented
# Good Product target label.
#
# Proxy definition:
# Rating >= 4.0 : Good Product
# Rating < 4.0  : Not Good Product
#
# Rating is excluded from predictors to avoid leakage.

q10 = df.dropna(
    subset=[
        "Selling Price",
        "Discount_Percentage",
        "Memory",
        "Storage",
        "Rating"
    ]
).copy()

q10["Good_Product"] = (
    q10["Rating"] >= 4.0
).astype(int)

print("\nClassification Rule:")
print("Rating >= 4.0 = Good Product")
print("Rating < 4.0 = Not Good Product")

print("\nClass Distribution:")
print(q10["Good_Product"].value_counts())

features = [
    "Selling Price",
    "Discount_Percentage",
    "Memory",
    "Storage"
]

X = q10[features]
y = q10["Good_Product"]

importance = pd.DataFrame(
    columns=["Feature", "Importance"]
)

if y.nunique() == 2 and y.value_counts().min() >= 2:

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    # Feature Importance
    importance = pd.DataFrame({
        "Feature": features,
        "Importance": model.feature_importances_
    })

    importance = importance.sort_values(
        "Importance",
        ascending=False
    )

    print("\nFeature Importance:")
    print(importance.to_string(index=False))

    plt.figure(figsize=(10, 6))

    sns.barplot(
        data=importance,
        x="Importance",
        y="Feature",
        color="teal"
    )

    plt.title("Good Product Feature Importance")
    plt.xlabel("Feature Importance")
    plt.ylabel("Factors")

    save_chart("Q10_Feature_Importance.png")

    # Confusion Matrix
    cm = confusion_matrix(
        y_test,
        predictions
    )

    plt.figure(figsize=(7, 5))

    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Not Good", "Good"],
        yticklabels=["Not Good", "Good"]
    )

    plt.title("Good Product Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")

    save_chart("Q10_Confusion_Matrix.png")

else:
    print("Classification requires both target classes.")


# ============================================================
# 11. ADDITIONAL STATISTICAL ANALYSIS
# ============================================================

print("\n========== ADDITIONAL STATISTICS ==========")

summary_columns = [
    "Selling Price",
    "Original Price",
    "Calculated_Discount",
    "Discount_Percentage",
    "Rating",
    "Memory",
    "Storage"
]

print(
    df[summary_columns].describe().round(2)
)

# Correlation Heatmap

plt.figure(figsize=(11, 8))

sns.heatmap(
    df[summary_columns].corr(),
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5
)

plt.title("Mobile Sales Correlation Heatmap")

save_chart("Correlation_Heatmap.png")

# Selling Price Distribution

plt.figure(figsize=(10, 6))

sns.histplot(
    df["Selling Price"],
    bins=30,
    kde=True
)

plt.title("Selling Price Distribution")
plt.xlabel("Selling Price (INR)")
plt.ylabel("Frequency")

save_chart("Selling_Price_Distribution.png")


# ============================================================
# 12. SAVE ALL RESULTS
# ============================================================

print("\n========== SAVING RESULTS ==========")

results = {
    "Q1_Brand_Models": q1,
    "Q2_Top_Expensive": q2,
    "Q3_Average_Price": q3,
    "Q4_Average_Discount": q4,
    "Q5_Rating_Price": q5,
    "Q6_Storage_Price": q6,
    "Q7_Discount_Amount": top_discount_amount,
    "Q7_Discount_Percentage": top_discount_percentage,
    "Q8_Memory_Storage": q8,
    "Q9_Value_For_Money": top_value,
    "Q10_Feature_Importance": importance
}

# Save CSV results

for name, data in results.items():

    data.to_csv(
        os.path.join(OUTPUT, name + ".csv"),
        index=False
    )

# Save Excel workbook

with pd.ExcelWriter(
    os.path.join(
        OUTPUT,
        "Complete_Mobile_Sales_Analysis.xlsx"
    )
) as writer:

    for name, data in results.items():

        data.to_excel(
            writer,
            sheet_name=name[:31],
            index=False
        )

# Save cleaned dataset

df.to_csv(
    os.path.join(
        OUTPUT,
        "Cleaned_Mobile_Sales_Dataset.csv"
    ),
    index=False
)

print("\n==========================================")
print("ALL 10 QUESTIONS ANALYSIS COMPLETED!")
print("==========================================")

print("\nOutput Folder:", OUTPUT)
print("CSV Results Saved Successfully.")
print("Excel Analysis Saved Successfully.")
print("Graphs Saved Successfully.")
print("Cleaned Dataset Saved Successfully.")

print("\nTHANK YOU!")