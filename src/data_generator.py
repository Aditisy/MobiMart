import pandas as pd
from pathlib import Path

# Create the data folder if it doesn't already exist
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


# -----------------------------
# CREATE STORE DATA
# -----------------------------

stores = [
    ("S001", "Jayanagar", "Bengaluru", "Premium", 5, 0.95),
    ("S002", "Indiranagar", "Bengaluru", "Premium", 5, 0.95),
    ("S003", "Koramangala", "Bengaluru", "Premium", 5, 0.90),
    ("S004", "Whitefield", "Bengaluru", "Premium", 5, 0.90),
    ("S005", "Malleshwaram", "Bengaluru", "Premium", 4, 0.85),
    ("S006", "Rajajinagar", "Bengaluru", "Mass", 4, 0.75),
    ("S007", "Electronic City", "Bengaluru", "Mass", 4, 0.80),
    ("S008", "Yelahanka", "Bengaluru", "Mass", 3, 0.70),

    ("S009", "Mysuru Central", "Mysuru", "Mass", 4, 0.70),
    ("S010", "Mysuru North", "Mysuru", "Mass", 3, 0.65),
    ("S011", "Hubballi Main", "Hubballi", "Mass", 4, 0.65),
    ("S012", "Hubballi East", "Hubballi", "Mass", 3, 0.60),
    ("S013", "Tumakuru Central", "Tumakuru", "Value", 3, 0.55),
    ("S014", "Tumakuru North", "Tumakuru", "Value", 3, 0.50),
    ("S015", "Davangere Main", "Davangere", "Value", 3, 0.50),
    ("S016", "Davangere East", "Davangere", "Value", 2, 0.45),
    ("S017", "Belagavi Central", "Belagavi", "Mass", 4, 0.65),
    ("S018", "Belagavi North", "Belagavi", "Value", 3, 0.55),
    ("S019", "Mangaluru Central", "Mangaluru", "Premium", 4, 0.75),
    ("S020", "Mangaluru North", "Mangaluru", "Mass", 3, 0.65),
    ("S021", "Shivamogga Main", "Shivamogga", "Value", 3, 0.55),
    ("S022", "Ballari Central", "Ballari", "Value", 3, 0.50),
    ("S023", "Kalaburagi Main", "Kalaburagi", "Value", 3, 0.50),
    ("S024", "Hassan Central", "Hassan", "Value", 2, 0.45),
    ("S025", "Udupi Central", "Udupi", "Mass", 3, 0.60),
]

# Convert the list into a DataFrame
stores_df = pd.DataFrame(
    stores,
    columns=[
        "store_id",
        "store_name",
        "city",
        "store_type",
        "store_size",
        "income_index"
    ]
)

# Calculate an approximate footfall index
stores_df["footfall_index"] = (
    stores_df["store_size"] * 0.6
    + stores_df["income_index"] * 0.4
)

# Save the data
stores_df.to_csv(
    DATA_DIR / "stores.csv",
    index=False
)

print("Store data created successfully!")
print("Number of stores:", len(stores_df))
print()
print(stores_df.head())

# -----------------------------
# CREATE PHONE PRODUCT DATA
# -----------------------------

import numpy as np

np.random.seed(42)

products = []

# Phone categories and their approximate price ranges
categories = {
    "Keypad": (6000, 9000),
    "Budget": (9000, 15000),
    "Midrange": (15000, 30000),
    "Premium": (30000, 70000),
    "Flagship": (70000, 150000)
}

# Create 60 phone models
for i in range(60):

    # Randomly choose a category
    category = np.random.choice(
        list(categories.keys()),
        p=[0.08, 0.25, 0.32, 0.23, 0.12]
    )

    # Get the price range for that category
    min_price, max_price = categories[category]

    # Generate a realistic price
    price = np.random.randint(
        min_price // 500,
        max_price // 500 + 1
    ) * 500

    products.append({
        "product_id": f"P{i+1:03d}",
        "model_name": f"MobiPhone-{i+1:02d}",
        "category": category,
        "price": price
    })


# Convert list to DataFrame
products_df = pd.DataFrame(products)

# -----------------------------
# PRODUCT LIFECYCLE
# -----------------------------

# Reference date for our simulation
simulation_start = pd.Timestamp("2025-08-01")

# Each phone launches at a different time
products_df["launch_date"] = [
    simulation_start + pd.Timedelta(
        days=int(np.random.randint(0, 300))
    )
    for _ in range(len(products_df))
]

# Successor arrives 6-12 months after launch
products_df["successor_date"] = (
    products_df["launch_date"]
    + pd.to_timedelta(
        np.random.randint(
            180,
            365,
            len(products_df)
        ),
        unit="D"
    )
)

