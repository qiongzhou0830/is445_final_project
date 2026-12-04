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

st.title('Does Spending More Mean a Higher Risk of Credit Card Fraud?')
st.write('By Yifei Yu, Qiong Zhou')
dates = pd.date_range('2018-04-01', '2018-09-30')
data = []
for date in dates:
    day = date.strftime('%Y-%m-%d')
    url = 'https://raw.githubusercontent.com/Fraud-Detection-Handbook/simulated-data-raw/main/data/' + day + '.pkl'
    data.append(pd.read_pickle(url))
df = pd.concat(data, ignore_index=True)

@st.cache_data
def load_data():
    dates = pd.date_range('2018-04-01', '2018-09-30')
    data = []
    for date in dates:
        day = date.strftime('%Y-%m-%d')
        url = 'https://raw.githubusercontent.com/Fraud-Detection-Handbook/simulated-data-raw/main/data/' + day + '.pkl'
        data.append(pd.read_pickle(url))
    return pd.concat(data, ignore_index=True)
df = load_data()

df['Month'] = df['TX_DATETIME'].dt.strftime('%Y-%m')
df['Hour'] = df['TX_DATETIME'].dt.hour
df['Amount_Range'] = pd.cut(df['TX_AMOUNT'],bins=[0, 25, 50, 100, 200, np.inf],labels=['0-25', '25-50', '50-100', '100-200', '200+'],right=False)

st.write(''' Fraud can hit any credit card transaction. But is it equally likely for all of them? 
         We looked at more than 1.75 million simulated transactions from April to September 2018 to find out, paying most attention to two things: 
         how much each transaction was for, and when it happened. ''')

amount = df.groupby('TX_FRAUD')['TX_AMOUNT'].median().reset_index()

amount['TX_FRAUD'] = amount['TX_FRAUD'].map({ 0: 'Normal', 1: 'Fraudulent'})

chart1 = alt.Chart(amount).mark_bar().encode(
    x=alt.X('TX_FRAUD:N', title='Transaction Type',axis=alt.Axis(labelAngle=0)),y=alt.Y('TX_AMOUNT:Q', title='Median Transaction Amount ($)'),color=alt.Color('TX_FRAUD:N', title='Transaction Type')
).properties(
    title='How Much Do Fraudulent Transactions Cost?',width=700,height=400
)

st.altair_chart(chart1, use_container_width=True)

st.write('''Fraudulent transactions in our data tend to be bigger: the median is $72.22, against $44.49 for normal ones. Does that make a big purchase riskier? Not necessarily. 
         To check, we split transactions into amount ranges and compare the fraud rate within each range, month by mont''')

fraud_rate = df.groupby(['Month', 'Amount_Range'], observed=True)['TX_FRAUD'].mean().reset_index()
fraud_rate['TX_FRAUD'] = fraud_rate['TX_FRAUD'] * 100
fraud_rate = fraud_rate.rename(columns={'TX_FRAUD': 'Fraud_Rate'})

month = st.selectbox('Choose a month', sorted(fraud_rate['Month'].unique()))

filtered = fraud_rate[fraud_rate['Month'] == month]

chart2 = alt.Chart(filtered).mark_bar(color='steelblue').encode(
    x=alt.X('Amount_Range:N',title='Transaction Amount ($)',sort=['0-25', '25-50', '50-100', '100-200', '200+'],axis=alt.Axis(labelAngle=0)),
    y=alt.Y('Fraud_Rate:Q', title='Fraud Rate (%)'),
    tooltip=['Amount_Range:N', 'Fraud_Rate:Q']
).properties(
    title='How Does Fraud Risk Change with Transaction Amount?',width=700,height=400)

text = chart2.mark_text(dy=-10, color='white',size=14).encode(text=alt.Text('Fraud_Rate:Q', format='.2f'))

st.altair_chart(chart2 + text, use_container_width=True)

st.write('''Whichever month you pick, the same pattern stands out.
         Transactions below 200 dollars have a fraud rate of around
         1 percent or less, while those of 200 dollars or more have a rate
         close to 60%. Part of this difference comes from how the
         simulated data was created,  as transactions above 220 dollars
         are automatically labeled as fraud. But do fraudulent
         transactions also tend to be larger in the real world?
         To explore this, we turn to data from the European Central Bank.''')

st.subheader('What Does Fraud Look Like in the Real World?')

ecb = pd.DataFrame({
    'Year': [2015, 2016, 2017, 2018, 2019],
    'Fraudulent': [130, 102, 95, 86, 77],
    'All Transactions': [63, 59, 57, 55, 52]
})

line1 = alt.Chart(ecb).mark_line(
    color='tomato', point=True
).encode(
    x=alt.X('Year:O', title='Year'),
    y=alt.Y('Fraudulent:Q', title='Average Transaction Amount (€)')
)

line2 = alt.Chart(ecb).mark_line(
    color='steelblue', point=True
).encode(
    x=alt.X('Year:O', title='Year'),
    y=alt.Y('All Transactions:Q', title='Average Transaction Amount (€)')
)

chart3 = (line1 + line2).properties(
    title='Average Card Transaction Amounts in SEPA',
    width=700,
    height=400
)

st.altair_chart(chart3, use_container_width=True)

st.write('Red: Fraudulent transactions. Blue: All card transactions.')

st.write('Source: [ECB – Seventh Report on Card Fraud (2021), Chart 2, Page 8](https://www.ecb.europa.eu/pub/pdf/cardfraud/ecb.cardfraudreport202110~cac4c418e8.en.pdf#page=9)')

st.write('''The real-world data shows a similar pattern. From 2015
         to 2019, fraudulent card transactions consistently had a
         higher average amount than card transactions overall, although
         the gap became smaller over time. The ECB uses average amounts
         rather than medians, so the figures are not directly comparable
         to our first chart. Still, both datasets suggest that transaction
         amount is worth paying attention to when studying fraud.
         A large purchase alone, however, is not enough to determine
         whether a transaction is fraudulent.''')

st.subheader('Data Sources')

st.write('[Simulated Credit Card Transactions – Fraud Detection Handbook](https://github.com/Fraud-Detection-Handbook/simulated-data-raw/tree/main/data)')

st.write('[Transaction Data Simulator – Fraud Scenarios](https://fraud-detection-handbook.github.io/fraud-detection-handbook/Chapter_3_GettingStarted/SimulatedDataset.html)')

st.write('[European Central Bank – Seventh Report on Card Fraud](https://www.ecb.europa.eu/pub/pdf/cardfraud/ecb.cardfraudreport202110~cac4c418e8.en.pdf)')

st.write('All three visualizations were created by the authors.')




