"""Download the pinned SudachiDict / Mozc OSS inputs into input/ and verify their SHA-256."""
import hashlib
import os
import sys
import urllib.request
import zipfile

SUDACHI = "https://sudachi.s3-ap-northeast-1.amazonaws.com/sudachidict-raw/v1/20261015/"
MOZC = "https://raw.githubusercontent.com/google/mozc/2b9916deb8204f121a91e6ddad7bf88f0567d706/src/data/dictionary_oss/"
# Wikidata snapshots made by tools/fetch_wikidata.py, published as release assets of this repository.
WIKIDATA = "https://github.com/c-ardinal/gboard-extended-dictionary/releases/download/"
INPUTS = [
    (SUDACHI + "small_lex.zip", "small_lex.zip", "981b78cdc532ce058b34c76cd9acd3c9a6c771cc0ce528d7de92424b21172125"),
    (SUDACHI + "core_lex.zip", "core_lex.zip", "e9ac06222f0ce401a0fef9b129e61e93d59e3ff395a1b037f498962ee5b8ad8b"),
    (SUDACHI + "notcore_lex.zip", "notcore_lex.zip", "16072d75abe6a048947aacbcecfe1ab65a200965a9f1ddb7ceab366348fa21f2"),
    (WIKIDATA + "wikidata-20261209/wikidata-p1814-ja-20261209.tsv", "wikidata-p1814-ja-20261209.tsv",
     "c957571f0777f64cf8f2584baa550ed9f8e5fc43ad0977390d6b5088603ede9c"),
] + [
    (MOZC + f"dictionary0{i}.txt", f"mozc/dictionary0{i}.txt", sha) for i, sha in enumerate((
        "039b20a4b438ab7093b5ac4cef156dac0b14b1a9085eaa8e2f1fb22be7c25e69",
        "520eff6061e4c5e353c9be3e5c1a15045073cf9f0a923dddac49a9ad326c1271",
        "179724de6225d211ccaff4b9cffc77bb3c0efdb741b8048d732cc21f5732c2f1",
        "ce17e3b0bcc99e93f62bfffce2a90b949cbddd1888ae39f8eed5ce1e39db8886",
        "344ffdeb3e47da57bd61f205d44c7e603a3133c650efbe6fb2ebf1ba1d2cb85e",
        "9b19fc5846dd7cb99ce8c042b4323221c612fe7a4ad74dae76d8709b3f3a188f",
        "81fdbd1c2c43be71c9fb29008be4816f2b67077a19c3ce9360c6f7a9b0de983b",
        "22313f1e26bf6c79ae01e1097f64a610014025e3ae3de3ff9f0687084ec7f835",
        "65bb3f78f21dbe07597dbf484cdbf36a3d8a287c7eb02e32bdbb0523679d21bb",
        "4de999526072040953294b2b326db4a0064a2e896213246f6eb0969caf7cf5ce",
    ))
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(dest="input"):
    for url, name, expected in INPUTS:
        path = os.path.join(dest, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if not (os.path.exists(path) and sha256(path) == expected):
            print(f"fetch {url}")
            urllib.request.urlretrieve(url, path)
        if sha256(path) != expected:
            sys.exit(f"sha256 mismatch: {path}")
        if name.endswith(".zip"):
            member = name[:-4] + ".csv"
            with zipfile.ZipFile(path) as zf, open(os.path.join(dest, member), "wb") as out:
                out.write(zf.read(member))  # only the known member; never extract archive paths
    print("inputs ok")


if __name__ == "__main__":
    main(*sys.argv[1:])
