# Catch margin drops before a supplier price import

By DataNest Tools, the developer of [PriceGuard on Apify](https://apify.com/agreeable_wobbegong/priceguard-supplier-csv-checker). This public guide is free to read. Live calls use our paid Actor at $2 per 1,000 flagged SKUs. No credentials or real supplier files are included.

## Start here

**No Python?** [Match supplier IDs to store SKUs in Excel](#match-supplier-skus-to-shopify-variants-in-excel-365) before running a comparison.

[Open the live demo](https://apify.com/agreeable_wobbegong/priceguard-supplier-csv-checker) and inspect the prefilled example, or [download example.py](./example.py) and preview the request locally with Python 3.9+. No extra packages required.

~~~sh
python example.py
python example.py --control
python example.py --before old.csv --after new.csv
~~~

Offline mode prints sample inputs and illustrative expectations, or file lengths for your own files. It does not calculate live results. To send the demo to Apify, set APIFY_TOKEN privately and run `python example.py --live`. Adding --live with your files uploads both lists. Only use authorized data.

## A price alert misses this SKU

| SKU | Old cost | New cost | Retail | Cost change | Gross margin before → after |
| --- | ---: | ---: | ---: | ---: | ---: |
| 005 | $25 | $26 | $36 | +4% | 30.56% → 27.78% |

A 10% cost-change threshold misses this item. A 30% margin floor catches it. The minimum retail price rounded up to cents is $37.15. This excludes shipping, fees and taxes. Review suggestions before editing any prices.

## Match supplier SKUs to Shopify variants in Excel 365

**Before paying for a run**, check that both lists use the same IDs. If your vendor calls an item V-42 and your store calls it 005, comparing the raw lists can turn one price change into a missing item and a new item. This local worksheet needs no API key or store access.

1. Import via Data → From Text/CSV → Transform Data. Set both SKU columns to **Text** before Excel converts 005 to 5. Use a separate workbook per supplier and currency. Work on copies.
2. Create a sheet named Map with supplier ID in A, store variant SKU in B and current retail in C. Verify each pairing against your catalog. Never guess from a product title. Use one row per variant.
3. In a sheet named New, put supplier ID in A and new unit cost in B. In C2 enter the formula below and fill down. It requires exactly one case-sensitive match. Expand all ranges if you have more than 999 rows.

~~~text
=IF(OR(A2="",SUMPRODUCT(--EXACT(A2,Map!$A$2:$A$1000))<>1),"REVIEW",XLOOKUP(TRUE,EXACT(A2,Map!$A$2:$A$1000),Map!$B$2:$B$1000))
~~~

4. In D2 check for duplicate output SKUs and pull retail. Fill down. Stop on REVIEW, blank or invalid IDs, errors or nonpositive retail. Resolve conflicts before export.

~~~text
=IF(OR(C2="REVIEW",C2="",SUMPRODUCT(--EXACT(C2,$C$2:$C$1000))<>1),"REVIEW",XLOOKUP(TRUE,EXACT(A2,Map!$A$2:$A$1000),Map!$C$2:$C$1000))
~~~

**Test it locally.** Map V-42 to 005 at retail 36. Enter V-42 and 26 in New. Expect 005 and 36. Duplicate V-42 in Map and expect REVIEW. Remove the duplicate before continuing.

5. Copy values into a clean sheet in this order: C, B, currency code, D. Use the header `sku,price,currency,retail`. For the previous approved costs use store SKUs too, without retail. Inspect both CSVs in a text editor. Confirm leading zeros, decimal points and comma separators. A partial vendor update is not a full catalog: restrict both lists to the same intended scope before interpreting missing items.
6. [Compare the two lists in PriceGuard](https://apify.com/agreeable_wobbegong/priceguard-supplier-csv-checker). Only submit the required columns and only if authorized. Review the report before importing anything. Supplier quotes are not inventory valuation or FIFO costs. This workflow does not change Shopify.

## Try one SKU from a terminal

This example uses synthetic data. It calls the paid Actor once and should return one LOW_MARGIN row ($0.002 at the listed rate). Set APIFY_TOKEN privately in your environment. Never paste a token into a shared workflow or a support post.

~~~bash
curl --fail-with-body -sS -X POST 'https://api.apify.com/v2/actors/GXG53Yebh7BX4UI6T/run-sync-get-dataset-items' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<'JSON'
{"before":"sku,price,currency\n005,25,USD","after":"sku,price,currency,retail\n005,26,USD,36","threshold":10,"marginFloor":30}
JSON
~~~

Expect grossMarginPct 27.7778, grossProfitPerUnit 10 and minimumRetail 37.15. Change the retail price from 36 to 40 and run again to test the control. With 35% margin and only a 4% cost change, the expected output is an empty array.

## Connect n8n or Make

1. Trigger once when a new supplier CSV arrives. Retrieve the previous approved list and the new export as plain text. Check the file version to avoid paying twice for a duplicate delivery.
2. In an HTTP request step use POST to the URL above. Store the Bearer token in credentials. Choose a JSON body and map the two CSV strings to before and after. Use numeric threshold and marginFloor values. Start with the one-SKU example.
3. Route rows with belowMarginFloor set to true to a pricing review queue. Also review CHECK_ZERO, CHECK_CURRENCY and MISSING separately. An empty successful array means no alerts. Treat errors and timeouts as incomplete checks and inspect the run before retrying.
4. Replace your baseline only after review. For the next before input keep only sku,price,currency. Keep retail in after. Use asynchronous runs for jobs that may exceed 300 seconds.

## Prepare your own data

Use comma-separated text with the exact headers above. Keep SKU values unique, preserve leading zeros and omit quoted fields. Use positive retail values in the same currency as each cost. Omit the entire retail column to compare costs only. For questions, open an issue with invented rows. Never share tokens or customer data.
