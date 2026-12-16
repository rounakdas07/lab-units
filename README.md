# 3 of 13 blood tests lose detail if only the SI value is kept

Prepared for Full Health Medical by Rounak Das, 16 December 2026

Among 82,360 complete pairs of results, 19,069 share a reported SI value with a different original value on the same test. Total Calcium has the largest share at 100.0%. A software team can use the examples below to check whether importing and exporting a result preserves its original value and unit.

## Data and checks

Pulled on 16 December 2026.

- [CDC codebook and units](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.htm)
- [CDC NHANES 2021–23 chemistry data](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/BIOPRO_L.xpt)

The CDC file contains 7,199 unique participant records. A field beginning LBX is paired with an LBD field sharing the same suffix plus SI. After rounding binary storage noise to six decimals, the script counts distinct source values for every reported SI value. The percentage counts all complete pairs sharing an SI value with another source value. Examples use the most common such SI value, breaking ties by the smaller number.

Highest affected percentage first, then field code.

These are recorded values from one US survey. No clinical error or software defect is implied. Original and SI units vary with the analyte and both field labels are in the download. A zero applies only to the values observed here.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python -m pip install pandas==2.2.3
python analyse.py
python render.py
```

The first command installs the data reader for the CDC transport file. The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
