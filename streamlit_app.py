# INSTRUCTIONS:
# 1. Open a "Terminal" by: View --> Terminal OR just the "Terminal" through the hamburger menu
# 2. run in terminal with: streamlit run streamlit_app.py
# 3. click the "Open in Browser" link that pops up OR click on "Ports" and copy the URL
# 4. Open a Simple Browswer with View --> Command Palette --> Simple Browser: Show
# 5. use the URL from prior steps as intput into this simple browser

import streamlit as st
import altair as alt
import pandas as pd
import numpy as np


# Page setup
st.set_page_config(
    page_title='Credit Card Fraud Analysis',
    layout='wide'
)

st.title('Beyond the Price Tag: What Makes a Credit Card Transaction Risky?')
st.write('By Qiong Zhou, Yifei Yu')


# Load and prepare data
@st.cache_data
def load_data():
    dates = pd.date_range('2018-04-01', '2018-09-30')
    data = []

    for date in dates:
        day = date.strftime('%Y-%m-%d')
        url = 'https://raw.githubusercontent.com/Fraud-Detection-Handbook/simulated-data-raw/main/data/' + day + '.pkl'
        data.append(pd.read_pickle(url))

    df = pd.concat(data, ignore_index=True)

    df['Month'] = df['TX_DATETIME'].dt.strftime('%Y-%m')
    df['Hour'] = df['TX_DATETIME'].dt.hour

    df['Amount_Range'] = pd.cut(
        df['TX_AMOUNT'],
        bins=[0, 25, 50, 100, 200, np.inf],
        labels=['0-25', '25-50', '50-100', '100-200', '200+'],
        right=False
    )

    return df

df = load_data()


# Introduction
st.write('''Fraud can affect any credit card transaction. But is it equally
likely for all of them? We looked at more than 1.75 million simulated
transactions from April to September 2018 to explore how fraud rates
vary with transaction amount and time. We also examine different
fraud scenarios to better understand what drives these patterns
and compare our findings with real-world card fraud statistics.''')


# Chart 1: Median transaction amount
amount = df.groupby('TX_FRAUD')['TX_AMOUNT'].median().reset_index()

amount['TX_FRAUD'] = amount['TX_FRAUD'].map({
    0: 'Normal',
    1: 'Fraudulent'
})

chart1 = alt.Chart(amount).mark_bar().encode(
    x=alt.X(
        'TX_FRAUD:N',
        title='Transaction Type',
        sort=['Normal', 'Fraudulent'],
        axis=alt.Axis(labelAngle=0)
    ),
    y=alt.Y(
        'TX_AMOUNT:Q',
        title='Median Transaction Amount ($)'
    ),
    color=alt.Color(
        'TX_FRAUD:N',
        title='Transaction Type',
        scale=alt.Scale(
            domain=['Normal', 'Fraudulent'],
            range=['steelblue', 'tomato']
        ),
        legend=None
    ),
    tooltip=[
        alt.Tooltip('TX_FRAUD:N', title='Transaction Type'),
        alt.Tooltip('TX_AMOUNT:Q', title='Median Amount ($)', format='.2f')
    ]
).properties(
    title='Are Fraudulent Transactions Larger?',
    width=700,
    height=400
)

chart1_labels = chart1.mark_text(
    dy=-12,
    size=14
).encode(
    text=alt.Text('TX_AMOUNT:Q', format='$.2f'),
    color=alt.value('#808080')
)

st.altair_chart(chart1 + chart1_labels, use_container_width=True)

st.caption('Source: Fraud Detection Handbook, simulated transaction data (2018). Visualization created by the authors.')


# After Chart 1
normal_median = amount[amount['TX_FRAUD'] == 'Normal']['TX_AMOUNT'].iloc[0]
fraud_median = amount[amount['TX_FRAUD'] == 'Fraudulent']['TX_AMOUNT'].iloc[0]

st.write(f'''Fraudulent transactions in our simulated data tend to be larger:
the median is ${fraud_median:.2f}, compared with ${normal_median:.2f}
for normal transactions. Does that make a large purchase riskier?
Not necessarily. To explore this question, we group transactions by
amount and compare the percentage that were fraudulent in each
amount range, month by month.''')

