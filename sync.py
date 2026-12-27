"""Build a public MMRL feed from the ShizuSU-Modules catalog, without downloading binaries."""

import json
import math
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import urlopen

UPSTREAM = "https://qianyumeng0228.github.io/ShizuSU-Modules/json/modules.json"
SOURCE = "https://github.com/qianyumeng0228/ShizuSU-Modules"
PROJECT = "https://github.com/hasu6969/shizusu-mmrl-index"
OUTPUT = Path(__file__).parent / "json" / "modules.json"
ZH_OUTPUT = OUTPUT.parents[1] / "zh" / "json" / "modules.json"
LIMIT = 16 * 1024 * 1024
CHINESE = "中文简介"
CATEGORIES = {
    "Performance": "性能", "Utility": "工具", "Privacy": "隐私",
    "AdBlock": "广告过滤", "MetaModule": "元模块", "Zygisk": "Zygisk",
}


def chinese(text):
    # Language hint, not a translation. Skip obvious Japanese descriptions.
    return bool(re.search(r"[\u4e00-\u9fff]", text) and not re.search(r"[\u3040-\u30ff]", text))


def integer(value):
    if type(value) is not int or not 0 <= value <= 2**31 - 1:
        raise ValueError("Invalid Int value for MMRL")
    return value


def timestamp(value):
    if type(value) not in (int, float) or not math.isfinite(value) or not 0 < value < 1e11:
        raise ValueError("Invalid timestamp")
    return value


def version_entry(item, source):
    link = item["zipUrl"]
    if not link.lower().endswith(".zip"):
        return None
    url = urlsplit(link)
    if (url.scheme != "https" or url.netloc != "github.com" or url.query or url.fragment
            or re.search(r"[\x00-\x20\\]", link)
            or ".." in unquote(url.path).split("/")):
        raise ValueError("Unexpected download URL")
    # Some upstream entries link to a ZIP in the public catalog itself.
    if link.startswith(SOURCE + "/raw/main/private/"):
        if source and source != SOURCE:
            raise ValueError("Unexpected source for upstream asset")
    elif (not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", source, re.ASCII)
          or not link.lower().startswith(source.lower() + "/releases/download/")):
        raise ValueError("Release and source repositories differ")
    if not isinstance(item["version"], str) or not item["version"].strip():
        raise ValueError("Missing version")
    return {
        "timestamp": timestamp(item["timestamp"]),
        "version": item["version"],
        "versionCode": integer(item["versionCode"]),
        "zipUrl": link,
        "size": integer(item.get("size") or 0),
    }


def convert(module):
    track = module["track"]
    if not track.get("enable", True):
        return None
    source = track.get("source") or ""
    versions = [v for record in module["versions"] if (v := version_entry(record, source))]
    if not versions:
        return None
    latest = max(versions, key=lambda v: (v["versionCode"], v["timestamp"]))
    if not re.fullmatch(r"[\w+.@-]{1,160}", module["id"], re.ASCII):
        raise ValueError("Invalid module id")
    if not all(isinstance(module[k], str) and module[k].strip() for k in ("name", "author")):
        raise ValueError("Invalid title or author")
    description = module.get("description") or ""
    categories = [CATEGORIES.get(track.get("category"), "其他")]
    if chinese(description):
        categories.insert(0, CHINESE)
    # Only carry documented metadata. Do not copy upstream trust assertions.
    result = {
        "id": module["id"], "name": module["name"], "author": module["author"],
        "version": latest["version"], "versionCode": latest["versionCode"],
        "description": description, "categories": categories,
        "track": {"type": "ONLINE_ZIP", "source": source or SOURCE},
        "versions": versions, "stars": integer(module.get("stars") or 0),
    }
    if track.get("license"):
        result["license"] = track["license"]
    if track.get("note"):
        result["note"] = {"message": track["note"]}
    if track.get("arch"):
        result["arch"] = track["arch"]
    if source:
        result["homepage"] = source
    return result


def build(catalog):
    if catalog["id"] != "shizusu-modules" or catalog["metadata"]["version"] != 1:
        raise ValueError("Unexpected upstream schema")
    modules = [m for row in catalog["modules"] if (m := convert(row))]
    if not modules or len({m["id"].casefold() for m in modules}) != len(modules):
        raise ValueError("Empty feed or duplicate ids")
    modules.sort(key=lambda m: (CHINESE not in m["categories"], m["id"].casefold()))
    n = sum(CHINESE in m["categories"] for m in modules)
    return {
        "id": "shizusu-mmrl-index",
        "name": "ShizuSU 中文模块仓库",
        "description": f"含 {n} 条中文简介，可按分类筛选。数据来源 ShizuSU-Modules。"
                       "中英文混合，刷入前请核对机型和框架。",
        "website": PROJECT,
        "support": PROJECT + "/issues",
        "metadata": {"version": 1, "timestamp": timestamp(catalog["metadata"]["timestamp"])},
        "modules": modules,
    }


def chinese_feed(feed):
    rows = [m for m in feed["modules"] if CHINESE in m["categories"]]
    return {
        **feed,
        "id": "shizusu-mmrl-zh",
        "name": "ShizuSU 中文专区",
        "description": f"只显示带中文简介的 {len(rows)} 条记录，已收录在完整仓库中。"
                       "数据来源 ShizuSU-Modules。请核对机型与框架要求。",
        "modules": rows,
    }


def write_index(path, feed):
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        if (len(feed["modules"]) < 0.8 * len(old["modules"])
                or feed["metadata"]["timestamp"] < old["metadata"]["timestamp"]):
            raise ValueError("Significant shrinkage or older feed, keeping existing index")
    data = json.dumps(feed, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(data, encoding="utf-8", newline="\n")
    tmp.replace(path)


def main():
    with urlopen(UPSTREAM, timeout=45) as response:
        if response.url != UPSTREAM:
            raise ValueError("Unexpected upstream redirect")
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Catalog too large")
    catalog = json.loads(raw)
    feed = build(catalog)
    count = len(feed["modules"])
    subset = chinese_feed(feed)
    if count < 100 or not subset["modules"]:
        raise ValueError("Upstream appears incomplete")
    write_index(OUTPUT, feed)
    write_index(ZH_OUTPUT, subset)
    print(f"{len(catalog['modules'])} -> {count}. {feed['description']}")


if __name__ == "__main__":
    main()
