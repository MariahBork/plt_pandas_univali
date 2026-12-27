# Game Review Analysis

Exploratory data analysis of **944 Genshin Impact reviews** collected from an app store,
using Python with pandas and matplotlib. The script cleans the dataset, slices it by
sentiment and produces the summary statistics and charts that describe it.

## What the script does

1. **Loads** the review CSV (944 rows, 14 columns)
2. **Converts** `score` and `thumbsUpCount` to numeric, coercing invalid values to `NaN`
3. **Drops** rows missing either numeric field
4. **Calculates** mean and standard deviation for both
5. **Filters** positive reviews into `filtered_simple.csv`
6. **Filters** positive reviews with a high score into `filtered_compound.csv`
7. **Groups** by sentiment to get the average score and the review count
8. **Plots** three charts and saves them as PNG

## The data

| Column | Meaning |
|---|---|
| `content` | Review text |
| `score` | Rating, **normalised from 0 to 1** (5 stars = 1.0) |
| `thumbsUpCount` | How many users found the review helpful |
| `at` | Review date |
| `sentiment` | `POSITIVE` or `NEGATIVE` |
| `appVersion` | Version reviewed |

## Results

```
Clean rows: 944
Mean score: 0.9951        Mean thumbs up: 53.34

Reviews by sentiment:
  NEGATIVE   434
  POSITIVE   510

Positive reviews:            510
Positive reviews, score ≥0.8: 508
```

The dataset is heavily skewed: the average score is 0.995 out of 1, so almost every
review is a five-star rating regardless of sentiment. That is worth knowing before
reading anything into the averages — a mean near the ceiling leaves no room for
variation.

## Two bugs I fixed in this script

**The score scale was misread.** The filter originally used `score > 4`, treating the
column as if it were 1 to 5 stars. It is normalised to 0–1, so the condition matched
nothing and the output CSV was written with headers only. The fix compares against `0.8`,
the equivalent of "above four stars".

**The sentiment value had the wrong case.** The filter compared `sentiment == 'Positive'`
while the dataset stores `'POSITIVE'`. It matched zero rows. The fix uses a named
constant, `SENTIMENTO_POSITIVO = 'POSITIVE'`, so the value appears once.

Both bugs were silent: the program ran to the end and produced valid-looking CSV files
that were empty of data.

## How to run

```bash
git clone https://github.com/MariahBork/plt_pandas_univali.git
cd plt_pandas_univali
pip install pandas matplotlib seaborn
python main.py
```

The CSV is read from the script's own directory, so the project runs from a clone without
editing paths. Outputs: `filtered_simple.csv`, `filtered_compound.csv`,
`media_por_categoria.png`, `contagem_por_categoria.png` and `dispersao_por_categoria.png`.

## Structure

```
plt_pandas_univali/
├── main.py                    analysis script
├── GenshinImpact_*.csv        raw review data
├── filtered_simple.csv        positive reviews
├── filtered_compound.csv      positive reviews with high score
└── *.png                      generated charts
```

## What I would do differently

- **Check the data before filtering.** Both bugs above would have been caught by printing
  `data['sentiment'].unique()` and `data['score'].describe()` first — one line each.
- **Assert on the result.** `assert len(filtered) > 0` would have turned a silent empty
  output into an immediate failure.
- **Extract the paths to constants** at the top of the file instead of repeating the
  filenames in each `to_csv` call.
- **Move from a script to functions**, so each step can be tested on its own.

---

**Author:** Mariah Bork · Computer Science, Univali

---

## What the analysis found after the fixes

With the two filters working, the numbers finally say something — and the most useful
finding is that one of the columns does not mean what it looks like.

### `score` is not a star rating

The column is the **confidence of the sentiment model**, from 0 to 1, and it is the same
number stored inside the `result` column: all 944 rows match to the tenth decimal place.
It is a copy, not a separate measurement.

That matters because the filter compares it against `0.8`. Since the confidence is almost
always at the ceiling — the minimum in the whole dataset is `0.5438` and 95.3% of the rows
are above `0.99` — the cut separates almost nothing:

| | Rows | With `score ≥ 0.8` |
|---|---|---|
| POSITIVE | 510 | 508 (99.6%) |
| **NEGATIVE** | **434** | **431 (99.3%)** |

The negative reviews pass the "high score" filter too, because the column measures the
model's certainty about its own label, not the quality of the review.

### `thumbsUpCount` is where the signal is

The average marks per review looks similar (61 for negative, 47 for positive). The
distribution has a long tail, so the average lies. The **median** is what happens to the
typical review:

| Sentiment | Mean | Median | 90th percentile | Max |
|---|---|---|---|---|
| NEGATIVE | 61.0 | **7** | 153 | 2,138 |
| POSITIVE | 46.8 | **1** | 73 | 3,601 |

A negative review gets marked helpful **seven times more often** than a positive one. One
single positive review reached 3,601 marks and drags its average up.

### Comparing the date column as text gives the wrong answer

`at` is stored as `dd/mm/aaaa`. As a string, the minimum reads `01/02/2024` and the maximum
`31/01/2024` — it looks like February comes before January. Converted to a real date, the
first review is `02/01/2024` and the last is `27/03/2024`.

### Confidence and helpfulness are unrelated

The correlation between `score` and `thumbsUpCount` is about zero. It makes sense: one is
how sure the model was about its own label, the other is whether a human found the review
useful.

## Other fixes

- Matplotlib and seaborn are now **optional**: the script computes everything with pandas
  and only draws if they exist. Before, a missing matplotlib killed it on line 2.
- The scatter plot **was never saved** — the script only called `plt.show()`, while the
  README claimed it produced the PNG.
- `__pycache__/main.cpython-314.pyc` was committed. Removed, with a `.gitignore`.
- Paths use the script's own directory, so it runs from any folder.
- `assert len(...) > 0` on both filters: an empty result now fails loudly instead of
  writing a CSV with only a header.

## See it

> **Live:** https://mariahbork.github.io/plt_pandas_univali/

`index.html` shows the same numbers as charts, with every figure calculated from the CSV
and cross-checked against it.