# Chart 2: Fraud rate by month and amount
st.subheader('Explore Fraud Risk by Month and Amount')
st.write('Explore how fraud rates vary across transaction amount ranges and months. Use the dropdown to include or exclude transactions over $220. Hover over any cell to see the fraud rate and transaction counts. Click on a cell to explore how fraud rates vary throughout the day.')

fraud_data = []
hourly_data = []

for analysis_type in ['All Transactions', 'Exclude Transactions Over $220']:
    if analysis_type == 'All Transactions':
        selected_df = df
    else:
        selected_df = df[df['TX_AMOUNT'] <= 220]

    fraud_rate = selected_df.groupby(['Month', 'Amount_Range'])['TX_FRAUD'].mean().reset_index()
    fraud_rate['TX_FRAUD'] = fraud_rate['TX_FRAUD'] * 100
    fraud_rate = fraud_rate.rename(columns={'TX_FRAUD': 'Fraud_Rate'})
    fraud_rate['Transaction_Count'] = selected_df.groupby(['Month', 'Amount_Range'])['TX_FRAUD'].count().values
    fraud_rate['Fraud_Count'] = selected_df.groupby(['Month', 'Amount_Range'])['TX_FRAUD'].sum().values
    fraud_rate['Analysis_Type'] = analysis_type
    fraud_data.append(fraud_rate)

    hourly = selected_df.groupby(['Month', 'Amount_Range', 'Hour'])['TX_FRAUD'].sum().reset_index()
    hourly = hourly.rename(columns={'TX_FRAUD': 'Fraud_Count'})
    hourly['Transaction_Count'] = selected_df.groupby(['Month', 'Amount_Range', 'Hour'])['TX_FRAUD'].count().values
    hourly['Fraud_Rate'] = hourly['Fraud_Count'] / hourly['Transaction_Count'] * 100
    hourly['Analysis_Type'] = analysis_type
    hourly_data.append(hourly)

fraud_rate = pd.concat(fraud_data, ignore_index=True)
hourly = pd.concat(hourly_data, ignore_index=True)

dropdown = alt.binding_select(
    options=['All Transactions', 'Exclude Transactions Over $220'],
    name='Choose transactions to explore: '
)

analysis = alt.param(name='analysis', value='All Transactions', bind=dropdown)

brush = alt.selection_point(
    name='brush',
    fields=['Month', 'Amount_Range'],
    toggle=False,
    value=[{'Month': '2018-04', 'Amount_Range': '0-25'}],
    empty=False,
    clear=False
)

chart2 = alt.Chart(fraud_rate).mark_rect(stroke='white', strokeWidth=1).encode(
    alt.X('Amount_Range:O', title='Transaction Amount ($)', sort=['0-25', '25-50', '50-100', '100-200', '200+'], axis=alt.Axis(labelAngle=0)),
    alt.Y('Month:O', title='Month'),
    alt.Color('Fraud_Rate:Q', title='Fraud Rate (%)', scale=alt.Scale(type='symlog', scheme='reds', domain=[0, 70])),
    opacity=alt.condition(brush, alt.value(1), alt.value(0.7)),
    tooltip=['Month:O', 'Amount_Range:O', 'Fraud_Rate:Q', 'Transaction_Count:Q', 'Fraud_Count:Q']
).properties(
    title='Fraud Rate by Month and Transaction Amount',
    width=450,
    height=350
).add_params(
    brush
).transform_filter(
    alt.datum.Analysis_Type == analysis
)

chart2_labels = alt.Chart(fraud_rate).mark_text(size=13, color='black').encode(
    alt.X('Amount_Range:O', sort=['0-25', '25-50', '50-100', '100-200', '200+']),
    alt.Y('Month:O'),
    text=alt.Text('Fraud_Rate:Q', format='.2f'),
    opacity=alt.condition(brush, alt.value(1), alt.value(0.7)),
    tooltip=['Month:O', 'Amount_Range:O', 'Fraud_Rate:Q', 'Transaction_Count:Q', 'Fraud_Count:Q']
).transform_filter(
    alt.datum.Analysis_Type == analysis
)

