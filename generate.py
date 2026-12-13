"""生成马来西亚假期资料 dist/MY.json（喵喵笔记本的日历读这个文件）。

公共假期来自 vacanza/holidays 库，再按 data/manual.json 加上 / 去掉你自己的更正，
学校假期全部来自 data/manual.json。中文名查 data/names_zh.json。

用法：python generate.py            生成 dist/MY.json
      python generate.py --check    另外检查有没有没翻译的名字（有就返回 1）
"""

import datetime as dt
import json
import re
import sys
from pathlib import Path

import holidays

ROOT = Path(__file__).parent
STATES = {  # 库的州代码 → 喵喵笔记本用的代码和中文名
    "01": ("JHR", "柔佛"), "02": ("KDH", "吉打"), "03": ("KTN", "吉兰丹"), "04": ("MLK", "马六甲"),
    "05": ("NSN", "森美兰"), "06": ("PHG", "彭亨"), "07": ("PNG", "槟城"), "08": ("PRK", "霹雳"),
    "09": ("PLS", "玻璃市"), "10": ("SGR", "雪兰莪"), "11": ("TRG", "登嘉楼"), "12": ("SBH", "沙巴"),
    "13": ("SWK", "砂拉越"), "14": ("KUL", "吉隆坡"), "15": ("LBN", "纳闽"), "16": ("PJY", "布城"),
}
ALL = sorted(code for code, _ in STATES.values())
SUFFIX = re.compile(r" \((observed|estimated|observed, estimated)\)$")


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def translate(en, names, missing):
    """库的英文名 → (中文名, 是不是预估)。补假、预估加在后面。"""
    m = SUFFIX.search(en)
    base, kind = (en[: m.start()], m.group(1)) if m else (en, "")
    zh = names.get(base)
    if zh is None:
        missing.add(base)
        zh = base
    if "observed" in kind:
        zh += "补假"
    estimated = "estimated" in kind
    if estimated:
        zh += "（预估）"
    return zh, estimated


def malay_names(years):
    """英文名 → 马来文名。一天有好几个假期时两种语言的顺序可能不一样，只取一天一个的。"""
    out = {}
    for y in years:
        for sub in STATES:
            en = holidays.country_holidays("MY", subdiv=sub, years=y, language="en_US")
            ms = holidays.country_holidays("MY", subdiv=sub, years=y, language="ms_MY")
            for day, name in en.items():
                if "; " not in name and day in ms:
                    out.setdefault(name, ms[day])
    return out


def build(today):
    years = list(range(today.year - 1, today.year + 3))
    names, manual = load("names_zh.json"), load("manual.json")
    malay = malay_names(years)
    missing = set()

    # (日期, 中文名) → 适用的州
    found = {}
    for y in years:
        for sub, (code, _) in STATES.items():
            for day, joined in holidays.country_holidays("MY", subdiv=sub, years=y, language="en_US").items():
                for en in joined.split("; "):
                    zh, est = translate(en, names, missing)
                    key = (day.isoformat(), zh)
                    item = found.setdefault(key, {"local": malay.get(en, en), "estimated": est, "states": set()})
                    item["states"].add(code)

    for r in manual.get("remove", []):
        for key in [k for k in found if k[0] == r["date"] and (not r.get("name") or k[1] == r["name"])]:
            states = set(r.get("states") or ALL)
            found[key]["states"] -= states
            if not found[key]["states"]:
                del found[key]
    for a in manual.get("add", []):
        item = found.setdefault((a["date"], a["name"]), {"local": a.get("local", ""), "estimated": False, "states": set()})
        item["states"] |= set(a.get("states") or ALL)
        if a.get("local"):
            item["local"] = a["local"]

    public = [
        {
            "date": day,
            "name": zh,
            "local": item["local"],
            "states": "*" if sorted(item["states"]) == ALL else sorted(item["states"]),
            **({"estimated": True} if item["estimated"] else {}),
        }
        for (day, zh), item in sorted(found.items())
        if int(day[:4]) in years
    ]
    school = [
        {"start": s["start"], "end": s["end"], "name": s["name"], "local": s.get("local", ""), "group": g}
        for y, groups in sorted(manual.get("school", {}).items())
        for g, items in sorted(groups.items())
        for s in items
    ]
    data = {
        "country": "MY",
        "name": "马来西亚",
        "version": 1,
        "years": years,
        "states": {code: zh for code, zh in STATES.values()},
        "schoolGroupA": manual.get("schoolGroupA", []),
        "public": public,
        "school": school,
        "source": f"vacanza/holidays {holidays.__version__} + data/manual.json",
    }
    return data, missing


def main():
    data, missing = build(dt.date.today())
    out = ROOT / "dist" / "MY.json"
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
    # 内容没变就不改文件（也不改生成日期），免得每个月白白多一个提交
    if old is None or {k: v for k, v in old.items() if k != "generated"} != data:
        data["generated"] = dt.date.today().isoformat()
        out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"更新了 {out.name}：{len(data['public'])} 个公共假期，{len(data['school'])} 段学校假期")
    else:
        print("内容没变")
    if missing:
        print("这些假期名还没有中文，请加到 data/names_zh.json：")
        for m in sorted(missing):
            print("  -", m)
        if "--check" in sys.argv:
            sys.exit(1)


if __name__ == "__main__":
    main()
