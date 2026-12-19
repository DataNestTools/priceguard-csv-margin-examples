# Catch margin drops before a supplier price import

By DataNest Tools, the developer of [PriceGuard on Apify](https://apify.com/agreeable_wobbegong/priceguard-supplier-csv-checker). This public guide is free to read. Live calls use our paid Actor at $2 per 1,000 flagged SKUs. No credentials or real supplier files are included.

## Start here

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
