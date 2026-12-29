# School departures in the Ruhr region

The study asks whether the estimated increase in the share of school departures without a qualification persists when any one Ruhr locality is excluded. It pools rounded counts for 11 cities and four districts in the Ruhr region. The numerator is the administrative category `Abgangszeugnis ohne Abschluss`. The denominator is all departures from general-education schools in the source table, excluding continuing-education colleges.

| School year ending | Departures without a qualification | All departures | Estimated share |
| --- | ---: | ---: | ---: |
| 2024 | 2,165 | 49,720 | 4.35% |
| 2025 | 2,390 | 48,965 | 4.88% |

The increase persists when omitting any one locality in both years, ranging from about 0.42 to 0.64 percentage points. The ranges measure sensitivity to omission and the published counts are rounded. The study covers two years and offers no evidence of a particular cause. See [the extract](counts.json) and [the regional results](regional_results.json).

From the repository root:

```sh
python3 followup.py ruhr
python3 -m studies.ruhr.detail
```

To audit the input against the original, download the workbook separately and run `python3 studies/ruhr/source.py /path/to/124_26.xlsx`. The script checks its checksum and compares the extracted counts for both years.

© IT.NRW, Statistisches Landesamt, Düsseldorf, 2026. Agentic Research Lab selected 15 areas and the 2024–2025 counts, shortened area labels, converted the extract to JSON and computed the regional results and sensitivity analyses. [Source workbook](https://www.it.nrw/system/files/media/document/file/124_26.xlsx) · [Data licence Germany – attribution – version 2.0](https://www.govdata.de/dl-de/by-2-0)
