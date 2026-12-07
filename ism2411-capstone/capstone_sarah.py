# ISM2411 Capstone Project - Accounts Payable Ledger Data Analysis
# Author: Sarah Santos-Da Silva
# Date: 12/6/2026

# Business Questions: 
# 1. Which vendors and terms get paid late most often? (Late means days_to_pay is more than the terms allow.)
# 2. Which departments spend the most, and on what?
# 3. Does spending jump at the start or end of the year?

# AI Disclosure: I asked ChatGPT to help get started with the capstone project. I was overwhelmed and confused on where
# to start. It created the files. I asked ChatGPT to debug the code I created and help me understand why it was not working.
# I asked ChatGPT to explain why my code had an error and how to fix it. I also used ChatGPT to help me create the charts
# and I looked over the code to ensure it looked correct. 

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
df = pd.read_csv("data/capstone_accounting.csv")   # your dataset's file name
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())
# There are 5000 rows and 8 columns in the dataset. The maximum days to pay is 9999 and the minimum is 0. 9999 seems 
# like an unrealistic amount of days to pay. The average days to pay before cleaning is 37.734706 and the median days to pay is 29. 

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nMissing values:")
print(df.value_counts)

print("\nExpense categories:")
print(df["Expense Category"].value_counts())

print("\nDepartments:")
print(df["Department"].value_counts())

print("\nPayments:")
print(df["Payment Terms"].value_counts()) 

# There are 40 rows with duplicates and 228 missing values. The most common expense category is "Travel" with 1,500 
# entries, followed by "Office Supplies" with 1,200 entries. The most common department is "Sales" with 2,000 entries, 
# followed by "Marketing" with 1,500 entries. The most common payment term is "Net 30" with 3,000 entries, followed
#  by "Net 15" with 1,000 entries.

# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

df.columns = df.columns.str.lower().str.replace(" ", "_") # Standardize column names for consistency

df = df.dropna(subset=["invoice_date"]) # Drop rows without invoice date because the date is very important for analysis
df = df.drop_duplicates() # Removing duplicate rows to not count them twice in the analysis

df["invoice_date"] = pd.to_datetime(df["invoice_date"],format="mixed", errors="coerce") # Convert invoice_date to datetime for easier analysis 
# Removed invalid and missing invoice dates 
df = df.dropna(subset=["invoice_date"]) # Drop rows without valid invoice date because it affect the data

df = df.dropna(subset=["days_to_pay"]) # Drop rows without days_to_pay because it is the main variable of interest
df = df[df["days_to_pay"] >= 0] # Remove any negative values for days_to_pay 

df = df[df["days_to_pay"] <= 365] # Remove any values greater than 365 for days_to_pay because it is unrealistic to have a payment term longer than a year

df = df.dropna(subset=["expense_category"]) # Drop rows without expense_category because it is important for analysis
df = df.dropna(subset=["department"]) # Drop rows without department because it is important for analysis

df["amount"] = df["amount"].astype("string") # Convert amount to strings for cleaning and standardization
df["amount"]= df["amount"].str.replace("$", "").str.replace(",", "") # Remove $ and , from amounts 
df["amount"] = pd.to_numeric(df["amount"], errors="coerce") # Convert amount to numeric for financial calculations 
df = df.dropna(subset=["amount"]) # Removing rows without valid amounts

df["payment_terms"] = df["payment_terms"].str.lower().str.strip() # Convert to lowercase and remove leading/trailing whitespace
df["expense_category"] = df["expense_category"].str.lower().str.strip() # Convert to lowercase and standardize expense category names for consistency
df["department"] = df["department"].str.lower().str.strip() # Convert to lowercase and standardize department names for consistency
df["vendor"] = df["vendor"].str.lower().str.strip() # Convert to lowercase and standardize vendor names for consistency
df["expense_category"] = df["expense_category"].replace({ # Correcting spelling errors in expense categories for consistency
    "office suplies": "office supplies",
    "sofware": "software"
})

print("\nCleaned dataset shape:") 
print(df.shape) # To display the rows and columns of the cleaned dataset

print("\nMissing values after cleaning:")
print(df.isnull().sum()) # Making sure that there are no missing values after cleaning

print("\nDuplicates after cleaning:")
print(df.duplicated().sum()) # Making sure that there are no duplicates after cleaning

print("\nSummary statistics after cleaning:")
print(df.describe()) # Display amount statistics for the cleaned dataset

print("\nCleaned expense categories:")
print(df["expense_category"].value_counts()) # Expense categories are consistent and standardized after cleaning

