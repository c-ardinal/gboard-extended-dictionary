# gboard-extended-dictionary

日本語: [README.md](README.md)

Japanese dictionaries for the Gboard "Extended Dictionary" patch, built from SudachiDict and Wikidata.
Each output file is a Gboard personal-dictionary word list that can be imported as is.

## Output format

Gboard personal-dictionary word list, version 2, UTF-8 without BOM, LF line endings:

```
# Gboard Dictionary version:2
# Gboard Dictionary format:shortcut<TAB>word<TAB>language_tag<TAB>pos_tag
けんきゅう<TAB>研究<TAB>ja-JP<TAB>名詞サ変
```

- Columns: reading (hiragana), word, `ja-JP`, part-of-speech label. Every row has exactly 4 columns.
- The POS label is one of Gboard's Japanese labels. This build emits seven: 名詞, 名詞サ変, 名詞形動, 固有名詞, 組織, 人名 and 地名 (地名 only in the Wikidata dictionary).
- `gboard-extended-dictionary-all.zip` holds the base, extra and Wikidata dictionaries under their own file names (Deflate-compressed), with the same content as the `.txt` files.
- The zip has a fixed timestamp (1980-01-01) and fixed attributes, so the same input and the same zlib give identical bytes.

## Inputs (pinned)

| Input | URL | SHA-256 |
|---|---|---|
| SudachiDict small_lex.zip (release v20261015) | https://sudachi.s3-ap-northeast-1.amazonaws.com/sudachidict-raw/v1/20261015/small_lex.zip | 981b78cdc532ce058b34c76cd9acd3c9a6c771cc0ce528d7de92424b21172125 |
| SudachiDict core_lex.zip (release v20261015) | https://sudachi.s3-ap-northeast-1.amazonaws.com/sudachidict-raw/v1/20261015/core_lex.zip | e9ac06222f0ce401a0fef9b129e61e93d59e3ff395a1b037f498962ee5b8ad8b |
| SudachiDict notcore_lex.zip (release v20261015) | https://sudachi.s3-ap-northeast-1.amazonaws.com/sudachidict-raw/v1/20261015/notcore_lex.zip | 16072d75abe6a048947aacbcecfe1ab65a200965a9f1ddb7ceab366348fa21f2 |
| Mozc OSS dictionary00-09.txt | https://raw.githubusercontent.com/google/mozc/2b9916deb8204f121a91e6ddad7bf88f0567d706/src/data/dictionary_oss/dictionary0N.txt | listed in `tools/fetch_inputs.py` |
| Wikidata snapshot (2026-12-09) | https://github.com/c-ardinal/gboard-extended-dictionary/releases/download/wikidata-20261209/wikidata-p1814-ja-20261209.tsv | c957571f0777f64cf8f2584baa550ed9f8e5fc43ad0977390d6b5088603ede9c |

`tools/fetch_inputs.py` downloads all of them into `input/`, checks every SHA-256 and extracts the three CSVs.
The Wikidata TSV is downloaded directly from this repository's releases.
CI uses the same script.

## Run (Python 3.12+, stdlib only)

```
python -I tools/fetch_inputs.py input
python -I test_build_dictionary.py
python -I test_fetch_wikidata.py
python -I build_dictionary.py --base input/small_lex.csv input/core_lex.csv --extra input/notcore_lex.csv --wikidata input/wikidata-p1814-ja-20261209.tsv --mozc-dir input/mozc --out out
```

`--sizes` takes a comma-separated list. The default is `all` (every filtered row). A list such as `1000,10000,all` also writes subsets like `sudachi-ja-1k.txt` (subsets are not put in the bundle zip).

`--base` takes the CSVs for the base dictionary (small and core).
`--extra` is optional and takes the CSVs for the extra dictionary (notcore).
`--wikidata` is optional and builds the Wikidata dictionary from the pinned TSV.

The build writes these files to `out/`. Releases ship the first four (plus `LICENSE` and `NOTICE`):

- `sudachi-ja-all.txt` (base dictionary), every row ordered by Sudachi cost
- `sudachi-ja-notcore-extra.txt` (extra dictionary; only with `--extra`)
  - It holds only rows whose (reading, surface) is not already in the base dictionary.
  - Order: rows other than 人名 by cost first, then 人名 rows by cost, so names go to the back.
  - It is capped at 100,000 rows.
