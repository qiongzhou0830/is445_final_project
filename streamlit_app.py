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

st.title('Does Spending More Mean a Higher Risk of Credit Card Fraud?')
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
vary with transaction amount and time.''')


# Chart 1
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

labels1 = chart1.mark_text(
    dy=-12,
    size=14
).encode(
    text=alt.Text('TX_AMOUNT:Q', format='$.2f'),
    color=alt.value('#808080')
)

st.altair_chart(chart1 + labels1, use_container_width=True)

st.caption('Source: Fraud Detection Handbook, simulated transaction data (2018). Visualization created by the authors.')


# Connective paragraph 1
normal_median = amount[amount['TX_FRAUD'] == 'Normal']['TX_AMOUNT'].iloc[0]
fraud_median = amount[amount['TX_FRAUD'] == 'Fraudulent']['TX_AMOUNT'].iloc[0]

st.write(f'''Fraudulent transactions in our simulated data tend to be larger:
the median is ${fraud_median:.2f}, compared with ${normal_median:.2f}
for normal transactions. Does that make a large purchase riskier?
Not necessarily. To explore this question, we group transactions by
amount and compare the percentage that were fraudulent in each
amount range, month by month.''')


# Chart 2
fraud_rate = df.groupby(
    ['Month', 'Amount_Range'],
    observed=True
)['TX_FRAUD'].mean().reset_index()

fraud_rate['TX_FRAUD'] = fraud_rate['TX_FRAUD'] * 100

fraud_rate = fraud_rate.rename(
    columns={'TX_FRAUD': 'Fraud_Rate'}
)

st.subheader('Explore Fraud Risk by Month')

st.write('Choose a month below to compare fraud rates across different transaction amount ranges. Hover over a bar to see its exact fraud rate.')

month = st.selectbox(
    'Choose a month',
    sorted(fraud_rate['Month'].unique())
)

filtered = fraud_rate[fraud_rate['Month'] == month]

chart2 = alt.Chart(filtered).mark_bar(
    color='steelblue'
).encode(
    x=alt.X(
        'Amount_Range:N',
        title='Transaction Amount ($)',
        sort=['0-25', '25-50', '50-100', '100-200', '200+'],
        axis=alt.Axis(labelAngle=0)
    ),
    y=alt.Y(
        'Fraud_Rate:Q',
        title='Fraud Rate (%)',
        scale=alt.Scale(domain=[0, 70])
    ),
    tooltip=[
        alt.Tooltip('Month:N', title='Month'),
        alt.Tooltip('Amount_Range:N', title='Amount Range ($)'),
        alt.Tooltip('Fraud_Rate:Q', title='Fraud Rate (%)', format='.2f')
    ]
).properties(
    title='How Does Fraud Risk Change with Transaction Amount?',
    width=700,
    height=400
)

labels2 = chart2.mark_text(
    dy=-12,
    size=14,
    color='#808080'
).encode(
    text=alt.Text('Fraud_Rate:Q', format='.2f')
)

st.altair_chart(chart2 + labels2, use_container_width=True)

st.caption('Source: Fraud Detection Handbook, simulated transaction data (2018). Visualization created by the authors.')


# Connective paragraph 2
st.write('''Across all six months, transactions below $200 have fraud
rates of around 1% or less, while transactions of $200 or more have
fraud rates close to 60% in our simulated dataset. However, this
pattern is partly influenced by the rules used to generate the data-transactions over $220 would be designed as fraud.
So it should not be interpreted as the actual probability of fraud for
a $200 purchase. To see whether fraudulent transactions also tend
to be larger in the real world, we turn to data from the European
Central Bank.''')


# Chart 3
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

chart3 = alt.Chart(ecb_filtered).mark_line(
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

st.altair_chart(chart3, use_container_width=True)

st.caption('SEPA stands for the Single Euro Payments Area.')

st.write('Source: [ECB – Seventh Report on Card Fraud (2021), Chart 2, Page 8](https://www.ecb.europa.eu/pub/pdf/cardfraud/ecb.cardfraudreport202110~cac4c418e8.en.pdf#page=9)')

# Conclusion
st.subheader('So What Can We Learn?')

st.write('''The real-world data shows that fraudulent card transactions
had a higher average amount than card transactions overall from 2015
to 2019, although the gap became smaller over time. The ECB reports
average amounts rather than medians, so the figures are not directly
comparable to our first chart.

Both datasets suggest that transaction amount is worth considering
when studying fraud. However, the ECB data does not tell us the
probability of fraud at different spending levels. A large purchase
alone is not enough to determine whether a transaction is fraudulent.''')

# Data sources and citations
st.subheader('Data Sources and Citations')

st.markdown('''
- [Simulated Credit Card Transactions – Fraud Detection Handbook](https://github.com/Fraud-Detection-Handbook/simulated-data-raw/tree/main/data)

- [Transaction Data Simulator – Fraud Scenarios](https://fraud-detection-handbook.github.io/fraud-detection-handbook/Chapter_3_GettingStarted/SimulatedDataset.html)

- [European Central Bank – Seventh Report on Card Fraud (2021), Chart 2, Page 8](https://www.ecb.europa.eu/pub/pdf/cardfraud/ecb.cardfraudreport202110~cac4c418e8.en.pdf#page=9)
''')

st.write('''All three visualizations were created by Qiong Zhou
and Yifei Yu. The first and second visualizations use
the simulated transaction dataset. The third visualization
was recreated using data from Chart 2 of the ECB report.''')

st.markdown('''
[View the Python code used to create all three visualizations](https://github.com/qiongzhou0830/is445_final_project/blob/main/streamlit_app.py)
''')
