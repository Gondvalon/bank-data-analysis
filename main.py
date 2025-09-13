import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

def load_data(data_dir):
    # Create list of all csv files in the give directory
    csv_files = list(data_dir.glob("*.csv"))

    # df = pd.read_csv(csv_files[0], sep=";", on_bad_lines="skip", dtype=str, keep_default_na=True)
    # print(df.head())
    # Concatenate the file data into a single dataframe
    df = pd.concat((pd.read_csv(f, sep=";") for f in csv_files), ignore_index=True)

    return df

def preprocess_df(df, category_rules):
    # TODO: ensure no double days
    # Convert the Saldo nach Buchung strings to float types
    df['Saldo nach Buchung'] = (
        df['Saldo nach Buchung']
        .str.replace('.', '', regex=False)  # remove thousands separator
        .str.replace(',', '.', regex=False)  # convert decimal comma to dot
        .astype(float)  # convert to numeric
    )

    # Convert the Betrag strings to float types
    df['Betrag'] = (
        df['Betrag']
        .str.replace('.', '', regex=False)  # remove thousands separator
        .str.replace(',', '.', regex=False)  # convert decimal comma to dot
        .astype(float)
    )

    # Create new column named category for later categorization
    df["category"] = df.apply(
        lambda row: categorize_transaction(row["Name Zahlungsbeteiligter"], row["Verwendungszweck"], category_rules),
        axis=1
    )

    return df

def categorize_transaction(name, purpose, category_rules):
    # TODO: Check if all categories are properly distingished
    text = f"{name} {purpose}".lower()

    # For name and purpose, check if word of category exists in it, to return category
    for category, keywords in category_rules.items():
        if any(keyword in text for keyword in keywords):
            return category
    return "Other"

def visualize_saldo(df):
    # Make sure your dates are datetime objects
    df['Buchungstag'] = pd.to_datetime(df['Buchungstag'], dayfirst=True)  # adjust if needed

    # Sort by date
    df = df.sort_values('Buchungstag')

    # Plot
    plt.figure(figsize=(12, 6))
    plt.plot(df['Buchungstag'], df['Saldo nach Buchung'], marker='o', linestyle='-')
    plt.xlabel('Buchungstag')
    plt.ylabel('Saldo nach Buchung')
    plt.title('Saldo nach Buchung über die Zeit')
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def visualize_monthly_fluctuation(df):
    # Create month column
    df['month'] = df['Buchungstag'].dt.to_period('M')  # or .dt.month for just number

    # Aggregate sums per month
    monthly = df.groupby('month')['Betrag'].agg([
        ('Income', lambda x: x[x > 0].sum()),
        ('Expenses', lambda x: x[x < 0].sum())
    ]).reset_index()

    # Plot
    plt.figure(figsize=(12, 6))
    bars_income = plt.bar(monthly['month'].astype(str), monthly['Income'], label='Income', color='green')
    bars_expenses = plt.bar(monthly['month'].astype(str), monthly['Expenses'], label='Expenses', color='red')

    # Add values on bars
    for bar in bars_income:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, height, f'{height:,.0f}', ha='center', va='bottom')

    for bar in bars_expenses:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, height, f'{height:,.0f}', ha='center', va='bottom')

    # Customize axis
    plt.xticks(rotation=45)
    plt.ylabel('Amount')
    plt.title('Monthly Income vs Expenses')
    plt.legend()
    plt.tight_layout()
    plt.show()

def visualize_monthly_categories(df):
    # TODO: Check if the plot works proper with all categories
    # Make sure date column is datetime
    df["Buchungstag"] = pd.to_datetime(df["Buchungstag"])

    # Add year-month column
    df["month"] = df["Buchungstag"].dt.to_period("M")

    # Aggregate per category & month
    monthly = df.groupby(["month", "category"])["Betrag"].sum().reset_index()

    pivoted = monthly.pivot(index="month", columns="category", values="Betrag").fillna(0)

    ax = pivoted.plot(kind="bar", stacked=False, figsize=(12, 6))

    plt.title("Monthly Expenses by Category")
    plt.xlabel("Month")
    plt.ylabel("Amount (€)")
    plt.xticks(rotation=45)

    # Show numbers on bars
    for container in ax.containers:
        ax.bar_label(container, fmt="%.0f", label_type="edge", fontsize=8)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    account_csv_dir = Path("data/")

    CATEGORY_RULES = {
        "Groceries": ["rewe", "aldi", "lidl", "edeka", "kaufland", "nahkauf", "cap", "netto","penny", "real",
                      "tegut", "scheck-in", "go asia"],
        "Drugstores": ["dm, rossmann"],
    }

    df_init = load_data(account_csv_dir)
    df_preproc = preprocess_df(df_init, CATEGORY_RULES)
    visualize_saldo(df_preproc)
    visualize_monthly_fluctuation(df_preproc)
    visualize_monthly_categories(df_preproc)




    print("test")