- `wikidata-ja-proper.txt` (Wikidata dictionary; only with `--wikidata`, see below)
- `gboard-extended-dictionary-all.zip`, the three files above in one zip
- `stats.json`, with row counts at every filter stage and a POS breakdown.
  For the extra dictionary it also records the rows available before the cap (by POS) and how many 人名 rows made it in. It also records the rows and size of the bundle zip.
- `sha256.txt`

### Importing

Import `gboard-extended-dictionary-all.zip` once to add every dictionary.
The `.txt` files can also be imported together in one go by selecting several of them in the file picker.

Importing several files at once, and files over 100,000 rows, needs the Extended Dictionary patch from Gboard-patches-jp with multi-file and large-file support ([PR #17](https://github.com/c-ardinal/Gboard-patches-jp/pull/17) and later).
It imports up to 1,000,000 rows, 32 MiB of picked files and 128 MiB after extraction per import. The build checks every output and the bundle against these limits.

### Size guidance

Mozc ingests at most 200,000 personal-dictionary entries in total on stock Gboard, and at most 1,000,000 with the Extended Dictionary patch. Your own entries count towards this limit.

Approximate row counts per file:

| File | Rows |
|---|---|
| Base dictionary (sudachi-ja-all) | about 87,000 |
| Extra dictionary (sudachi-ja-notcore-extra) | 100,000 |
| Wikidata dictionary | about 217,000 |
| Bundle zip (total) | about 404,000 |

On stock Gboard (200,000 entries), the base and extra dictionaries together fit; the bundle does not.
The Wikidata dictionary is ordered by sitelinks (number of Wikimedia sites with an article about the item), descending, so a truncated copy keeps the items with the most sitelinks.

Every output is re-parsed after writing (header, 4 columns, lengths, reading charset, POS label, no CR or BOM).
The build fails if any row violates these rules.

## Filters

0. **Unconnected entries.** Drop rows with LeftId or RightId -1. These are Sudachi reference/variant entries that are not used for analysis, and they all have cost 0, so they would otherwise sort to the top.
1. **POS.** Keep only these Sudachi classes, mapped to Gboard labels:
   - 名詞-普通名詞: サ変可能 → 名詞サ変, 形状詞可能 → 名詞形動, everything else → 名詞.
   - 名詞-固有名詞: 一般 → 固有名詞, 組織名 → 組織, 人名 (excluding 姓 and 名) → 人名.
   - Everything else is dropped: 地名, surname and given-name lists, verbs, adjectives, symbols, emoticons.
2. **Surface.** Drop a row if its surface:
   - contains control characters or has leading/trailing whitespace;
   - is ASCII only;
   - contains whitespace anywhere, or presentation forms: Letterlike Symbols / Number Forms (U+2100-218F),
     Enclosed CJK / CJK Compatibility (U+3200-33FF) or CJK Compatibility Ideographs (U+F900-FAFF);
   - contains Hangul (Jamo U+1100-11FF, Compatibility Jamo U+3130-318F, Syllables U+AC00-D7AF).
3. **Reading.** Convert katakana to hiragana (ヴ → ゔ, ー kept) and lowercase ASCII.
   Remove the separators ・ and = (まいける・じゃくそん → まいけるじゃくそん).
   Only hiragana, katakana, ー and `[0-9a-z]` are allowed. The reading and the surface must each be 256 characters or fewer.
4. **No conversion value.** Drop the row if the reading equals the surface, or equals the surface converted to hiragana and lowercased.
5. **Dedupe and novelty.** Dedupe on (reading, surface), keeping the lowest cost.
   Drop surfaces that already appear in the Mozc OSS dictionary.
   Sort by Sudachi cost, ascending.
   The base and extra dictionaries each go through these steps separately. Rows that are already in the base dictionary are then removed from the extra dictionary.

## Wikidata dictionary (optional)

`wikidata-ja-proper.txt` is a separate dictionary of proper nouns from Wikidata (CC0).
It is built only with `--wikidata` and is distributed apart from the base and extra dictionaries.

- **Input:** the pinned TSV `wikidata-p1814-ja-<YYYYMMDD>.tsv`.
  - Columns: qid, label_ja, kana, p31s, sitelinks.
  - It is published as an asset of a release of this repository (tag `wikidata-<YYYYMMDD>`).
    `tools/fetch_inputs.py` downloads it and checks its sha256 like every other input.
  - Its date, row count and sha256 are recorded in the `wikidata` section of `stats.json`.
  - Wikidata and WDQS results change over time; the pinned, dated TSV is the only reproducible input.
- **Making a new snapshot:**
  1. Run `python -I tools/fetch_wikidata.py input`. It queries WDQS and writes the TSV plus a `.sha256`. Re-running with the same date reuses the saved file.
  2. Upload the TSV as an asset of a release tagged `wikidata-<YYYYMMDD>`.
  3. Update the URL and sha256 in `tools/fetch_inputs.py` and the `--wikidata` path in the workflow.
- **Reading:** P1814 (name in kana). Spaces, ・ and = are removed, then the reading is normalised with the same rules as the base dictionary.
- **POS:** derived from P31 (instance of). The class table lives in `build_dictionary.py`.
  - Family-name and given-name items, disambiguation pages and biological taxa (such as 偶蹄目) → dropped
  - Q5 (human) → 人名
  - Schools, companies and organisations → 組織
  - Shrines, temples, stations, municipalities (including dissolved ones), mountains, rivers, islands, parks, roads and similar → 地名
  - Everything else → 固有名詞
- **Extra filters:**
  - Labels with a parenthetical disambiguator (containing "(" or "（") are dropped.
  - Surfaces longer than 32 characters are dropped.
  - **Reading/surface mismatch (drop_reading_mismatch).** P1814 is the reading of the name, not necessarily of the whole label. A row is dropped if either holds:
    - the kana in the surface (katakana compared as hiragana, ー included) do not appear in the reading in the same order as a subsequence
      (ヶ/ヵ, as in 富士見ヶ丘, are counters read が or か and are skipped; ゐ→い, ゑ→え, ぢ→じ, づ→ず and ゔ→ぶ are treated as equal on both sides),
      for example りそなホールディングス ← だいわぎんほーるでぃんぐす;
    - the reading is shorter than the number of kanji (including 々) in the surface, for example 姶良市立建昌小学校 ← けんしょう.
  - Rows already in the base dictionary's "all" file, in the extra dictionary, or in the Mozc OSS dictionary are dropped.
- **Order:** sitelinks (number of Wikimedia sites with an article about the item) descending, then QID ascending.
  - There is no cap; every surviving row is written.
  - `stats.json` records the POS breakdown for the whole file and, for reference, for the first 50,000 rows.

The fetch uses the three queries below. Labels are fetched by POSTing the items from the sitelinks result in batches of 10,000 in a VALUES block.

```
SELECT DISTINCT ?item ?class WHERE {
  ?item wdt:P1814 ?kana ; wdt:P31 ?class .
}

SELECT DISTINCT ?item ?sitelinks WHERE {
  ?item wdt:P1814 ?kana ; wikibase:sitelinks ?sitelinks .
}

SELECT ?item ?label ?kana WHERE {
  VALUES ?item { wd:Q... }
  ?item wdt:P1814 ?kana ; rdfs:label ?label .
  FILTER(LANG(?label) = "ja")
}
```

## Licence

- **Code:** the scripts in this repository are under the Apache License 2.0 (see `LICENSE`).
- **Base and extra dictionaries:** only the `sudachi-ja-*` files are derived from [SudachiDict](https://github.com/WorksApplications/SudachiDict),
  Apache License 2.0, Copyright (c) 2017-2023 Works Applications Co., Ltd.
  - SudachiDict includes UniDic and a part of NEologd. Their notices are reproduced in `NOTICE`.
  - The SudachiDict LEGAL file reproduced in `NOTICE` (v20261015) states that all files in that distribution are covered under the Apache License 2.0, and that core_lex.csv and notcore_lex.csv contain a part of NEologd.
  - In accordance with section 4 of the Apache License 2.0, `LICENSE` and `NOTICE` are included with the distributed files.
- **Wikidata dictionary:** uses data from Wikidata (https://www.wikidata.org/), released under CC0 1.0. The source is recorded in `NOTICE`.
- **Mozc OSS dictionary** (BSD-3-Clause and the licences listed in google/mozc):
  it is used only as an exclusion filter at build time and is not redistributed.
