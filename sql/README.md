# Meridian Capital Markets Trading Activity Report

**Date: December 1, 2026**

## 1. Executive Summary

Meridian Capital Markets recorded 1,000 trades totaling $6.12 billion across 20 clients. Equities accounted for the largest share of recorded value (44.64%). The five largest buyers by recorded trade value accounted for 33.87% of the $6.12 billion total across all trade statuses. Monthly settled trade values fluctuated without a sustained upward or downward trend.

Overall, 20.6% of records were settled, with little variation across instrument types. Of the three largest trades, two totaling $48.11 million remained pending and one was cancelled. Data quality issues may affect these results and should be validated before informing business decisions.

## 2. Business Objectives

The objectives of this analysis are to:

**1. Measure overall trading activity and trends over time**

**2. Evaluate trading activity and value concentration across instrument types and clients**

**3. Assess trade statuses and identify unusual records or data quality issues**

## 3. Data Overview

This analysis reviews 1,000 Meridian Capital Markets trade records covering January 2, 2025, through June 29, 2026.
The data includes trade and instrument identifiers, instrument types, trade dates, buyers, sellers, quantities, prices in USD, and trade statuses.
Data quality issues may affect reported metrics and findings. These issues are discussed in the *Limitations* section.

## 4. Key Business Metrics

| Metric | Value | Description |
|---|---:|---|
| Total Trades | 1,000 | Total number of recorded transactions. |
| Total Traded Value | $6,118,931,701.84 | Aggregate value of recorded trades. |
| Settlement Rate | 20.6% | Percentage of recorded trades with a settled status. |
| Unique Clients | 20 | Number of distinct trading participants across buyers and sellers. |
| Average Trade Value | $6,118,931.70 | Mean value per trade. |

Meridian Capital Markets recorded 1,000 trades representing approximately $6.12 billion in recorded value across 20 distinct clients. The average trade value was approximately $6.12 million.
Of these records, 206 (20.6%) have a settled status, while 794 have other statuses.

## 5. Key Findings

### 5.1 Trading Activity and Temporal Trends

**Business Question:** How does the value of settled trades vary over time?

| Month | Settled trade count | Settled trade value |
|---|---:|---:|
| 2025-01 | 10 | $36.56M |
| 2025-02 | 9 | $66.65M |
| 2025-03 | 9 | $56.29M |
| 2025-04 | 8 | $72.09M |
| 2025-05 | 13 | $61.76M |
| 2025-06 | 10 | $67.18M |
| 2025-07 | 16 | $78.05M |
| 2025-08 | 14 | $98.21M |
| 2025-09 | 8 | $20.10M |
| 2025-10 | 15 | $64.23M |
| 2025-11 | 12 | $84.28M |
| 2025-12 | 11 | $96.06M |
| 2026-01 | 15 | $81.12M |
| 2026-02 | 13 | $59.56M |
| 2026-03 | 13 | $88.69M |
| 2026-04 | 6 | $53.94M |
| 2026-05 | 12 | $64.02M |
| 2026-06 | 12 | $56.88M |

**Key Finding:** August 2025 has the highest settled value ($98.21M), followed by a fall to $20.10M in September. Record counts also fall from 14 to 8, so the decline reflects both fewer trades and lower value. Monthly values fluctuate rather than showing a sustained increase or decrease.

### 5.2 Trading Activity by Instrument Type

**Business Question:** Which instrument types account for the most activity?

| Instrument type | Trade count | Recorded value | Value share |
|---|---:|---:|---:|
| Equity | 456 | $2,731.38M | 44.64% |
| ETF | 271 | $1,722.63M | 28.15% |
| Bond | 273 | $1,664.91M | 27.21% |

**Key Finding:** Equities account for the largest individual share of processing activity, while bonds and ETFs remain substantial parts of the business. Equities lead in both count (45.6%) and value (44.64%). ETFs generate more value than bonds despite having two fewer records.

### 5.3 Client Activity and Concentration

**Business Question:** Which clients are most active, and which buyers account for the largest share of trade value?

| Buyer | Buy-side records | Recorded buy-side value | Share of total recorded value |
|---|---:|---:|---:|
| Colborne Capital LLC | 67 | $440.29M | 7.20% |
| Atlas Trading Group | 53 | $435.69M | 7.12% |
| Everest Capital Group | 56 | $431.09M | 7.05% |
| Vantage Securities Inc | 60 | $407.94M | 6.67% |
| Sterling Market Partners | 56 | $357.68M | 5.85% |

**Key Finding:** The five leading buyers account for 33.87% of recorded value. Colborne leads both overall participation and buyer value, but its 7.20% value share is only slightly above Atlas (7.12%) and Everest (7.05%). Activity is distributed across several leading clients.

### 5.4 Trade Settlement Performance

**Business Question:** Does the share of settled trades vary across instrument types?

| Type | Total | Settled | Executed | Pending | Rejected | Cancelled | Settled share |
|---|---:|---:|---:|---:|---:|---:|---:|
| Equity | 456 | 93 | 102 | 90 | 85 | 86 | 20.39% |
| Bond | 273 | 56 | 52 | 54 | 59 | 52 | 20.51% |
| ETF | 271 | 57 | 49 | 51 | 58 | 56 | 21.03% |

**Key Finding:** Settled shares range from 20.39% for equities to 21.03% for ETFs, a gap of only 0.64 percentage points. Equities have the most pending records (90), consistent with their larger overall volume.

### 5.5 Unusual Trading Activity

**Business Question:** Which records stand out by value or data quality and may affect interpretation?

| Observation | Records |
|---|---:|
| Unusually Large Trades | 18 |
| Negative prices | 23 |
| Missing instrument IDs | 88 |
| Missing buyer or seller | 33 |
| Repeated trade ID occurrences | 48 |

A trade is classified as unusually large when its recorded value exceeds the statistically derived threshold of $20.89 million.

**The three largest trades across all statuses are:**

| Trade ID | Recorded value | Status |
|---|---:|---|
| TRD-8A95AE456F | $24.10M | Pending |
| TRD-BDD5B4DAE3 | $24.02M | Cancelled |
| TRD-D8865A73AE | $24.01M | Pending |

**Key Finding:** None of the three largest recorded trades has settled: two remain pending, with a combined value of $48.11M, and one valued at $24.02M was cancelled.

## 6. Limitations

The dataset has not been cleaned. Issues such as missing values, repeated trade IDs, and negative prices may affect the accuracy of reported metrics and findings.
