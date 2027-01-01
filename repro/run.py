"""按图号运行一个独立图例。只读取本地输入，不下载附件。"""
import argparse
import csv
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent


def read_index():
    with (BASE / 'catalog.csv').open(encoding='utf-8-sig', newline='') as f:
        return {r['id']: r for r in csv.DictReader(f)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('id', type=str.upper, help='图号，如 N31、S59、M07945')
    p.add_argument('--out', type=Path, default=Path('figures'), help='输出目录，另按图号分组')
    p.add_argument('--panel', help='单独导出期刊一级面板，如 a')
    p.add_argument('--format', nargs='+', choices=['svg','pdf','png'], default=['svg','pdf','png'])
    p.add_argument('--dpi', type=int, default=300)
    source = p.add_mutually_exclusive_group()
    source.add_argument('--data', type=Path, help='直接使用已准备好的绘图 JSON')
    source.add_argument('--root', type=Path, help='美赛附件或自备读数所在目录')
    p.add_argument('--save-input', type=Path, help='另存新输入后绘图，目标文件不能已存在')
    args = p.parse_args()
    item = read_index().get(args.id)
    if not item:
        p.error('图号未找到，请查看 INDEX.md')
    mcm = args.id.startswith('M')
    if args.panel and mcm:
        p.error('--panel 仅适用于期刊图')
    if args.data and not args.data.is_file():
        p.error('未找到指定的输入文件')
    if args.data and args.save_input:
        p.error('已有输入时无需 --save-input')
    if args.root and (not mcm or not item['input']):
        p.error('此图无需提供 --root')
    if args.save_input and args.save_input.exists():
        p.error('为保留已有输入，请指定新的 --save-input 文件名')
    if not 48 <= args.dpi <= 1200:
        p.error('dpi 的范围是 48 到 1200')
    folder = BASE / 'files' / args.id
    plot = [sys.executable, '-B', str(folder / item['script'])]
    with tempfile.TemporaryDirectory(prefix='figure-') as tmp:
        data = args.data or args.save_input or Path(tmp) / 'data.json'
        if not args.data:
            if args.save_input:
                args.save_input.parent.mkdir(parents=True, exist_ok=True)
            if mcm:
                if item['input'] and (not args.root or not (args.root / item['input']).is_file()):
                    p.error(f"请将 {item['input']} 放入同一目录并传入 --root 目录名，或用 --data 指定绘图 JSON")
                subprocess.run([sys.executable, '-B', str(folder/'prepare.py'),
                                '--root', str(args.root or '.'), '--out', str(data)], check=True)
            else:
                subprocess.run(plot + ['--write-example', str(data)], check=True)
        cmd = plot + ['--data', str(data), '--out', str(args.out / args.id),
                      '--dpi', str(args.dpi), '--format', *args.format]
        if args.panel:
            cmd += ['--panel', args.panel]
        subprocess.run(cmd, check=True)


if __name__ == '__main__':
    main()
