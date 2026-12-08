import numpy as np
import pip
import plotly
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px 

df = pd.read_csv('cleaned_credit_risk_analysis_data.csv')


st.title('Credit Risk Analysis & Loan Repayment Behaviour Using Exploratory Data Analysis (EDA)')
with st.sidebar:
 st.write('select page')
 page = st.radio("choose a page",["Overview",
          "Repayment Difficulty",
          "Financial Summary",
          "High Risk Customers",
          "Income & Loan Analysis",
          "Previous Applications",
          "Interactive Charts",
          "Credit Risk Indicators",
          "SQL Queries",
          "Insights & Reports"])

st.subheader("Objective")     

st.info("""
To analyze loan applications, identify credit risk patterns,
evaluate repayment behavior, and provide actionable insights
through interactive dashboards and SQL-based financial analysis.
""")

if page=='Overview':
  st.subheader(" Overall Loan Applicant Statistics")
  st.info("""
  This section provides an overview of the loan portfolio.
  It summarizes the total number of loan applications and key financial
  indicators such as application amount, credit amount, and annuity amount.

  The objective is to understand the overall lending activity and
  portfolio size before performing detailed risk analysis.
  """)

  st.dataframe(df)
  st.write('1. Total number of customers:', len(df))
  st.write('2. Average credit amount:', f"{df['AMT_CREDIT'].mean():,.0f}")

  st.write('3. Average annuity amount:', f"{df['AMT_ANNUITY'].mean():,.0f}")
  st.write('4. Average application amount:', f"{df['AMT_APPLICATION'].mean():,.0f}")

  st.success("""
  Refused loan applications have an average credit amount
  of approximately 440,651, indicating that larger loan
  requests may face a higher probability of rejection.
  """)


