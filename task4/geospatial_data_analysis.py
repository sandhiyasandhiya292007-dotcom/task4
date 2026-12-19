
import pandas as pd
import plotly.express as px

# 1. Load datasets
sales = pd.read_csv("store_sales_india.csv")
coords = pd.read_csv("city_coordinates.csv")

# 2. Check dataset
print("Sales shape:", sales.shape)
print("Missing values:\n", sales.isnull().sum())
print("Duplicate rows:", sales.duplicated().sum())

# 3. Convert date
sales["order_date"] = pd.to_datetime(sales["order_date"])

# 4. State-wise aggregation
state_data = sales.groupby("state").agg(
    total_sales=("sales_inr", "sum"),
    total_profit=("profit_inr", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique")
).reset_index()

# 5. Calculate demand and presence
state_data["sales_per_customer"] = (
    state_data["total_sales"] / state_data["customers"]
)

state_data["profit_margin"] = (
    state_data["total_profit"] / state_data["total_sales"] * 100
)

# 6. Define thresholds
customer_median = state_data["customers"].median()
demand_median = state_data["sales_per_customer"].median()

# 7. Expansion recommendations
expansion = state_data[
    (state_data["customers"] < customer_median) &
    (state_data["sales_per_customer"] > demand_median) &
    (state_data["total_profit"] > 0)
].sort_values("sales_per_customer", ascending=False).head(3)

# 8. Areas to avoid / investigate
avoid = state_data[
    (state_data["sales_per_customer"] < demand_median) &
    (state_data["total_profit"] < 0)
].sort_values("total_profit").head(2)

# 9. Display results
print("\nSTATE ANALYSIS")
print(state_data.sort_values(
    "total_sales", ascending=False
).round(2).to_string(index=False))

print("\nEXPANSION AREAS")
print(expansion.round(2).to_string(index=False))

print("\nAREAS TO AVOID / INVESTIGATE")
print(avoid.round(2).to_string(index=False))

# 10. Prepare geographic coordinates
state_centers = coords.groupby("state").agg(
    latitude=("latitude", "mean"),
    longitude=("longitude", "mean")
).reset_index()

map_data = state_data.merge(
    state_centers,
    on="state",
    how="left"
)

# 11. Create interactive sales map
fig = px.scatter_geo(
    map_data,
    lat="latitude",
    lon="longitude",
    color="total_sales",
    size="total_sales",
    hover_name="state",
    hover_data={
        "total_sales": ":,.2f",
        "total_profit": ":,.2f",
        "orders": True,
        "customers": True,
        "sales_per_customer": ":,.2f",
        "latitude": False,
        "longitude": False
    },
    color_continuous_scale="YlOrRd",
    size_max=35,
    title="India State-wise Sales Analysis"
)

fig.update_geos(
    lataxis_range=[6, 38],
    lonaxis_range=[68, 98],
    showcountries=True,
    showland=True,
    showcoastlines=True,
    countrycolor="gray"
)

fig.update_layout(
    coloraxis_colorbar_title="Sales (INR)",
    height=700
)

fig.write_html("india_sales_map.html")
fig.show()

# 12. Export analysis
state_data.to_csv("state_sales_analysis.csv", index=False)
expansion.to_csv("expansion_recommendations.csv", index=False)
avoid.to_csv("areas_to_avoid.csv", index=False)

# 13. City-wise analysis
city_data = sales.groupby(["city", "state"]).agg(
    total_sales=("sales_inr", "sum"),
    total_profit=("profit_inr", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique")
).reset_index()

city_data = city_data.merge(
    coords[["city", "state", "latitude", "longitude"]],
    on=["city", "state"],
    how="left"
)

city_data.to_csv("city_sales_analysis.csv", index=False)

print("\nAll analysis files exported successfully!")