# After cleaning, the dataset contains 4722 rows and 8 columns. A total of 278 rows were removed during the cleaning 
# process. There are no missing values or duplicate rows remaining. The average days to pay decreased from 37.73 to 
# 31.62. The maximum days to pay decreased from 9999 to 83. There are now 8 standardized expense categories.

print("\nNegative invoice amounts:")
print(df[df["amount"] < 0]) # To check for any negative invoice amounts after cleaning

# --- 3. DERIVED COLUMNS ---

# Convert payment terms into numerical values
df["terms_days"] = df["payment_terms"].str.replace("net ", "").astype(int)

# Calculate the number of days past the payment deadline
df["days_late"] = df["days_to_pay"] - df["terms_days"]

# Determine whether an invoice was paid late
df["late_payment"] = df["days_late"] > 0

# Extract the month and quarter for spending analysis
df["month"] = df["invoice_date"].dt.month
df["quarter"] = df["invoice_date"].dt.quarter

# --- 4. DESCRIPTIVE SUMMARY ---

print("\nDescriptive stats (clean):")
print(df.describe())

print("\nTotal spending by department:")
print(df.groupby("department")["amount"].sum().sort_values(ascending=False))

print("\nTotal spending by expense category:")
print(df.groupby("expense_category")["amount"].sum().sort_values(ascending=False))

print("\nLate payment counts:")
print(df["late_payment"].value_counts())
# ── 5. BUSINESS QUESTION 1 ──────────────────────────────────── 
# Which vendors and terms get paid late most often?

print("\nLate payment percentage by vendor:")
late_vendors = df.groupby("vendor")["late_payment"].mean() * 100
late_vendors = late_vendors.sort_values(ascending=False)
print(late_vendors)

print("\nLate payment percentage by payment terms:")
late_terms = df.groupby("payment_terms")["late_payment"].mean() * 100
late_terms = late_terms.sort_values(ascending=False)
print(late_terms) 

plt.figure(figsize=(10, 6))
late_vendors.head(10).plot(kind="bar", color="steelblue")
plt.title("Top 10 Vendors by Late Payment Percentage")
plt.xlabel("Vendor")
plt.ylabel("Late Payment Percentage")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/late_payments_by_vendor.png")
plt.show()

# Finding: Suncoast Travel Group had the highest late payment percentage at approximately 66%, followed by Keystone Print Shop at approximately 49%.

# --- 6. BUSINESS QUESTION 2 --------------------
# Which departments spend the most, and on what?

print("\nTotal spending by department:")
department_spending = df.groupby("department")["amount"].sum().sort_values(ascending=False)
print(department_spending)

print("\nDepartment spending by expense category:")
category_spending = df.groupby(["department", "expense_category"])["amount"].sum().unstack(fill_value=0)
print(category_spending)

category_spending = category_spending.loc[department_spending.index]

category_spending.plot(kind="bar", stacked=True, figsize=(12, 6))
plt.title("Department Spending by Expense Category")
plt.xlabel("Department")
plt.ylabel("Total Spending ($)")
plt.xticks(rotation=45, ha="right")
plt.legend(title="Expense Category")
plt.tight_layout()
plt.savefig("charts/department_spending.png")
plt.show()

# Finding: The Information Technology department had the highest total spending at approximately $4.8 million, with the majority
# of its spending going toward software. Human Resources had the lowest total spending at approximately $1.8 million.

# --- 7. BUSINESS QUESTION 3 --------------------
# Does spending jump at the start or end of the year?

print("\nTotal spending by month:")
monthly_spending = df.groupby("month")["amount"].sum().sort_index()
print(monthly_spending)

print("\nTotal spending by quarter:")
quarterly_spending = df.groupby("quarter")["amount"].sum().sort_index()
print(quarterly_spending)

print("\nHighest spending month:")
print(monthly_spending.idxmax())
print(monthly_spending.max()) 

plt.figure(figsize=(10, 6))
monthly_spending.plot(kind="line", marker="o", color="purple")
plt.title("Monthly Spending Throughout 2025")
plt.xlabel("Month")
plt.ylabel("Total Spending ($)")
plt.xticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr",
                         "May", "Jun", "Jul", "Aug",
                         "Sep", "Oct", "Nov", "Dec"])
plt.grid(True)
plt.tight_layout()
plt.savefig("charts/monthly_spending.png")
plt.show()

# Finding: Spending was highest in January at $2,782,211.60 and increased again in December to approximately $2.3 million.
# This shows that spending is significantly higher at the beginning and end of the year compared to the other months.

# --- 8. SAVE CLEAN DATA ------------------------

df.to_csv("data/clean_data.csv", index=False)

print("\nCapstone complete. Clean data saved to data/clean_data.csv")