elif page=='Repayment Difficulty':
  st.subheader("Repayment Difficulty Distribution (Estimated Risk)")
  st.info("""
  Repayment difficulty analysis helps identify customers who may face
  challenges in repaying their loans.

  A custom risk score is calculated using:

  • Credit Amount
  • Annuity Amount
  • Down Payment Rate
  • Payment Duration

  Customers are categorized into Low, Medium, and High Risk groups
  to support risk management decisions.
""")


  required_cols = [
    'AMT_CREDIT',
    'AMT_ANNUITY',
    'RATE_DOWN_PAYMENT',
    'CNT_PAYMENT'
  ]

  if all(col in df.columns for col in required_cols):

    # Create Risk Score
    df['Risk_Score'] = 0

    df.loc[df['AMT_CREDIT'] > df['AMT_CREDIT'].median(), 'Risk_Score'] += 1

    df.loc[df['AMT_ANNUITY'] > df['AMT_ANNUITY'].median(), 'Risk_Score'] += 1

    df.loc[df['RATE_DOWN_PAYMENT'] < df['RATE_DOWN_PAYMENT'].median(), 'Risk_Score'] += 1

    df.loc[df['CNT_PAYMENT'] > df['CNT_PAYMENT'].median(), 'Risk_Score'] += 1

    # Categorize Risk
    def risk_category(score):
        if score <= 1:
            return "Low Risk"
        elif score <= 3:
            return "Medium Risk"
        else:
            return "High Risk"

    df['Repayment_Risk'] = df['Risk_Score'].apply(risk_category)

    risk_dist = df['Repayment_Risk'].value_counts().reset_index()
    risk_dist.columns = ['Risk Category', 'Count']

    st.dataframe(risk_dist)

    # Pie Chart
    fig1 = px.pie(
        risk_dist,
        names='Risk Category',
        values='Count',
        title='Estimated Repayment Risk Distribution'
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Bar Chart
    fig2 = px.bar(
        risk_dist,
        x='Risk Category',
        y='Count',
        color='Risk Category',
        title='Customer Risk Categories'
    )

    st.plotly_chart(fig2, use_container_width=True)

  else:
    st.error("Required columns are missing.")




# Financial Summary 
 
elif page=='Financial Summary':
   st.subheader("Financial Summary")
   st.info("""
    This section provides a statistical summary of the loan portfolio by
    analyzing key financial variables including Application Amount,
    Credit Amount, Annuity Amount, and Goods Price.
  
    The analysis helps evaluate portfolio size, lending exposure,
    and overall financial characteristics of loan applications.
    """)

   financial_cols = [
    'AMT_APPLICATION',
    'AMT_CREDIT',
    'AMT_ANNUITY',
    'AMT_GOODS_PRICE'
  ]

   available_financial_cols = [
    col for col in financial_cols if col in df.columns
 ]

   if available_financial_cols:

    financial_summary = pd.DataFrame({
        "Metric": ["Average", "Minimum", "Maximum"],
    })

    for col in available_financial_cols:
        financial_summary[col] = [
            round(df[col].mean(), 2),
            round(df[col].min(), 2),
            round(df[col].max(), 2)
        ]

    st.dataframe(financial_summary)

    selected_financial = st.selectbox(
        "Select Financial Feature",
        available_financial_cols
    )

    fig2 = px.histogram(
        df,
        x=selected_financial,
        nbins=30,
        title=f"Distribution of {selected_financial}"
    )

    st.plotly_chart(fig2, use_container_width=True)

   else:
    st.warning("No financial columns available.")


elif page=='High Risk Customers':

  st.subheader(" High-Risk Customer Segments")

# Required columns available in your dataset
  required_cols = [
    'AMT_CREDIT',
    'AMT_ANNUITY',
    'AMT_DOWN_PAYMENT',
    'CNT_PAYMENT'
  ]

  if all(col in df.columns for col in required_cols):

    # Risk Score Calculation
    df_risk = df.copy()

    df_risk['Risk_Score'] = (
        (df_risk['AMT_CREDIT'] / df_risk['AMT_CREDIT'].max()) * 40 +
        (df_risk['AMT_ANNUITY'] / df_risk['AMT_ANNUITY'].max()) * 30 +
        ((df_risk['CNT_PAYMENT'] / df_risk['CNT_PAYMENT'].max()) * 20) +
        ((1 - (df_risk['AMT_DOWN_PAYMENT'] /
               df_risk['AMT_DOWN_PAYMENT'].max())) * 10)
    )

    df_risk['Risk_Level'] = pd.cut(
        df_risk['Risk_Score'],
        bins=[0, 30, 60, 100],
        labels=['Low Risk', 'Medium Risk', 'High Risk']
    )

    st.subheader("Risk Distribution")

    risk_counts = (
        df_risk['Risk_Level']
        .value_counts()
        .reset_index()
    )

    risk_counts.columns = ['Risk_Level', 'Customers']

    fig = px.pie(
        risk_counts,
        names='Risk_Level',
        values='Customers',
        hole=0.4,
        color='Risk_Level',
        title='Customer Risk Segments'
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("High-Risk Customers")

    high_risk = df_risk[df_risk['Risk_Level'] == 'High Risk']

    st.metric(
        "Total High-Risk Customers",
        len(high_risk)
    )

    st.dataframe(
        high_risk[
            [
                'AMT_CREDIT',
                'AMT_ANNUITY',
                'AMT_DOWN_PAYMENT',
                'CNT_PAYMENT',
                'Risk_Score'
            ]
        ].sort_values(
            by='Risk_Score',
            ascending=False
        ).head(20)
    )

    # Risk Category Chart
    risk_chart = (
        df_risk.groupby('Risk_Level')
        .size()
        .reset_index(name='Count')
    )

    fig2 = px.bar(
        risk_chart,
        x='Risk_Level',
        y='Count',
        color='Risk_Level',
        title='Number of Customers by Risk Category'
    )

    st.plotly_chart(fig2, use_container_width=True)

  else:
    st.error(
        f"Required columns missing. Need: {required_cols}"
    )

  st.success("""Risk Summary


   Total High-Risk Customers : 55

   Key Insights

   • 55 customers were classified as
     High Risk based on the custom
     risk score.

    • These customers generally have
      higher credit exposure and
      repayment burden.

•     High-risk customers represent
       the segment requiring the
      closest monitoring.

•     Large loan amounts combined with
      higher installment obligations
      increase potential repayment risk.

•     Risk assessment is based on
      available financial indicators
      and serves as an early warning
      measure for portfolio review.
      """)
elif page=='Income & Loan Analysis':
    st.subheader("Loan Amount Analysis")


# Loan Statistics
    if "AMT_APPLICATION" in df.columns and "AMT_CREDIT" in df.columns:

     col1, col2 = st.columns(2)

     col1.metric(
        "Average Application Amount",
        f"{df['AMT_APPLICATION'].fillna(0).mean():,.0f}"
     )

     col2.metric(
        "Average Credit Amount",
        f"{df['AMT_CREDIT'].fillna(0).mean():,.0f}"
     )

     st.write("### Application Amount vs Credit Amount")

     scatter_df = df[["AMT_APPLICATION", "AMT_CREDIT"]].dropna()

     fig = px.scatter(
        scatter_df,
        x="AMT_APPLICATION",
        y="AMT_CREDIT",
        title="Application Amount vs Credit Amount"
     )

     st.plotly_chart(fig, use_container_width=True)

    else:
     st.warning("AMT_APPLICATION or AMT_CREDIT column not found.")

    

elif page=='Previous Applications':

 st.subheader(" Previous Loan Application Outcomes")

# Normalize column names
 df.columns = df.columns.str.strip().str.upper()

 if "NAME_CONTRACT_STATUS" in df.columns:

    outcome_df = (
        df["NAME_CONTRACT_STATUS"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    outcome_df.columns = ["Outcome", "Count"]

    # Total Applications
    st.metric("Total Applications", outcome_df["Count"].sum())

    # Bar Chart
    fig = px.bar(
        outcome_df,
        x="Outcome",
        y="Count",
        color="Count",
        title="Loan Application Outcomes"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Summary Table
    st.dataframe(outcome_df, use_container_width=True)

 else:
     st.error("NAME_CONTRACT_STATUS column not found in dataset.")


elif page=='Interactive Charts':

    st.subheader("Interactive Charts")

# Normalize column names
    df.columns = df.columns.str.strip().str.upper()

# 1. Contract Status Distribution
    if "NAME_CONTRACT_STATUS" in df.columns:

      st.write("### Loan Application Outcomes")

      status_df = (
        df["NAME_CONTRACT_STATUS"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
      )

      status_df.columns = ["Status", "Count"]

      fig = px.pie(
        status_df,
        names="Status",
        values="Count",
        hole=0.4
      )

      st.plotly_chart(fig, use_container_width=True)

# 2. Credit Amount Distribution
    if "AMT_CREDIT" in df.columns:

      st.write("### Credit Amount Distribution")

      fig = px.histogram(
        df,
        x="AMT_CREDIT",
        nbins=30,
        title="Credit Amount Distribution"
      )

      st.plotly_chart(fig, use_container_width=True)

# 3. Application Amount vs Credit Amount
    if "AMT_APPLICATION" in df.columns and "AMT_CREDIT" in df.columns:

     st.write("### Application vs Credit Amount")

     fig = px.scatter(
        df,
        x="AMT_APPLICATION",
        y="AMT_CREDIT",
        color="NAME_CONTRACT_STATUS"
        if "NAME_CONTRACT_STATUS" in df.columns else None,
     )

     st.plotly_chart(fig, use_container_width=True)

# 4. Average Credit by Client Type
    if "NAME_CLIENT_TYPE" in df.columns and "AMT_CREDIT" in df.columns:

      st.write("### Credit Amount by Client Type")

      client_df = (
        df.groupby("NAME_CLIENT_TYPE")["AMT_CREDIT"]
        .mean()
        .reset_index()
     )

    fig = px.bar(
        client_df,
        x="NAME_CLIENT_TYPE",
        y="AMT_CREDIT",
        color="AMT_CREDIT"
    )

    st.plotly_chart(fig, use_container_width=True)

elif page=='Credit Risk Indicators': 
  st.subheader("Key Financial and Credit Risk KPIs")

# Normalize columns
  df.columns = df.columns.str.strip().str.upper()

  col1, col2, col3, col4 = st.columns(4)

# Total Applications
  with col1:
    st.metric(
        "Total Applications",
        len(df)
    )

# Average Application Amount
  with col2:
    if "AMT_APPLICATION" in df.columns:
        st.metric(
            "Avg Application",
            f"{df['AMT_APPLICATION'].fillna(0).mean():,.0f}"
        )

# Average Credit Amount
  with col3:
    if "AMT_CREDIT" in df.columns:
        st.metric(
            "Avg Credit",
            f"{df['AMT_CREDIT'].fillna(0).mean():,.0f}"
        )

# Total Credit Amount
  with col4:
    if "AMT_CREDIT" in df.columns:
        st.metric(
            "Total Credit",
            f"{df['AMT_CREDIT'].fillna(0).sum():,.0f}"
        )

elif page=='SQL Queries':
 st.title('SQL Queries')

 engine = create_engine( "mysql+pymysql://root:123456@localhost/creditriskanalysis")

 st.subheader("Basic SQL Queries - Credit Risk Analysis")

 st.subheader("1. Retrieve All Records from Loan Data")
 
 query = """
 SELECT *
 FROM credit_risk_analysis_data 
 """

 df = pd.read_sql(query, engine)

 st.dataframe(df)
 st.write("Total Records:", len(df))



 st.subheader("2. Contract Type and Contract Status")

 query = """
 SELECT
    NAME_CONTRACT_TYPE,
    NAME_CONTRACT_STATUS
 FROM credit_risk_analysis_data 
 """

 df = pd.read_sql(query, engine)

 st.dataframe(df)


 st.subheader("3. Approved Applications")

 query = """
 SELECT *
 FROM credit_risk_analysis_data
 WHERE NAME_CONTRACT_STATUS = 'Approved'
 """

 df = pd.read_sql(query, engine)

 st.dataframe(df)
 st.metric("Approved Applications", len(df))


 st.subheader("4. Refused Applications")

 query = """
 SELECT *
 FROM credit_risk_analysis_data
 WHERE NAME_CONTRACT_STATUS = 'Refused'
 """

 df = pd.read_sql(query, engine)

 st.dataframe(df)
 st.metric("Refused Applications", len(df))


 st.subheader("5. Repeater Client Applications")

 query = """
 SELECT *
 FROM credit_risk_analysis_data
 WHERE NAME_CLIENT_TYPE = 'Repeater'
 """

 df = pd.read_sql(query, engine)

 st.dataframe(df)
 st.metric("Repeater Clients", len(df))




 st.markdown(" Aggregation Queries")

 aggregation_query = st.selectbox(
    "Choose a Query",
    [
        "Total Number of Loan Applications",
        "Total Credit Amount",
        "Average Loan Application Amount",
        "Applications by Contract Status",
        "Average Annuity Amount by Contract Type"
    ]
)


 if aggregation_query == "Total Number of Loan Applications":

    st.info(" Question: Calculate the total number of loan applications.")

    query = """
    SELECT COUNT(*) AS Total_Applications
    FROM credit_risk_analysis_data
    """

    df = pd.read_sql(query, engine)

    col1, col2 = st.columns([1,2])

    with col1:
        st.metric(
            label="Total Applications",
            value=f"{int(df.iloc[0]['Total_Applications']):,}"
        )

    with col2:
        st.success("Successfully calculated total loan applications.")

    st.dataframe(df, use_container_width=True)


 elif aggregation_query == "Total Credit Amount":

    st.info("Question: Calculate the total credit amount across all applications.")

    query = """
    SELECT SUM(AMT_CREDIT) AS Total_Credit_Amount
    FROM credit_risk_analysis_data
    """

    df = pd.read_sql(query, engine)

    st.metric(
        "Total Credit Amount",
        f"{df.iloc[0]['Total_Credit_Amount']:,.2f}"
    )

    st.dataframe(df, use_container_width=True)

 elif aggregation_query == "Average Loan Application Amount":

    st.info("Question: Calculate the average loan application amount.")

    query = """ 
    SELECT AVG(AMT_APPLICATION) AS Average_Application_Amount
    FROM credit_risk_analysis_data
    """

    df = pd.read_sql(query, engine)

    st.metric(
        "Average Application Amount",
        f"{df.iloc[0]['Average_Application_Amount']:,.2f}"
    )

    st.dataframe(df, use_container_width=True)



 elif aggregation_query == "Applications by Contract Status":

    st.info(" Question: Count the number of applications for each contract status.")

    query = """
    SELECT NAME_CONTRACT_STATUS,
           COUNT(*) AS Application_Count
    FROM credit_risk_analysis_data
    GROUP BY NAME_CONTRACT_STATUS
    ORDER BY Application_Count DESC
    """

    df = pd.read_sql(query, engine)

    st.dataframe(df, use_container_width=True)

    st.subheader(" Contract Status Distribution")

    st.bar_chart(
        df.set_index("NAME_CONTRACT_STATUS")
    )


 elif aggregation_query == "Average Annuity Amount by Contract Type":

    st.info("Question: Calculate the average annuity amount for each contract type.")

    query = """
    SELECT NAME_CONTRACT_TYPE,
           AVG(AMT_ANNUITY) AS Average_Annuity
    FROM credit_risk_analysis_data
    GROUP BY NAME_CONTRACT_TYPE
    ORDER BY Average_Annuity DESC
    """

    df = pd.read_sql(query, engine)

    st.dataframe(df, use_container_width=True)

    st.subheader(" Average Annuity by Contract Type")

    st.bar_chart(
        df.set_index("NAME_CONTRACT_TYPE")
    )

 st.markdown(" Join-Based Query Analysis")

# =====================================================
# 11. Credit Amount > 500000
# =====================================================

 st.subheader("11. Loan Applications with Credit Amount > 500,000")

 query = """
 SELECT *
 FROM credit_risk_analysis_data
 WHERE AMT_CREDIT > 500000
 """

 df = pd.read_sql(query, con=engine)

 st.metric("Applications Found", len(df))

 st.dataframe(df.head(20), use_container_width=True)



 st.divider()


 st.subheader("12. Applications with Down Payment > 50,000")

 query12 = """
 SELECT *
 FROM credit_risk_analysis_data
 WHERE AMT_DOWN_PAYMENT > 50000
 """

 df12 = pd.read_sql(query12, con=engine)

 st.metric("Applications Found", len(df12))

 st.dataframe(df12.head(20), use_container_width=True)

 st.divider()

 st.subheader("13. Applications by Client Type")

 query13 = """
 SELECT NAME_CLIENT_TYPE,
    COUNT(*) AS Application_Count
 FROM credit_risk_analysis_data
 GROUP BY NAME_CLIENT_TYPE
 ORDER BY Application_Count DESC
 """

 df13 = pd.read_sql(query13, con=engine)

 st.dataframe(df13, use_container_width=True)

 st.bar_chart(
    df13.set_index("NAME_CLIENT_TYPE")
 )

 st.divider()


 st.subheader("14. Average Credit Amount by Contract Status")

 query14 = """
 SELECT NAME_CONTRACT_STATUS,
    AVG(AMT_CREDIT) AS Average_Credit_Amount
 FROM credit_risk_analysis_data
 GROUP BY NAME_CONTRACT_STATUS
 ORDER BY Average_Credit_Amount DESC
 """

 df14 = pd.read_sql(query14, con=engine)

 st.dataframe(df14, use_container_width=True)

 st.bar_chart(
    df14.set_index("NAME_CONTRACT_STATUS")
 )

 st.divider()


 st.subheader("15. Top 5 Product Categories with Highest Applications")

 query15 = """
 SELECT NAME_GOODS_CATEGORY,
       COUNT(*) AS Application_Count
 FROM credit_risk_analysis_data
 GROUP BY NAME_GOODS_CATEGORY
 ORDER BY Application_Count DESC
 LIMIT 5
 """

 df15 = pd.read_sql(query15, con=engine)

 st.dataframe(df15, use_container_width=True)

 st.bar_chart(
    df15.set_index("NAME_GOODS_CATEGORY")
 )



 st.markdown(" Financial Tracking Queries")


 st.subheader("16. Total Credit Amount for Approved and Refused Applications")

 query16 = """
 SELECT NAME_CONTRACT_STATUS,
       SUM(AMT_CREDIT) AS Total_Credit_Amount
 FROM credit_risk_analysis_data
 WHERE NAME_CONTRACT_STATUS IN ('Approved','Refused')
 GROUP BY NAME_CONTRACT_STATUS
 """

 df16 = pd.read_sql(query16, con=engine)

 st.dataframe(df16, use_container_width=True)

 st.bar_chart(
    df16.set_index("NAME_CONTRACT_STATUS")
) 

 st.divider()



 st.subheader("17. Top 3 Contract Types with Highest Average Credit Amount")

 query17 = """
 SELECT NAME_CONTRACT_TYPE,
       AVG(AMT_CREDIT) AS Average_Credit_Amount
 FROM credit_risk_analysis_data
 GROUP BY NAME_CONTRACT_TYPE
 ORDER BY Average_Credit_Amount DESC
 LIMIT 3
 """

 df17 = pd.read_sql(query17, con=engine)

 st.dataframe(df17, use_container_width=True)

 st.bar_chart(
    df17.set_index("NAME_CONTRACT_TYPE")
 )

 st.divider()



 st.subheader("18. Total Application Amount for Each Payment Type")

 query18 = """
 SELECT NAME_PAYMENT_TYPE,
       SUM(AMT_APPLICATION) AS Total_Application_Amount
 FROM credit_risk_analysis_data
 GROUP BY NAME_PAYMENT_TYPE
 ORDER BY Total_Application_Amount DESC
 """

 df18 = pd.read_sql(query18, con=engine)

 st.dataframe(df18, use_container_width=True)

 st.bar_chart(
    df18.set_index("NAME_PAYMENT_TYPE")
 )

 st.divider()


 st.subheader("19. Top 5 Seller Industries by Total Credit Amount")

 query19 = """
 SELECT NAME_SELLER_INDUSTRY,
       SUM(AMT_CREDIT) AS Total_Credit_Amount
 FROM credit_risk_analysis_data
 GROUP BY NAME_SELLER_INDUSTRY
 ORDER BY Total_Credit_Amount DESC
 LIMIT 5
 """

 df19 = pd.read_sql(query19, con=engine)

 st.dataframe(df19, use_container_width=True)

 st.bar_chart(
    df19.set_index("NAME_SELLER_INDUSTRY")
 )

 st.divider()

 st.subheader("20. Approval Percentage for Each Contract Type")

 query20 = """
 SELECT
    NAME_CONTRACT_TYPE,
    ROUND(
        SUM(CASE
                WHEN NAME_CONTRACT_STATUS = 'Approved'
                THEN 1
                ELSE 0
            END) * 100.0 / COUNT(*),
        2
    ) AS Approval_Percentage
 FROM credit_risk_analysis_data
 GROUP BY NAME_CONTRACT_TYPE
 ORDER BY Approval_Percentage DESC
 """

 df20 = pd.read_sql(query20, con=engine)

 st.dataframe(df20, use_container_width=True)

 st.bar_chart(
    df20.set_index("NAME_CONTRACT_TYPE")
 )

elif page=='Insights & Reports':
    st.subheader("Insights & Reports")
    st.info("""
    This section provides actionable insights and reports based on the
    analysis of loan applications, credit risk patterns, and repayment
    behavior.
    
    The objective is to summarize key findings and recommendations for
    decision-making in credit risk management.
    """)

    st.subheader(" Key Business Insights")

    st.write("""
    1. Total loan applications analyzed: 31,809.

   2. Average credit amount (230,457) is higher than
   average application amount (214,976).

   3. Cash Loans represent the dominant contract type.

   4. Approval rate is 70.76%, indicating strong
   lending performance.

   5. 55 customers were identified as high-risk and
   require enhanced monitoring.
   """)