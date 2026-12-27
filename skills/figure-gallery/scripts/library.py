"""Read-only example packs with an optional, separate project library."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
import zipfile
from contextlib import closing, contextmanager
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
PACKS = {"": "精选", "statistics": "统计比较", "trends": "趋势验证", "spatial": "地图空间",
         "graphs": "网络流程", "mechanisms": "机理示意", "decisions": "优化决策",
         "layouts": "组合排版", "studies": "期刊重绘"}
AXES = ["整体风格", "配色", "排版布局", "字体", "线条细节", "插画元素"]
ASSETS = {"image": {".svg", ".png", ".jpg", ".jpeg", ".webp"},
          "source": {".py", ".r", ".m", ".jl", ".js", ".cjs", ".ipynb", ".tex", ".svg", ".dot", ".drawio"},
          "data": {".csv", ".tsv", ".json"}}
MAX_BYTES = 16 * 1024 * 1024
TOPICS = [
    ("预测 预报 未来 走势 forecast", "预测 时间序列 forecast"),
    ("不确定 误差棒 置信 区间 波动 uncertainty interval", "区间 置信 误差棒 预测带 森林图 箱线"),
    ("方案 情景 比较 差值 差异 compare", "比较 差异 差值 方案 配对"),
    ("关联 相关 关系 散点 regression", "散点 回归 相关 矩阵"),
    ("路径 流程 框架 步骤 workflow", "步骤 流程 框架 分支"),
    ("地图 地区 空间 地理 map", "地图 分区 地理 空间"),
    ("权重 翻转 首选 敏感 sensitivity", "敏感 权重 翻转 龙卷风"),
    ("分布 离群 偏态 distribution", "分布 箱线 直方 密度 分位"),
    ("网络 network 流向 flow", "网络 桑基 流向 弦图"),
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def clean(value, limit=240):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit, f"请输入 1–{limit} 个字符")
    return value.strip()


@lru_cache(maxsize=1)
def bundled():
    items = {}
    for pack in PACKS:
        folder = ROOT / "examples" / pack
        catalog = folder / "catalog.json"
        for item in json.loads(catalog.read_text(encoding="utf-8")):
            key = item["id"]
            require(key not in items and re.fullmatch(r"[A-Za-z0-9-]+", key), "重复或无效的示例编号")
            items[key] = dict(item, pack=pack or "core")
    return items


def filename(item, slot):
    require(slot in ASSETS and slot in item, "没有这个附件")
    return Path(item[slot]).name


def example_path(item, slot):
    filename(item, slot)
    folder = ROOT / "examples" / ("" if item["pack"] == "core" else item["pack"])
    path = (folder / item[slot]).resolve()
    require(path.is_relative_to(folder.resolve()) and path.is_file(), "找不到示例附件")
    return path


def score(item, query, related):
    key = item["id"].lower()
    name = item["title"].lower()
    if query in (key, name):
        return 1000
    title = name + " " + item["kind"].lower()
    fields = " ".join([title, *item["tags"]]).lower()
    words = re.findall(r"[a-z0-9-]+|[\u4e00-\u9fff]+", query)
    terms = {w for word in words for w in (
        [word] if word.isascii() or len(word) < 3 else [word[i:i+2] for i in range(len(word)-1)])}
    value = 25 * (query in fields) + 10 * (query in title)
    value += sum(4 if t in title else 2 for t in terms if t in fields)
    value += sum(3 for group in related if any(word in fields for word in group))
    return value


class Library:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.db = self.folder / "gallery.sqlite3"

    @contextmanager
    def connect(self, write=False):
        if not write and not self.db.exists():
            yield None
            return
        if write:
            self.folder.mkdir(exist_ok=True, parents=True)
            ignore = self.folder / ".gitignore"
            if not ignore.exists():
                ignore.write_text("*\n", encoding="utf-8")
        with closing(sqlite3.connect(self.db, timeout=10)) as db, db:
            if write:
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE IF NOT EXISTS records (key TEXT PRIMARY KEY, meta TEXT NOT NULL)")
                db.execute("CREATE TABLE IF NOT EXISTS assets (id TEXT PRIMARY KEY, image BLOB, source BLOB, data BLOB)")
            yield db

    def view(self, db):
        items = dict(bundled())
        prefs, picks = {}, {}
        # A rejected first change rolls back schema creation but can leave an empty file.
        if db is not None and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='records'").fetchone():
            for key, text in db.execute("SELECT key, meta FROM records ORDER BY rowid DESC"):
                value = json.loads(text)
                if key == "selection":
                    picks = value
                elif key.startswith("pref:"):
                    prefs[key[5:]] = value
                else:
                    items[key] = value
        return items, prefs, picks

    @staticmethod
    def save(db, key, value):
        db.execute("INSERT OR REPLACE INTO records VALUES(?,?)",
                   (key, json.dumps(value, ensure_ascii=False)))

    def browse(self, query="", group="all", grade="", series="", favorites=None):
        with self.connect() as db:
            items, prefs, picks = self.view(db)
        query = query.lower().strip()[:180]
        exact = re.fullmatch(r"(?:[ns]\d+|user-[a-f0-9]+)", query)
        related = [terms.split() for keys, terms in TOPICS if any(w in query for w in keys.split())]
        ranked = []
        for key, item in items.items():
            if exact and query != key.lower():
                continue
            if grade and item.get("grade") != grade or series and item.get("series") != series:
                continue
            if favorites is not None and key not in favorites:
                continue
            if group == "works" and not item.get("work") or group == "featured" and not item.get("featured"):
                continue
            if group not in ("all", "works", "featured") and item["pack"] != group:
                continue
            match = score(item, query, related) if query else 1
            if not match:
                continue
            axes = prefs.get(key, {}).get("axes", {})
            bonus = sum(1 if x["value"] == "喜欢" else -1 for x in axes.values())
            if "review-" + key in prefs:
                bonus -= 1
            ranked.append((match + max(-4, min(4, bonus * 2)), item))
        if group in ("mine", "works", "featured") or series:
            ranked.sort(key=lambda x: -x[1]["order"])
        if not query and group == "all" and not series:
            # Keep the starter set together, then show multiple families on each page.
            counts = {}
            def position(pair):
                rank, item = pair
                pack = item["pack"]
                counts[pack] = counts.get(pack, 0) + 1
                return -rank, 0 if pack == "core" else counts[pack]
            ranked.sort(key=position)
        else:
            ranked.sort(key=lambda x: -x[0])
        # Keep exact versions separate when comparing drafts. Keep all sources for merged files.
        groups, hits = {}, []
        for value, row in ranked:
            digest = row.get("digest")
            if digest and group == "all" and not series:
                if digest in groups:
                    groups[digest].setdefault("duplicates", []).append(row["id"])
                    continue
                row = dict(row)
                groups[digest] = row
            hits.append((value, row))
        if query and not series:
            for start in range(0, min(len(hits), 36), 4):
                kinds = set()
                for i in range(start, min(start + 4, len(hits))):
                    for j in range(i, min(start + 14, len(hits))):
                        if hits[j][0] < hits[i][0] - 5:
                            break
                        if hits[j][1]["kind"] not in kinds:
                            hits.insert(i, hits.pop(j))
                            break
                    kinds.add(hits[i][1]["kind"])
        return dict(items=[row for _, row in hits], total=len(hits), axes=AXES, picks=picks,
                    preferences=prefs, packs={k or "core": v for k, v in PACKS.items()})

    def asset(self, key, slot):
        with self.connect() as db:
            items, _, _ = self.view(db)
            item = items.get(key)
            require(item, "找不到这张图")
            name = filename(item, slot)
            if item["pack"] == "mine":
                content = db.execute(f"SELECT {slot} FROM assets WHERE id=?", (key,)).fetchone()[0]
            else:
                content = example_path(item, slot).read_bytes()
            return name, content

    def add(self, meta, files):
        title, kind = clean(meta["title"], 100), clean(meta.get("kind") or "其他", 40)
        require("image" in files and set(files) <= set(ASSETS), "请选择预览图")
        names, payload = {}, {}
        for slot, (name, content) in files.items():
            suffix = Path(name).suffix.lower()
            require(suffix in ASSETS[slot] and content, "不支持的附件或文件为空")
            names[slot] = slot + suffix
            payload[slot] = content
        require(sum(map(len, payload.values())) <= MAX_BYTES, "附件合计不得超过 16 MiB")
        key = "user-" + uuid4().hex[:16]
        with self.connect(True) as db:
            count = db.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
            item = dict(id=key, pack="mine", title=title, kind=kind, **names, order=count + 1,
                        tags=meta.get("tags", "").replace("，", " ").replace(",", " ").split()[:16],
                        description=meta.get("description", "").strip()[:360],
                        series=meta.get("series", "").strip()[:80],
                        digest=hashlib.sha256(payload["image"]).hexdigest())
            self.save(db, key, item)
            db.execute("INSERT INTO assets VALUES(?,?,?,?)", (key, payload["image"], payload.get("source"), payload.get("data")))
        return item

    def change(self, action, body):
        require(body.get("confirm") is True, "请明确确认本次操作")
        with self.connect(True) as db:
            items, prefs, _ = self.view(db)
            key = body["id"]
            row = items.get(key)
            if action in ("prefer", "forget"):
                old = prefs.get(key, {})
                require(old.get("version") == body.get("version"), "偏好已更新，请重新打开后修改")
                if action == "forget":
                    require(old, "记录不存在")
                    db.execute("DELETE FROM records WHERE key=?", ("pref:" + key,))
                    return
                axes = body["axes"]
                require(row and axes and set(axes) <= set(AXES), "请标记至少一个维度")
                choices = {}
                for axis, chosen in axes.items():
                    require(chosen["value"] in ("喜欢", "避开"), "无效偏好")
                    choices[axis] = dict(value=chosen["value"], note=chosen.get("note", "").strip()[:240])
                self.save(db, "pref:" + key, dict(title=row["title"], kind=row["kind"],
                          axes=choices, version=uuid4().hex))
                return
            require(row and row["pack"] == "mine", "仅能操作已导入的稿件")
            if action == "review":
                require(not row.get("work") and not row.get("feedback"), "请选择未退回的试稿")
                axis, reason = body["axis"], clean(body["reason"])
                require(axis in AXES, "请选择修改维度")
                row["feedback"] = dict(axis=axis, reason=reason)
                if body.get("remember") is True:
                    self.save(db, "pref:review-" + key, dict(title=row["title"], kind=row["kind"],
                              axes={axis: dict(value="退回意见", note=reason)}, version=uuid4().hex))
            elif action == "publish":
                require(not row.get("feedback") and not row.get("work"), "请收录尚未退回的新稿")
                row.update(work=True, featured=body.get("featured") is True)
            elif action == "feature":
                require(row.get("work") and type(body["featured"]) is bool, "请先确认收录作品")
                row["featured"] = body["featured"]
            else:
                raise ValueError("未知操作")
            self.save(db, key, row)

    def brief(self, picks=None, save=False):
        with self.connect(save) as db:
            items, prefs, last = self.view(db)
            if picks is None:
                picks = last
            require(isinstance(picks, dict) and 1 <= len(picks) <= 4, "请选择一至四张参考图")
            seen, refs, notes = set(), [], []
            for key, axes in picks.items():
                require(key in items and isinstance(axes, list) and axes and set(axes) <= set(AXES),
                        "图号或借鉴维度不正确")
                require(not seen.intersection(axes) and len(axes) == len(set(axes)), "每个维度只能指定一张图")
                seen.update(axes)
                item = items[key]
                ref = {k: item[k] for k in ("id", "title", "kind", "function", "grade", "reference", "description") if k in item}
                ref.update(parts=axes, files={slot: filename(item, slot) for slot in ASSETS if slot in item})
                if item["pack"] != "mine":
                    ref["example"] = example_path(item, "source").parent.relative_to(ROOT).as_posix()
                    if "grade" in item:
                        ref.update(dependencies=["numpy", "matplotlib>=3.10"],
                                   prepare=f"python {key}.py --write-example demo.json",
                                   command=f"python {key}.py --data demo.json --out output --format svg pdf png")
                    else:
                        ref.update(dependencies=[], command=f"python draw.py --only {key} --out output")
                if item.get("series"):
                    notes.extend(dict(title=r["title"], **r["feedback"]) for r in items.values()
                                 if r.get("series") == item["series"] and r.get("feedback"))
                elif item.get("feedback"):
                    notes.append(dict(title=item["title"], **item["feedback"]))
                refs.append(ref)
            if save:
                self.save(db, "selection", picks)
            related = [dict(prefs[k], id=k) for k in picks if k in prefs]
            related.extend(dict(v, id=k) for k, v in prefs.items()
                           if k not in picks and any(r["kind"] == v["kind"] for r in refs))
            return dict(references=refs, team_preferences=related[:12],
                        revision_notes=list({(r["title"], r["axis"], r["reason"]): r for r in notes}.values())[:12],
                        rule="仅借用选定维度。示例为模拟数据，用本题数据重新绘制。当前任务的明确要求优先。")

    def files(self, brief):
        for ref in brief["references"]:
            for slot, name in ref["files"].items():
                _, content = self.asset(ref["id"], slot)
                if slot == "data" and name.endswith((".csv", ".tsv")):
                    header = content.decode("utf-8-sig", "replace").splitlines()[:1]
                    ref["columns"] = next(csv.reader(header, delimiter="\t" if name.endswith(".tsv") else ","), [])
                yield ref["id"] + "/" + name, content
        yield "brief.json", (json.dumps(brief, ensure_ascii=False, indent=2) + "\n").encode()

    def archive(self, picks):
        output = BytesIO()
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, content in self.files(self.brief(picks)):
                archive.writestr(name, content)
        return output.getvalue()

    def export(self, picks, out):
        brief = self.brief(picks)
        out.mkdir(parents=True, exist_ok=False)
        for name, content in self.files(brief):
            path = out / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)
        return brief
