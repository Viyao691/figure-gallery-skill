"""Prepare an Nginx virtual host for a standalone static deployment. No service changes."""
import argparse
from html import escape
from pathlib import Path, PurePosixPath
import re

BASE = Path(__file__).resolve().parent
ICP_MARK = '<!-- ICP_LINK -->'


def domain_name(value):
    value = value.lower()
    host_label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if len(value) > 253 or not re.fullmatch(r"(?:" + host_label + r"\.)+[a-z][a-z0-9-]{1,62}", value):
        raise ValueError("请提供网站域名，不带协议、路径或端口。")
    return value


def clean_path(value):
    # Accept only simple absolute Linux paths, with no Nginx variables or quoting.
    if not re.fullmatch(r"/[A-Za-z0-9_./-]+", value) or any(v in ("", ".", "..") for v in value.split("/")[1:]):
        raise ValueError("站点和证书路径应是 Linux 绝对路径，使用英文字母、数字、点、短横线或下划线。")
    return value


def configuration(template, domain, web, cert, key):
    values = {"@DOMAIN@": domain_name(domain), "@WWW@": clean_path(web),
              "@CERT@": clean_path(cert), "@KEY@": clean_path(key)}
    if cert == key:
        raise ValueError("证书链和私钥须使用不同文件。")
    for path in (cert, key):
        if PurePosixPath(web) in PurePosixPath(path).parents or path == web:
            raise ValueError("请使用站点 www 目录之外的证书和密钥路径。")
    for token, value in values.items():
        template = template.replace(token, value)
    return template


def attribution(icp):
    if not re.fullmatch(r"[\u4e00-\u9fff]{1,6}ICP[\u4e00-\u9fffA-Za-z0-9-]{4,35}", icp):
        raise ValueError("请传入实际下发的网站备案号，例如省份简称、ICP、备案数字和网站序号。")
    return '<a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener noreferrer">' + escape(icp) + '</a>'


def configure(folder, domain, icp, cert, key):
    web = folder / "www"
    target = folder / "figure-gallery.conf"
    page = web / "index.html"
    if web.resolve() != web or page.resolve() != page:
        raise ValueError("请在独立解压的发布目录内运行。")
    if target.exists() or target.is_symlink():
        raise ValueError("配置已存在。请在新的发布目录中配置。")
    source = page.read_text("utf-8")
    if source.count(ICP_MARK) != 1:
        raise ValueError("首页备案信息已设置，或页面与部署包不符。")
    cfg = configuration((folder / "nginx.conf.in").read_text("utf-8"), domain,
                        web.as_posix(), cert, key)
    new_html = source.replace(ICP_MARK, attribution(icp))
    with target.open("x", encoding="utf-8") as f:
        f.write(cfg)
    page.write_text(new_html, encoding="utf-8")
    print("已生成", target)
    print("请先检查新站点的域名、路径和证书，再启用配置。未操作 Nginx 服务。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", required=True)
    parser.add_argument("--icp", required=True)
    parser.add_argument("--cert", required=True, help="Absolute path to full certificate chain on this server")
    parser.add_argument("--key", required=True, help="Absolute path to private key, not key content")
    args = parser.parse_args()
    try:
        configure(BASE, args.domain, args.icp, args.cert, args.key)
    except (ValueError, OSError) as e:
        parser.exit(1, str(e) + "\n")
