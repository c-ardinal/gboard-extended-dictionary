# gboard-extended-dictionary

English: [README.en.md](README.en.md)

Gboard の「Extended Dictionary」パッチで使う日本語の辞書を、SudachiDict と Wikidata から生成するリポジトリです。
生成されるファイルは Gboard の単語リスト（ユーザー辞書）形式なので、そのままインポートできます。

## 出力形式

Gboard の単語リスト形式 version 2 です。文字コードは BOM なしの UTF-8、改行は LF です。

```
# Gboard Dictionary version:2
# Gboard Dictionary format:shortcut<TAB>word<TAB>language_tag<TAB>pos_tag
けんきゅう<TAB>研究<TAB>ja-JP<TAB>名詞サ変
```

- 列は「読み（ひらがな）」「単語」「`ja-JP`」「品詞」の順です。どの行もちょうど 4 列です。
- 品詞は Gboard の日本語品詞ラベルを使います。このビルドが出力するのは 名詞・名詞サ変・名詞形動・固有名詞・組織・人名・地名 の 7 種類です（地名 は Wikidata 固有名詞辞書のみ）。
- `gboard-extended-dictionary-all.zip` には基本辞書・追加辞書・Wikidata 固有名詞辞書の 3 ファイルを同名のまま収録しています（Deflate 圧縮）。中身は各 `.txt` と同一です。
- zip の日時は 1980-01-01、属性は固定のため、同一入力・同一 zlib ではバイト単位で同一の結果になります。

## 入力データ（バージョン固定）

| 入力                                              | URL                                                                                                                             | SHA-256                                                          |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| SudachiDict small_lex.zip（リリース v20261015）   | https://sudachi.s3-ap-northeast-1.amazonaws.com/sudachidict-raw/v1/20261015/small_lex.zip                                       | 981b78cdc532ce058b34c76cd9acd3c9a6c771cc0ce528d7de92424b21172125 |
| SudachiDict core_lex.zip（リリース v20261015）    | https://sudachi.s3-ap-northeast-1.amazonaws.com/sudachidict-raw/v1/20261015/core_lex.zip                                        | e9ac06222f0ce401a0fef9b129e61e93d59e3ff395a1b037f498962ee5b8ad8b |
| SudachiDict notcore_lex.zip（リリース v20261015） | https://sudachi.s3-ap-northeast-1.amazonaws.com/sudachidict-raw/v1/20261015/notcore_lex.zip                                     | 16072d75abe6a048947aacbcecfe1ab65a200965a9f1ddb7ceab366348fa21f2 |
| Mozc OSS dictionary00-09.txt                      | https://raw.githubusercontent.com/google/mozc/2b9916deb8204f121a91e6ddad7bf88f0567d706/src/data/dictionary_oss/dictionary0N.txt | `tools/fetch_inputs.py` に記載                                   |
| Wikidata スナップショット（2026-12-09）           | https://github.com/c-ardinal/gboard-extended-dictionary/releases/download/wikidata-20261209/wikidata-p1814-ja-20261209.tsv      | c957571f0777f64cf8f2584baa550ed9f8e5fc43ad0977390d6b5088603ede9c |

`tools/fetch_inputs.py` を実行すると、これらを `input/` にダウンロードします。
あわせて全ファイルの SHA-256 を照合し、3 つの CSV を取り出します。Wikidata の TSV も、このリポジトリのリリースから直接ダウンロードします。CI も同じスクリプトを使います。

## 実行方法（Python 3.12 以上、標準ライブラリのみ）

```
python -I tools/fetch_inputs.py input
python -I test_build_dictionary.py
python -I test_fetch_wikidata.py
python -I build_dictionary.py --base input/small_lex.csv input/core_lex.csv --extra input/notcore_lex.csv --wikidata input/wikidata-p1814-ja-20261209.tsv --mozc-dir input/mozc --out out
```

`--sizes` で出力件数をカンマ区切りで指定可能です。
既定値は `all`（フィルタ通過後の全行）です。`1000,10000,all` のように指定すると `sudachi-ja-1k.txt` などの部分辞書も出力します（部分辞書は一括 zip には非収録）。

`--base` に指定した CSV（small・core）から基本辞書を作ります。
`--extra` は省略可能で、指定した CSV（notcore）から追加辞書を作ります。
`--wikidata` は省略可能で、指定したバージョン固定の TSV から Wikidata 固有名詞辞書を作ります。

`out/` には次のファイルができます。リリースで配布するのは先頭 4 ファイル（と `LICENSE`・`NOTICE`）です。

- `sudachi-ja-all.txt`（基本辞書）：Sudachi のコストが低い順に全行を収めたもの
- `sudachi-ja-notcore-extra.txt`（追加辞書、`--extra` を指定したときのみ）
    - 基本辞書にない（読み, 表層形）の行だけを収めます。
    - 並び順は、人名以外をコスト順に並べた後に人名をコスト順に並べたものです。人名は後ろに回ります。
    - 上限は 100,000 行です。