# Chart 3: Fraud rate by hour
chart3 = alt.Chart(hourly).mark_bar(color='steelblue').encode(
    alt.X('Hour:O', title='Hour of Day', axis=alt.Axis(labelAngle=0)),
    alt.Y('Fraud_Rate:Q', title='Fraud Rate (%)'),
    tooltip=['Month:O', 'Amount_Range:O', 'Hour:O', 'Fraud_Rate:Q', 'Transaction_Count:Q', 'Fraud_Count:Q']
).properties(
    title='Fraud Rate by Hour of Day',
    width=450,
    height=350
).transform_filter(
    alt.datum.Analysis_Type == analysis
).transform_filter(
    brush
)

# Link Charts 2 and 3
linked_charts = ((chart2 + chart2_labels) | chart3).add_params(analysis)

st.altair_chart(linked_charts, use_container_width=True)
st.caption('When transactions over $220 are excluded, the 200+ category only includes transactions from $200 to $220.')
st.caption('The hourly chart adjusts its y-axis to the selected data. Hover over a bar to check the number of transactions, as fraud rates based on fewer transactions may fluctuate more.')
st.caption('Source: Fraud Detection Handbook, simulated transaction data (2018). Visualizations created by the authors. The heatmap uses a symmetric logarithmic color scale.')

# After Charts 2 and 3
st.write('''Fraud rates generally increase with transaction amount. Excluding transactions over $220 reduces the fraud rate in the highest spending range from around 60% to 5–9%, but the relationship remains. Hourly fraud rates also suggest a tendency toward higher peaks between late evening and early morning, although the pattern varies across months and spending levels. What might explain these patterns?''')

# Chart 4: Fraud scenarios by amount
st.subheader('What Is Behind These Fraud Patterns?')
st.write('Compare the three fraud scenarios across different transaction amount ranges. Each bar shows the percentage of fraudulent transactions attributed to each recorded scenario.')

fraud_only = df[df['TX_FRAUD'] == 1]

scenario = fraud_only.groupby(['Amount_Range', 'TX_FRAUD_SCENARIO'])['TX_FRAUD'].count().reset_index()
scenario = scenario.rename(columns={'TX_FRAUD': 'Fraud_Count'})

scenario['Percentage'] = scenario['Fraud_Count'] / scenario.groupby('Amount_Range')['Fraud_Count'].transform('sum') * 100

scenario['TX_FRAUD_SCENARIO'] = scenario['TX_FRAUD_SCENARIO'].map({
    1: 'Amount-based Fraud',
    2: 'Compromised Terminal',
    3: 'Compromised Card'
})

chart4 = alt.Chart(scenario).mark_bar().encode(
    alt.X('Amount_Range:O', title='Transaction Amount ($)', sort=['0-25', '25-50', '50-100', '100-200', '200+'], axis=alt.Axis(labelAngle=0)),
    alt.Y('Percentage:Q', title='Share of Fraudulent Transactions (%)', scale=alt.Scale(domain=[0, 100])),
    alt.Color('TX_FRAUD_SCENARIO:N', title='Fraud Scenario', scale=alt.Scale(
        domain=['Amount-based Fraud', 'Compromised Terminal', 'Compromised Card'],
        range=['tomato', 'steelblue', 'orange']
    )),
    tooltip=['Amount_Range:O', 'TX_FRAUD_SCENARIO:N', 'Fraud_Count:Q', 'Percentage:Q']
).properties(
    title='Fraud Scenarios Across Spending Levels',
    width=700,
    height=400
)

st.altair_chart(chart4, use_container_width=True)
st.caption('Source: Fraud Detection Handbook, simulated transaction data (2018). Visualization created by the authors.')

# After Chart 4
st.write('''Compromised terminals account for most low-value fraud,
while compromised cards dominate at higher spending levels.
These patterns partly reflect the simulation rules, which flag
transactions over $220 as fraud and inflate certain compromised
card transactions to five times their original amount. But do
fraudulent transactions also tend to be larger in the real world?''')

