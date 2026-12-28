# Power BI model

The verified four-page report was built in Power BI Desktop in a Windows VM while PostgreSQL ran on macOS. The included PDF shows the original, pre-normalization unfiltered baseline and the owner confirmed filters work in Desktop. The editable PBIP is deliberately kept separate.

Import the six views in the analytics schema. Rename product_details to Product Details; keep the five summary views as unconnected validation tables rather than joining aggregate grain to detailed grain.

Core DAX:

```dax
Total Records = COALESCE(COUNTROWS('Product Details'), 0)
Active Records = CALCULATE([Total Records], KEEPFILTERS('Product Details'[status] = "Active"))
Discontinued Records = CALCULATE([Total Records], KEEPFILTERS('Product Details'[status] = "Discontinued"))
Discontinued Rate = DIVIDE([Discontinued Records], [Total Records])
Active Rate = DIVIDE([Active Records], [Total Records])
Unique Products = DISTINCTCOUNT('Product Details'[product_name])
Total Categories = DISTINCTCOUNT('Product Details'[category])
Total Regions = DISTINCTCOUNT('Product Details'[region_served])
```

Format rates as percentages with 2 decimal places; do not summarize launch year or decade. Slicers and charts use Product Details. The DAX status measures intersect their status predicates with existing filters, preventing inconsistent counts when the Status slicer is used. SQL counts distinct names case-insensitively to match the snapshot's 187 distinct names.

## Report QA

- Unfiltered: 191 records, 154 active, 37 discontinued, 19.37% discontinued rate, 187 unique names, 23 normalized categories, 15 region labels.
- Sports Drink: 11 records, 4 active, 7 discontinued, 63.64% discontinued.
- North America: 130 records, 94 active, 36 discontinued, 27.69% discontinued.
- Status = Discontinued: 37 records, 0 active, 37 discontinued, 100% discontinued (without other filters).
- Clear filters: restore baseline. Verify cross-filtering and multiple simultaneous slicers.

Use the optional read-only role in the runbook for Power BI. The PDF cannot reproduce interactive filtering; keep your private editable project locally and export new snapshots if required.

## Refresh after category normalization

Run the updated ETL against your existing project database, then open the private PBIP in Power BI Desktop and select Home → Refresh. All six SQL views retain their schema and expose the normalized categories. Remove any hard-coded source-category filters, verify Fruit Juice = 5 (3 discontinued), Water = 10 (4 discontinued), 23 categories, and the unchanged overall baseline. Rename region visuals/labels to “Reported region labels” and note the overlapping geographic scopes. Add the Sports Drink research question and limitations shown in the case study, then export the refreshed report. The current browser dashboard is generated directly from the normalized CSV; it is not a new Power BI export.