- `wikidata-ja-proper.txt`（Wikidata 固有名詞辞書、`--wikidata` を指定したときのみ。後述）
- `gboard-extended-dictionary-all.zip`：上記 3 ファイルの一括 zip
- `stats.json`：フィルタの段階ごとの件数と品詞別の内訳。追加辞書については、上限で切る前の件数（品詞別）と、実際に収録した人名の件数も記録します。一括 zip の行数・サイズも記録します。
- `sha256.txt`

### 取り込み方

`gboard-extended-dictionary-all.zip` を 1 回インポートするだけで全辞書を取り込めます。
個別の `.txt` も、ファイル選択画面で複数を同時に選択すれば 1 回の操作で一括インポートできます。

一括インポートと 100,000 行を超えるファイルのインポートには、Gboard-patches-jp [v5.0.0-jp.2](https://github.com/c-ardinal/Gboard-patches-jp/releases/tag/v5.0.0-jp.2) 以降の Extended Dictionary パッチが必要です。
このパッチは 1 回のインポートにつき合計 1,000,000 行・選択ファイル合計 32 MiB・展開後合計 128 MiB まで取り込みます。各出力と一括 zip はビルド時にこの上限を検査します。

### 件数の目安

Mozc が取り込むユーザー辞書は、通常の Gboard では合計 200,000 件まで、Extended Dictionary パッチを当てると 1,000,000 件までです。自分で登録した単語もこの件数に含まれます。

各ファイルのおおよその件数は次のとおりです。

| ファイル                           | 件数           |
| ---------------------------------- | -------------- |
| 基本辞書（sudachi-ja-all）         | 約 87,000      |
| 追加辞書（sudachi-ja-notcore-extra） | 100,000      |
| Wikidata 固有名詞辞書              | 約 217,000     |
| 一括 zip（合計）                   | 約 404,000     |

通常の Gboard（上限 200,000 件）では、基本辞書と追加辞書の 2 ファイルが上限内に収まる構成です（一括 zip は上限超過）。
Wikidata 固有名詞辞書は sitelinks（記事のある Wikimedia サイト数）の多い順に並んでいます。途中で切り詰めると、sitelinks の多い項目から残ります。

書き出した後、すべての出力を読み直して検査します。
検査項目は、ヘッダ・列数 4・文字数・読みの文字種・品詞ラベル・CR や BOM がないことです。
1 行でも違反があればビルドは失敗します。

## フィルタ

0. **解析に使われない項目**：LeftId または RightId が -1 の行は除外します。
   これらは Sudachi の参照用・表記ゆれ用の項目で、形態素解析には使われません。コストがすべて 0 のため、残すと先頭に並んでしまいます。
1. **品詞**：次の Sudachi の品詞だけを残し、Gboard のラベルに対応付けます。
    - 名詞-普通名詞：サ変可能 → 名詞サ変、形状詞可能 → 名詞形動、それ以外 → 名詞
    - 名詞-固有名詞：一般 → 固有名詞、組織名 → 組織、人名（姓・名を除く）→ 人名
    - これ以外はすべて除外します（地名、姓・名の一覧、動詞、形容詞、記号、顔文字など）。
2. **表層形（単語）**：次のどれかに当てはまる行は除外します。
    - 制御文字を含む、または前後に空白がある
    - ASCII 文字だけでできている
    - どこかに空白を含む、または表示用の互換文字を含む
        - 互換文字の範囲：文字様記号・数字の形（U+2100-218F）、囲み CJK 文字・CJK 互換用文字（U+3200-33FF）、CJK 互換漢字（U+F900-FAFF）
    - ハングル（字母 U+1100-11FF、互換字母 U+3130-318F、音節 U+AC00-D7AF）を含む
3. **読み**：カタカナをひらがなに変換し（ヴ → ゔ、ー はそのまま）、英字は小文字にします。
   区切り記号の「・」と「=」は取り除きます（まいける・じゃくそん → まいけるじゃくそん）。
   使える文字はひらがな・カタカナ・ー・`[0-9a-z]` だけです。読みと表層形は、それぞれ 256 文字までです。
4. **変換しても意味がない語**：次のどちらかに当てはまる行は除外します。
    - 読みが表層形と同じ
    - 読みが、表層形をひらがな化・小文字化したものと同じ
5. **重複除去と既存語の除外**：
    - （読み, 表層形）が同じ行は、コストが最も低い 1 行だけを残します。
    - Mozc OSS 辞書に既にある表層形は除外します。
    - 残った行を Sudachi のコストが低い順に並べます。
    - 基本辞書と追加辞書は別々にこの処理をします。そのうえで、基本辞書にある行は追加辞書から除きます。

## Wikidata 固有名詞辞書（任意）

`wikidata-ja-proper.txt` は、Wikidata（CC0）の固有名詞から作る独立した辞書です。
`--wikidata` を指定したときだけ生成され、基本辞書・追加辞書とは別ファイルとして配布します。

- **入力:** バージョン固定の TSV `wikidata-p1814-ja-<YYYYMMDD>.tsv` です。
    - 列は qid、label_ja、kana、p31s、sitelinks です。
    - このリポジトリのリリース（タグ `wikidata-<YYYYMMDD>`）に添付ファイルとして置き、`tools/fetch_inputs.py` が他の入力と同じく sha256 を照合して取得します。
    - 取得日・行数・sha256 は `stats.json` の `wikidata` に記録されます。
    - Wikidata の内容と WDQS の結果は日々変わります。再現できる入力は、日付付きで固定したこの TSV だけです。
- **新しいスナップショットの作り方:**
    1. `python -I tools/fetch_wikidata.py input` を実行します。WDQS から取得し、TSV と `.sha256` を書き出します。同じ日付で再実行すると保存済みのファイルを使います。
    2. TSV を、タグ `wikidata-<YYYYMMDD>` のリリースに添付ファイルとしてアップロードします。
    3. `tools/fetch_inputs.py` の URL と sha256、ワークフローの `--wikidata` のパスを更新します。
- **読み:** P1814（かな表記）を使います。空白と「・」「=」を取り除いてから、基本辞書と同じ規則で正規化します。
- **品詞:** P31（分類）から決めます。対応表は `build_dictionary.py` にあります。
    - 姓・名の項目、曖昧さ回避ページ、生物の分類群（偶蹄目など）→ 除外
    - Q5（人間）→ 人名
    - 学校・企業・団体 → 組織
    - 神社・寺院・駅・市区町村（廃止を含む）・山・川・島・公園・道路など → 地名
    - それ以外 → 固有名詞
- **追加のフィルタ:**
    - 括弧付きの曖昧さ回避（「(」「（」を含む表記）は除外します。
    - 33 文字以上の表記は除外します。
    - **読みと表記の不一致（drop_reading_mismatch）:** P1814 は「名前」のかな表記で、ラベル全体の読みとは限りません。次のどちらかに当てはまる行は除外します。
        - 表記に含まれるかな（カタカナはひらがなにして比べ、ー も含む）が、同じ順番で読みの中に現れない（部分列になっていない）
            - ヶ・ヵ（富士見ヶ丘 など）は「が」「か」とも読むので比較から外します。
            - ゐ→い、ゑ→え、ぢ→じ、づ→ず、ゔ→ぶ は、表記と読みの両方で同じ文字とみなします。
            - 例：りそなホールディングス ← だいわぎんほーるでぃんぐす
        - 読みの文字数が、表記の漢字の数（々 を含む）より少ない
            - 例：姶良市立建昌小学校 ← けんしょう
    - 基本辞書の all・追加辞書・Mozc OSS 辞書に既にある語は除外します。
- **並び順:** sitelinks（記事のある Wikimedia サイト数）の多い順、同数なら QID の小さい順です。
    - 上限は設けず、条件を満たした行をすべて出力します。
    - `stats.json` には、全体と先頭 5 万行の品詞別件数を参考として記録します。

取得に使う SPARQL は次の 3 種類です。ラベルの取得は、sitelinks の結果から得た項目を 10,000 件ずつ VALUES に並べて POST します。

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

## ライセンス

- **コード**：このリポジトリのスクリプトは Apache License 2.0 です（`LICENSE` を参照）。
- **基本辞書・追加辞書**：`sudachi-ja-*` の各ファイルは [SudachiDict](https://github.com/WorksApplications/SudachiDict) の派生物です。
  SudachiDict は Apache License 2.0、Copyright (c) 2017-2023 Works Applications Co., Ltd. です。
    - SudachiDict には UniDic と NEologd の一部が含まれています。それぞれの表示は `NOTICE` に収録しています。
    - `NOTICE` に収録した SudachiDict の LEGAL（v20261015）には、配布物のすべてのファイルが Apache License 2.0 の対象であること、core_lex.csv と notcore_lex.csv に NEologd の一部が含まれることが記載されています。
    - Apache License 2.0 第 4 条に従い、配布物には `LICENSE` と `NOTICE` を同梱しています。
- **Wikidata 固有名詞辞書**：Wikidata（https://www.wikidata.org/） のデータを利用しています（CC0 1.0）。出典は `NOTICE` に記載しています。
- **Mozc OSS 辞書**（BSD-3-Clause ほか、google/mozc に記載のライセンス）：
  ビルド時の除外フィルタとして使うだけで、再配布はしていません。