# Chart 5: Average transaction amounts in SEPA (ECB)
st.subheader('What Does Fraud Look Like in the Real World?')

st.write('Choose a transaction type to explore how average card transaction amounts changed from 2015 to 2019.')

ecb = pd.DataFrame({
    'Year': [2015, 2016, 2017, 2018, 2019],
    'Fraudulent': [130, 102, 95, 86, 77],
    'All Transactions': [63, 59, 57, 55, 52]
})

ecb_long = ecb.melt(
    id_vars=['Year'],
    var_name='Transaction Type',
    value_name='Average Amount'
)

transaction_type = st.selectbox(
    'Choose a transaction type',
    ['Both', 'Fraudulent', 'All Transactions']
)

if transaction_type == 'Both':
    ecb_filtered = ecb_long
else:
    ecb_filtered = ecb_long[
        ecb_long['Transaction Type'] == transaction_type
    ]

chart5 = alt.Chart(ecb_filtered).mark_line(
    point=True
).encode(
    x=alt.X(
        'Year:O',
        title='Year',
        axis=alt.Axis(labelAngle=0)
    ),
    y=alt.Y(
        'Average Amount:Q',
        title='Average Transaction Amount (€)',
        scale=alt.Scale(domain=[0, 150])
    ),
    color=alt.Color(
        'Transaction Type:N',
        title='Transaction Type',
        scale=alt.Scale(
            domain=['Fraudulent', 'All Transactions'],
            range=['tomato', 'steelblue']
        )
    ),
    tooltip=[
        alt.Tooltip('Year:O', title='Year'),
        alt.Tooltip('Transaction Type:N'),
        alt.Tooltip(
            'Average Amount:Q',
            title='Average Amount (€)',
            format='.2f'
        )
    ]
).properties(
    title='Average Card Transaction Amounts in SEPA',
    width=700,
    height=400
)

st.altair_chart(chart5, use_container_width=True)

st.caption('SEPA stands for the Single Euro Payments Area.')

st.write('Source: [ECB – Seventh Report on Card Fraud (2021), Chart 2, Page 8](https://www.ecb.europa.eu/pub/pdf/cardfraud/ecb.cardfraudreport202110~cac4c418e8.en.pdf#page=9)')

# Conclusion
st.subheader('So What Can We Learn?')

st.write('''The ECB data shows that fraudulent transactions had higher
average amounts than card transactions overall from 2015 to 2019,
although the gap narrowed over time. This is consistent with the
general spending pattern in our simulated data, but the ECB data
does not directly measure fraud rates across spending levels.

Our analysis suggests that transaction amount, time of day, and
different fraud scenarios are all worth exploring. However, some
patterns are shaped by the simulation rules rather than real-world
behavior. Transaction amount alone cannot determine whether a
purchase is fraudulent.''')

# Data sources and citations
st.subheader('Data Sources and Citations')

st.markdown('''
- [Simulated Credit Card Transactions – Fraud Detection Handbook](https://github.com/Fraud-Detection-Handbook/simulated-data-raw/tree/main/data)

- [Transaction Data Simulator – Fraud Scenarios](https://fraud-detection-handbook.github.io/fraud-detection-handbook/Chapter_3_GettingStarted/SimulatedDataset.html)

- [European Central Bank – Seventh Report on Card Fraud (2021), Chart 2, Page 8](https://www.ecb.europa.eu/pub/pdf/cardfraud/ecb.cardfraudreport202110~cac4c418e8.en.pdf#page=9)
''')

st.write('''Qiong Zhou and Yifei Yu created all five visualizations.
Charts 1 through 4 use simulated transactions from the Fraud Detection Handbook.
Chart 5 uses average transaction amounts from Chart 2 of the ECB report.''')

st.markdown('''
[View the Python code used to create all five visualizations](https://github.com/qiongzhou0830/is445_final_project/blob/main/streamlit_app.py)
''')
