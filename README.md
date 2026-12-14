# IS445 Final Project: Credit Card Fraud Analysis

## Beyond the Price Tag: What Makes a Credit Card Transaction Risky?

This project explores how transaction amount, time of day, and different fraud scenarios relate to credit card fraud using simulated transaction data and real-world card fraud statistics.

## Visualizations

- Median transaction amounts for normal and fraudulent transactions.
- Interactive heatmap of fraud rates by month and transaction amount range.
- Linked bar chart of hourly fraud rates.
- Stacked bar chart of fraud scenarios across spending levels.
- Interactive line chart of average transaction amounts for fraudulent and all card transactions in SEPA from 2015 to 2019.

## Data Sources

- [Simulated Credit Card Transactions](https://github.com/Fraud-Detection-Handbook/simulated-data-raw/tree/main/data)
- [Fraud Detection Handbook](https://fraud-detection-handbook.github.io/fraud-detection-handbook/Chapter_3_GettingStarted/SimulatedDataset.html)
- [European Central Bank - Seventh Report on Card Fraud](https://www.ecb.europa.eu/pub/pdf/cardfraud/ecb.cardfraudreport202110~cac4c418e8.en.pdf)

## Authors

- Qiong Zhou
- Yifei Yu

## Run Locally

`pip install -r requirements.txt`



`streamlit run streamlit_app.py`

## Streamlit App

[https://is445finalproject-bw9rhqhhcwydcky3uefevc.streamlit.app/](https://is445finalproject-bw9rhqhhcwydcky3uefevc.streamlit.app/)

## License

The project code is licensed under the Apache License 2.0.
Third-party data remains subject to its original licensing terms.
