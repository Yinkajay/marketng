# MarketPulse NG

A Python learning and portfolio project. The eventual goal is to forecast the
**next calendar month's retail food price in Nigerian naira per kilogram** for
selected commodities at specific Nigerian markets.

Current scope: **Day 1 — local Git setup, a fixed raw-data download, and raw-data
inspection**. Cleaning and exploratory analysis begin on Day 2.

## Reproduce Day 1

Run these commands from the project root in Bash/WSL:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/download_data.py
python scripts/inspect_raw.py
```

- `venv` creates an isolated Python environment; activation makes `python` and
  `pip` use that environment in the current terminal.
- `pip install -r requirements.txt` installs the recorded package versions.
  pandas handles tables; PyArrow reads the Parquet storage format.
- `download_data.py` uses the pinned URL in `data/source.json`, checks the file
  size and SHA-256 checksum, and saves the original bytes in `data/raw/`.
  If the raw file already exists, it verifies it without downloading again.
- `inspect_raw.py` reads the file and prints its size, date coverage, labels,
  schema, and a few real rows. It writes no transformed data.

Python used for Day 1: **3.12.3**. This machine lacked `ensurepip`, so the virtual
environment's pip was bootstrapped using the official installer from
<https://bootstrap.pypa.io/get-pip.py>. If `venv` reports the same issue on a fresh
machine, install your distribution's matching Python venv package, or bootstrap
pip inside the environment:

```bash
python3 -m venv --without-pip .venv
curl --fail --location https://bootstrap.pypa.io/get-pip.py --output /tmp/marketpulse-get-pip.py
.venv/bin/python /tmp/marketpulse-get-pip.py
```

Then activate the environment and continue with the dependency installation above.

## Fixed data source

The [Hugging Face dataset](https://huggingface.co/datasets/electricsheepafrica/wfp-nigeria-food-prices)
is published by Electric Sheep Africa and attributed by its dataset card to the
World Food Programme Price Database.

| Item | Recorded value |
| --- | --- |
| Dataset | `electricsheepafrica/wfp-nigeria-food-prices` |
| File | `train.parquet` |
| Revision | `9956dd0716c4225723336bc68fcb7644d7306748` |
| Local raw copy | `data/raw/train.parquet` |
| File size | 487,487 bytes |
| SHA-256 | `80ee777ada6c611d7b18a986571026dee003b61458c8c3d0e0868ee0157068c4` |

The [download URL](https://huggingface.co/datasets/electricsheepafrica/wfp-nigeria-food-prices/resolve/9956dd0716c4225723336bc68fcb7644d7306748/train.parquet)
contains the full revision rather than a moving branch such as `main`.
The checksum was obtained from Hugging Face's metadata for this exact revision
and verified against the downloaded file. The machine-readable record is
[`data/source.json`](data/source.json).

The filename `train.parquet` is the publisher's name for the file; we have not
created a forecasting training/test split.

## Reading one row

The downloaded, checksum-verified snapshot contains **54,883 rows and 16 columns**.
Its `date` range is **2002-01-15 through 2025-11-15**, representing reporting
months **January 2002 through November 2025**. Every nonmissing date uses day 15;
we use its year and month to read the reporting month. This overall range does
not establish that every market/commodity has a record in every month.

These are real rows from the pinned raw file, with selected columns shown:

| Date | Market | Commodity | Price (NGN) | Unit | Price type |
| --- | --- | --- | ---: | --- | --- |
| 2002-01-15 | Jibia (CBM) | Maize | 175.92 | KG | Wholesale |
| 2002-01-15 | Jibia (CBM) | Rice (imported) | 358.70 | KG | Wholesale |
| 2014-05-15 | Ibadan | Maize (white) | 59.21 | KG | Retail |
| 2014-05-15 | Ibadan | Maize (yellow) | 70.00 | KG | Retail |
| 2003-08-15 | Dawanau | Maize (white) | 2500.00 | 100 KG | Wholesale |

All five example rows have `currency = NGN` and `priceflag = actual`. For example,
the Ibadan white-maize row is a May 2014 retail price of **59.21 naira for one
kilogram**. The Dawanau row quotes **2,500 naira for 100 kilograms**.

One row is a recorded price value for a commodity, in a named market, for a
reporting date/month, unit, and price type. It is not an individual shopping
transaction, and the combination of month, market, and commodity alone should
not yet be assumed unique.

| Column | How to read it |
| --- | --- |
| `date` | Reporting date; its year and month identify the reporting month. |
| `market` | The named market. `market_id`, administrative areas, and coordinates provide additional location context. |
| `commodity` | The product and any variety or qualifier, such as `Rice (imported)`. |
| `price` | The price in `currency` for the quantity specified by `unit`. |
| `currency` | `NGN` means Nigerian naira. `usdprice` is a separate dollar-denominated field. |
| `unit` | The quoted quantity: `KG` means one kilogram; other units must be interpreted separately. |
| `pricetype` | `Retail` is the consumer sales price label; `Wholesale` is the bulk-trade price label. |
| `priceflag` | A separate source flag; it does not indicate retail versus wholesale. |

The snapshot contains only `NGN` in `currency`, both `Retail` and `Wholesale` in
`pricetype`, and 20 unit labels, including `KG`, `100 KG`, `L`, and `30 pcs`.
Its raw `priceflag` values are `actual`, `aggregate`, and `actual,aggregate`.
We have recorded these labels without deciding how to handle them.

Only a row with `currency = NGN` and `unit = KG` is already quoted in naira per
kilogram. The project's target also requires `pricetype = Retail`. We will decide
which foods, markets, flags, and units to use during later work; the raw download
has not been filtered or converted.

## Local Git

`git init -b main` initialized the local repository. It created Git's history
storage in `.git/` and selected the branch name `main`.

Git records versions of files selected with `git add`; `git commit` saves those
staged versions as a local checkpoint. It does not automatically upload files to
GitHub. `git status` shows what is staged and what has changed.

The Day 1 files selected for version control are `.gitignore`, this README,
`requirements.txt`, `data/source.json`, and the two Python scripts. `.gitignore`
excludes the raw download, `.venv/`, Python caches, and local credential files.
Recording a pinned source and checksum lets us recreate the data without putting
the binary download in Git.

No author name or email was configured in this environment. To save the first
commit, set your own identity for this repository, then commit:

```bash
git config user.name "Your Name"
git config user.email "your-email@example.com"
git status
git commit -m "Day 1: pin and inspect raw food price snapshot"
```

Replace the example name and email with the identity you want recorded in Git.
No remote repository has been configured.
