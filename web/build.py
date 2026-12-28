"""Build the static website and individual ZIPs using only the public repository."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
REPOSITORY = 'https://github.com/Viyao691/figure-gallery-skill'
REVISION = '42abcef050de555bbd617f3a5e614d385b3d88b0'
TEMPLATES = {'core', 'trends', 'statistics', 'spatial', 'graphs', 'decisions', 'mechanisms', 'layouts'}


def folder(pack):
    return 'skills/figure-gallery/examples/' + ('' if pack == 'core' else pack + '/')


def readme(row):
    key = row["id"]
    lines = [
        f"绘图例馆 · {key} · {row['title']}", row["description"], "",
        "解压后进入本文件所在目录，使用 Python 3.10 或更新版本运行。",
        f"绘制函数 {row['function']}", "",
    ]
    if row["pack"] == "studies":
        lines += ["python -m pip install -r requirements.txt",
                  f"python {key}.py --write-example demo.json",
                  f"python {key}.py --data demo.json --out output --format svg pdf png", "",
                  "数据生成命令只需运行一次。保留 _demo 标记，全部换成真实数据后再设为 false。",
                  "图例是独立重绘，示例数据不能用于推断原论文结果。",
                  "参考文献 " + row["reference"]]
        if "upstream" in row:
            lines.append("作者资料 " + row["upstream"])
    else:
        lines += [f"python draw.py --only {key} --out output", "",
                  f"只使用标准库。修改 data.json 中的 {key}，再次运行上面的命令。",
                  "示例为模拟数据。请核对坐标范围、样本量与单位。"]
    origin = ("本包所附独立重绘脚本 " + row["filename"] if row["pack"] == "studies" else
              "源码 " + REPOSITORY + "/blob/" + REVISION + "/" + folder(row["pack"]) + row["filename"])
    lines += ["", origin, "许可和来源见 LICENSE.txt 与 NOTICE.txt。", ""]
    return "\n".join(lines).encode("utf-8")


def archive(files):
    """Write a stable inventory without file owner, local timestamps or absolute paths."""
    buf = BytesIO()
    with ZipFile(buf, 'w') as output:
        for name, data in files.items():
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.compress_type = ZIP_STORED if name.endswith(('.png', '.zip')) else ZIP_DEFLATED
            output.writestr(entry, data)
    return buf.getvalue()


def read_asset(name):
    path = ROOT / name
    if not path.is_file() or path.resolve() != path:
        raise ValueError(f'Missing or linked file: {name}')
    return path.read_bytes()


def make_site():
    files = {n: read_asset('deploy/' + n) for n in ('README.md', 'configure.py', 'nginx.conf.in')}
    for n in ('gallery.js', 'index.html', 'mark.svg', 'style.css', 'LICENSE.txt', 'NOTICE.txt'):
        files['www/' + n] = read_asset('ui/' + n)
    license_text = files['www/LICENSE.txt']
    notice = read_asset('src/NOTICE.txt')
    requirements = read_asset('src/studies/requirements.txt')
    rows = json.loads(read_asset('catalog.json'))
    known = set()
    for row in rows:
        key, pack = row['id'], row['pack']
        if key.lower() in known or not re.fullmatch(r'[A-Za-z0-9-]+', key):
            raise ValueError('Duplicate or invalid catalogue ID: ' + key)
        known.add(key.lower())
        if pack == 'mcm':
            if not re.fullmatch(r'M[0-9]{5}', key):
                raise ValueError(key)
            if 'zip' not in row:
                continue
            folder_name = 'src/mcm/' + key
            program = read_asset(folder_name + '/draw.py')
            data = read_asset(folder_name + '/data.json')
            picture = read_asset(f'img/{key}.svg')
            note = (f"{key}  {row['title']}\n{row['year']} 年美赛 · {row['fig']} · 来源第 {row['page']} 页\n"
                    "使用合成数据独立演示画法。原论文图像、比赛数据及论文作者程序均未收录。\n"
                    "安装 Python 3.10 或更新版本，解压后进入此目录运行 python draw.py 生成 preview.svg。\n"
                    "编辑 data.json 数据再运行。数值仅供演示。自编脚本按 MIT 许可发布。\n")
            download = {'draw.py': program, 'data.json': data, 'preview.svg': picture,
                        'LICENSE.txt': license_text, 'README.txt': note.encode()}
            paths = dict(image=f'img/{key}.svg', source=f'src/mcm/{key}.py.txt', data=f'src/mcm/{key}.json')
        elif pack in TEMPLATES or pack == 'studies':
            study = pack == 'studies'
            script = key + '.py' if study else 'draw.py'
            image = key + ('.png' if study else '.svg')
            paths = dict(image='img/' + image, source=f'src/{pack}/{script}.txt')
            program = read_asset(f'src/{pack}/{script}')
            picture = read_asset(paths['image'])
            download = {'LICENSE.txt': license_text, 'NOTICE.txt': notice, 'README.txt': readme(row),
                        image: picture, script: program}
            if study:
                download['requirements.txt'] = requirements
            else:
                paths['data'] = f'src/{pack}/data.json'
                data = read_asset(paths['data'])
                download['data.json'] = data
        else:
            raise ValueError('Unknown pack: ' + pack)
        paths['zip'] = f'downloads/{key}.zip'
        if any(row.get(field) != path for field, path in paths.items()):
            raise ValueError('Unexpected paths for ' + key)
        files['www/' + paths['image']] = picture
        files['www/' + paths['source']] = program
        if 'data' in paths:
            files['www/' + paths['data']] = data
        files['www/' + paths['zip']] = archive(download)
    if any(row.get('method') and row['method'].lower() not in known for row in rows):
        raise ValueError('Unknown template reference')
    payload = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
    files['www/catalog.js'] = ('globalThis.GALLERY = ' + payload + ';\n').encode()
    return files


def build(destination):
    dest = destination.resolve()
    bundle = dest.with_name(dest.name + '.zip')
    if destination.is_symlink() or dest.exists() or bundle.exists() or bundle.is_symlink():
        raise FileExistsError('Choose a new path for the output directory and ZIP')
    files = make_site()
    dest.mkdir(parents=True)
    for name, data in files.items():
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    with bundle.open('xb') as f:
        f.write(archive(files))
    print(f"{sum(n.startswith('www/downloads/') for n in files)} downloads. Open {dest/'www/index.html'}")
    print(f"ZIP: {bundle}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=Path('output/figure-gallery-web-v3'))
    build(parser.parse_args().out)