# -----------------------------
# ASSIGN SUCCESSOR PRODUCTS
# -----------------------------

products_df["successor_product_id"] = None

for i in range(len(products_df)):

    # Only some products get a successor
    if i % 2 == 0 and i + 1 < len(products_df):

        products_df.loc[
            i,
            "successor_product_id"
        ] = products_df.loc[
            i + 1,
            "product_id"
        ]

# -----------------------------
# DETERMINE LIFECYCLE STAGE
# -----------------------------

today = pd.Timestamp("2026-07-31")

products_df["days_to_successor"] = (
    products_df["successor_date"] - today
).dt.days

products_df["lifecycle_stage"] = "Mature"

products_df.loc[
    products_df["days_to_successor"] <= 60,
    "lifecycle_stage"
] = "End-of-Life"

products_df.loc[
    products_df["launch_date"] >= today - pd.Timedelta(days=60),
    "lifecycle_stage"
] = "Launch"

# Save products to CSV
products_df.to_csv(
    DATA_DIR / "products.csv",
    index=False
)


print()
print("Phone product data created successfully!")
print("Number of phone models:", len(products_df))
print()
print(products_df.head())

# -----------------------------
# CREATE 12 MONTHS OF SALES
# -----------------------------

# Generate dates for one year
dates = pd.date_range(
    start="2025-08-01",
    end="2026-07-31",
    freq="D"
)

sales = []


# Loop through every day
for date in dates:

    month = date.month

    # -----------------------------
    # FESTIVE SEASON EFFECT
    # -----------------------------

    # Normal demand
    festival_multiplier = 1.0

    # Higher phone demand during
    # major festive months
    if month in [9, 10, 11]:
        festival_multiplier = 2.5


    # -----------------------------
    # STORE LOOP
    # -----------------------------

    for _, store in stores_df.iterrows():

        # -----------------------------
        # PRODUCT LOOP
        # -----------------------------

        for _, product in products_df.iterrows():

            # Starting demand
            base_demand = 0.5


            # -----------------------------
            # FOOTFALL EFFECT
            # -----------------------------

            base_demand *= (
                1 + store["footfall_index"]
            )


            # -----------------------------
            # PRODUCT CATEGORY EFFECT
            # -----------------------------

            category_multiplier = {
                "Keypad": 1.5,
                "Budget": 2.2,
                "Midrange": 2.0,
                "Premium": 1.2,
                "Flagship": 0.7
            }

            base_demand *= category_multiplier[
                product["category"]
            ]


            # -----------------------------
            # PREMIUM STORE EFFECT
            # -----------------------------

            if (
                store["store_type"] == "Premium"
                and product["category"] in [
                    "Premium",
                    "Flagship"
                ]
            ):
                base_demand *= 1.8


            # -----------------------------
            # VALUE STORE EFFECT
            # -----------------------------

            if (
                store["store_type"] == "Value"
                and product["category"] in [
                    "Keypad",
                    "Budget"
                ]
            ):
                base_demand *= 1.6


            # -----------------------------
            # FESTIVAL EFFECT
            # -----------------------------

            base_demand *= festival_multiplier

            # -----------------------------
            # PRODUCT CANNIBALISATION
            # -----------------------------

            # Start with normal demand
            demand_multiplier = 1.0

            # If this phone is approaching its
            # successor launch, demand starts falling
            days_until_successor = (
                product["successor_date"]
                - date
                ).days

            if 0 <= days_until_successor <= 90:

                # Gradual decline as successor approaches
                decline_factor = days_until_successor / 90

                demand_multiplier = 0.5 + 0.5 * decline_factor


            # Apply the lifecycle effect
            base_demand *= demand_multiplier


            # Generate final sales
            units_sold = np.random.poisson(
            max(base_demand, 0.1)
                )


            
            


            # -----------------------------
            # REVENUE
            # -----------------------------

            revenue = (
                units_sold
                * product["price"]
            )


            # -----------------------------
            # SAVE RECORD
            # -----------------------------

            sales.append({

                "date": date,

                "store_id": store["store_id"],

                "product_id": product["product_id"],

                "units_sold": units_sold,

                "revenue": revenue
            })


# Convert to DataFrame
sales_df = pd.DataFrame(sales)


# Save CSV
sales_df.to_csv(
    DATA_DIR / "sales_history.csv",
    index=False
)


print()
print("Sales history created successfully!")
print(
    "Number of sales records:",
    len(sales_df)
)

print()
print(sales_df.head())