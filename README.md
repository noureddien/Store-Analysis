# 📈 Interactive Sales Analysis Dashboard

An interactive, multi-view data analytics dashboard built with **Streamlit**, **Plotly**, and **Matplotlib**. This application provides real-time exploration of sales, profit, units sold, and discount metrics across regions, categories, states, and quarterly timelines.

---

## 🌟 Key Features

* **Flexible Metric Switching:** Dynamically toggle the entire dashboard between `Sales`, `Profit`, `Quantity`, and `Discount`.
* **In-Page Filter Panel:** Filter data dynamically using an expandable top-control bar featuring:
  * An interactive **Date Range Slider**.
  * Multi-select dropdowns for **Region** and **Category**.
* **High-Level KPI Cards:** Summary metrics for total volume, average order values, units sold, profit, and unique order counts.
* **Hybrid Data Visualizations:**
  * **Plotly Charts:** Interactive regional pie, category bar, segment donut, state choropleth map, and quarterly area trend charts.
  * **Matplotlib Sub-Category Chart:** Custom-styled horizontal bar chart featuring inline formatted value labels.

---

## 📁 Repo Structure
.
├── app.py                     # Main application
├── requirements.txt           # python libraries
├── README.md                  # documentation
├── main.ipynb                 # exploring dataset
└── data/
    └── storedata.csv            # Source dataset (can also be placed in root)