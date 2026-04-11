# KPI Framework — Amman Digital Market

Define 5 KPIs for the Amman Digital Market. At least 2 must be time-based and 1 must be cohort-based.

---

## KPI 1

- **Name:** 
    Monthly Revenue Trend
- **Definition:** 
    Total revenue generated per month from all completed orders.
- **Formula:** 
    \text{Revenue} = \sum (\text{order_items.quantity} \times \text{products.unit_price})
    Grouped by month using orders.order_date
- **Data Source (tables/columns):**
    orders.order_date, orders.status, order_items.quantity, order_items.product_id, products.unit_price
- **Baseline Value:**
    June 2025 — 3,753.5 JOD
- **Interpretation:**
    Indicates monthly performance and revenue trends. A rising trend shows growth, while drops could signal seasonal dips or decreased demand. Helps in planning marketing campaigns and inventory.

---

## KPI 2

- **Name:**
    Weekly Order Volume
- **Definition:**
    Total number of completed orders per week.
- **Formula:**
    \text{Order Volume} = \text{COUNT(orders.order_id)}
    Grouped by week using orders.order_date.
- **Data Source (tables/columns):**
    orders.order_id, orders.order_date, orders.status
- **Baseline Value:**
    Week of June 30 – July 6, 2025 — 15 orders
- **Interpretation:**
    Tracks customer activity and workload per week. Sudden spikes may require operational adjustments such as staffing or inventory. Useful for weekly trend analysis.

---

## KPI 3

- **Name:**
    Average Order Value by Product Category
- **Definition:**
    The average revenue per order, segmented by product category.
- **Formula:**
    \text{Average Order Value} = \frac{\sum (\text{order_items.quantity} \times \text{products.unit_price})}{\text{Number of Orders}}

    Grouped by products.category.
- **Data Source (tables/columns):**
    order_items.quantity, order_items.product_id, orders.order_id, products.unit_price, products.category
- **Baseline Value:**
    Books: 71.11 JOD
    Electronics: 53.82 JOD
    Clothing: 48.54 JOD
    Home & Garden: 47.31 JOD
    Food & Beverage: 28.46 JOD
    Sports: 27.55 JOD
- **Interpretation:**
    Highlights high-value product categories and guides promotions or bundling strategies. Low-value categories may require pricing review or marketing focus.

- **Statistical Test Results:**
    H0: Mean order value is the same across all product categories.    
    H1: At least one product category has a different mean order value.
    test: One-way ANOVA
    F_statistic: 46.026954490139424
    p_value: 7.858636971061405e-42
    effect_size_eta_squared: 0.22361966441253647
    interpretation: Reject H0

---

## KPI 4

- **Name:**
    Customer Retention by Registration Cohort
- **Definition:**
    Percentage of customers in each registration month cohort who make repeat purchases.
- **Formula:**
    Retention Rate (%) = Number of repeat customers/Total customers in cohort ​* 100
- **Data Source (tables/columns):**
    customers.registration_date, orders.customer_id, orders.order_date, orders.status
- **Baseline Value:**
    All cohorts show 0.0% retention
- **Interpretation:**
    Indicates low repeat purchases; suggests customer engagement or loyalty programs are needed. Business may need to investigate why registered customers are not returning.

---

## KPI 5

- **Name:**
    Top 5 Cities by Revenue
- **Definition:**
    Total revenue generated from customers in each city, showing the top 5 highest-revenue locations.
- **Formula:**
    \text{Revenue} = \sum (\text{order_items.quantity} \times \text{products.unit_price})

    Grouped by customers.city.
- **Data Source (tables/columns):**
    customers.city, orders.customer_id, orders.status, order_items.quantity, order_items.product_id, products.unit_price
- **Baseline Value:**
    Amman — 11,602.5 JOD
    Irbid — 6,309.5 JOD
    Unknown — 6,174.0 JOD
    Zarqa — 3,514.0 JOD
    Salt — 3,409.0 JOD
- **Interpretation:**
    Shows strongest markets by revenue. Useful for marketing, regional campaigns, and inventory planning. Cities labeled “Unknown” indicate missing data that needs correction.

- **Statistical Test Results:**
    T Test Revenue Amman vs Irbid:
    H0: Mean revenue per order is the same in Amman and Irbid.
    H1: Mean revenue per order differs between Amman and Irbid.        
    test: Independent samples t-test (Welch)
    t_statistic: 1.0356658177655595
    p_value: 0.3023728196720672
    effect_size_cohens_d: 0.17130294164508778
    interpretation: Fail to reject H0
