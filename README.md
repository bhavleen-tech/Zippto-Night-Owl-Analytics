# Zippto Night Owl Analytics

## Project Summary

Zippto Night Owl Analytics was created for the AccioJob India AI Open – Round 2, Data Analyst (Gen AI) Challenge.

The purpose is to examine the effectiveness and viability of Zippto's delivery service during the nighttime in four Indian cities. The project involves data munging, SQL data analysis, unit economics, A/B testing, customer intelligence, forecasting and informed decision-making.

## Business Objectives

- Analyse the business performance during the night.
- Compare the profit of day deliveries and night delivery.
- Know the revenue by city and their contribution margins.
- Learn from the outcome of the free delivery experiment.
- Study how loyal our customers were.
- Foresee future performance.
- Formulate business recommendations for our leadership.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and analytical |
| Pandas | Data manipulation and cleaning |
| DuckDB | SQL execution |
| SQL | Business intelligence query |
| SciPy | Statistical hypothesis testing |
| Microsoft Excel | Dashboard and data visualization |
| Generative AI | Analytical assistance and validation |
| Git & GitHub | Version control and project documentation |
| Streamlit | Interactive web dashboard |
| Plotly | Interactive data visualization |

## Live Interactive Dashboard

[Launch Zippto Night Owl Dashboard](https://bhavleen-zippto-analytics.streamlit.app/)

The dashboard is publicly accessible and does not require login.

## Data Overview

| Dataset | Records |
|---|---:|
| Orders | 340,249 |
| Customers | 42,000 |
| Stores | 28 |
| Riders | 240 |
| Experiment Assignments | 42,000 |

### Cities Covered

- Bengaluru
- Mumbai
- Gurugram
- Hyderabad

### Business Definitions

- Night Orders: Orders placed between 12 AM to 4 AM IST.
- Day Orders: Orders placed outside night.
- Night Delivery Launch Date: 28 September 2026.

## Project Workflow

1. Data Exploration
2. Data Cleaning and Validation
3. Refund Analysis
4. Unit Economics Analysis
5. Free-Delivery Experiment Analysis
6. SQL Business Analysis
7. Customer Intelligence
8. FutureScope Forecasting
9. Excel Dashboard Development
10. Executive Reporting and Business Recommendations

## Key Business Findings

| Metric | Result |
|---|---:|
| Total Delivered Orders (All 16 Weeks) | 316,981 |
| Delivered Orders Since Launch | 173,726 |
| Day Orders Since Launch | 144,383 |
| Night Orders Since Launch | 29,343 |
| Night Order Share | 16.89% |
| Night Net Revenue | ₹33.37 Lakhs |
| Night Contribution Margin | -₹6.32 Lakhs |
| Night Contribution per Order | -₹21.52 |
| Day Contribution per Order | ₹97.17 |
- Public Streamlit Dashboard
- Comprehensive Business Analytics Report

Based on this data, it can be stated that although there is high customer demand for night delivery services; it is currently unprofitable because of high operating cost, as well as night-store fixed cost, respectively.

## SQL Business Intelligence

SQL analysis addressed a number of business problems in the challenge.

In particular, SQL answers are given about:

- Total Delivered orders
- City-based Net GMV and its ranking
- Percent of Night order
- AOV
- On-time delivery
- Contribution Margin
- City-based Profitability
- Repeating customers
- Percentage of refund
- Count of duplicate records
- Timestamp checking
- Free delivery Experiment
## Free Delivery Experiment

The purpose of the A/B test was to assess whether the provision of free delivery increases customer engagement and boosts profitability for the business.

| Group         | Number of Assignments |
|----------------|-----------------------|
| Control Group  | 20,902                |
| Free Delivery  | 21,098                |

The following elements formed a part of the analysis:

- Randomisation checks
- Conversion rate
- Order frequency
- Average value of order
- Margin contribution 

Prior to large scale implementation, the experiment should be evaluated with due consideration for increased sales quantity, given the additional cost of offering free delivery.

## Excel Dashboard

An Excel dashboard containing key performance indicators and analytical outcomes was developed.

Below are the performance highlights:

- Executive KPIs
- Day vs Night Order Analysis
- City-based Performance
- Revenue and Profitability
- Operational Performance
- Customer Behavior

An overview of the business performance was provided via this dashboard to facilitate evidence based decision making.

## Streamlit Dashboard

The project includes a publicly deployed interactive
Streamlit dashboard featuring:

- Executive Overview
- Night Profitability Analysis
- Free-Delivery A/B Experiment
- Customer Intelligence
- FutureScope Forecasting
- Interactive City and Date Filters
- KPI Cards and Data Visualizations

## Bonus Summary

### Bonus 1: Customer Intelligence

- Customer segmentation
- Weekly cohort analysis
- Customer retention
- Repeat purchase behaviour
- Daytime activity of night customers

### Bonus 2: FutureScope Forecasting

- Historical performance analysis
- Weekly contribution margin trends
- Estimation of future performance
- Profitability prospects

It should be noted that these forecasts are based on past performance and are therefore not indicative of actual results.

## Recommendations

Avoid rolling out night delivery on a wide scale at this stage unless and until you have fixed the unit economics of the unit;
Optimise the cost of the night-store in order to drive profitability for all the stores
Review city-by-city performance, and do not make city-level decisions without first reviewing city-level performance;
Avoid broad-based promotions such as free delivery;
Work to drive improvements in terms of customer retention and in repeat purchases;
Track contribution margin in tandem with growth in the number of orders; and
Before expanding on a mass scale, conduct controlled experiments to evaluate the potential success of the service.

## Deliverables

- Python scripts for analytical purposes
- Queries in SQL as well as some business analysis
- Cleaned datasets and analytical data
- Microsoft Excel Dashboard
- CFO Memo
- AI Judgment Note
- Customer Intelligence Analysis
- Forecasting Analysis
### How to Execute the Project

#### Things You'll Need

- Python 3.x
- Microsoft Excel
- Code editor, like Visual Studio Code, or other Python editor

#### Installing Necessary Packages

```bash
pip install pandas numpy duckdb scipy openpyxl
```
### Install Required Packages

```bash
pip install pandas numpy duckdb scipy openpyxl
```
pip install -r streamlit_dashboard/requirements.txt
streamlit run streamlit_dashboard/app.py

Place datasets in the correct directories in the project folder and run the analysis scripts in numerical order.  

## Generative AI Usage

Generative AI was employed as a tool to provide help and guidance in the code development, debugging, interpreting and explanation, visualization and documentation.  

All the business metrics and recommendations were derived from data and analytics rather than purely AI outputs.  

## Summary

The Zippto Night Owl Analytics project presents an example of a complete pipeline that helps solve an interesting business case with the aid of data analytics and technical skills.

The analytical project uses business intelligence to detect problems in the company's profitability and to assess the customer's behaviour so that they provide an opportunity for further development of the company in an effective way.  

## Author

**Bhavleen Kaur**  

B.Tech – Computer Science and Engineering (Data Science)  

GitHub: [bhavleen-tech](https://github.com/bhavleen-tech)  

## Thanks to

Part of AccioJob India AI Open – Round 2 Data Analyst (Gen AI) Challenge.
