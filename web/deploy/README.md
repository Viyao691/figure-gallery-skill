# 绘图例馆 · 阿里云部署包

这是独立的静态网站。解压后双击 `www/index.html` 可离线查看。访客只能浏览、在浏览器中收藏和比较图例、预览代码、下载源码包。无须部署 Python 应用、数据库或登录服务。离线时查看源码会打开纯文本，HTTPS 站点支持页内查看和复制。

**只把 `www/` 作为网站根目录。** `configure.py`、`nginx.conf.in` 和本说明放在它的上一级。部署包不包含域名、证书、私钥、备案号、内网地址或团队数据库。不要把个人上传目录、原论文图片、工作台或项目根目录挂到站点下。

## 发布前

1. 确认使用的域名、独立子域名及接入信息。使用中国内地节点时，先按[阿里云备案接入说明](https://help.aliyun.com/zh/icp-filing/basic-icp-service/user-guide/icp-filing-server-access-information-check)完成所需备案，拿到实际的网站备案号。上线后请按[阿里云备案后说明](https://help.aliyun.com/zh/icp-filing/basic-icp-service/user-guide/icp-filing-application-overview)核对页脚链接与后续手续。
2. 以下示例适用于已有 Nginx 的 Linux ECS。给图库分配独立域名和目录，确认不会与其他站点重名。配置正确的域名解析、HTTPS 证书与安全组。此模板的公网请求只使用 80 和 443 端口。已有 HTTPS 网关时，沿用网关的证书和路由。不要重复绑定。
3. 发布目录使用全新的英文绝对路径。每次更新新建一个目录，保留上一个可用版本，便于切换。不要把私钥放在 `www/` 下。配置工具只写入证书文件路径，不读取密钥内容。

## 配置独立站点

按实际路径替换下方参数。示例中的域名和目录仅作演示。工具使用 Python 3.9+ 标准库，在发布目录的最终位置执行一次。无需安装绘图依赖。

```sh
cd /srv/figure-gallery/releases/v1
python3 configure.py --domain gallery.example.com --icp '实际网站备案号' \
  --cert /etc/nginx/certs/gallery/fullchain.pem \
  --key /etc/nginx/certs/gallery/privkey.pem
```

运行后会把首页底部的备案号链接到工信部，并在本目录生成 `figure-gallery.conf`。检查文件内的域名、监听方式、证书和站点根路径。可参照 [Nginx HTTPS 配置](https://nginx.org/en/docs/http/configuring_https_servers.html)。

如果当前 Nginx 的 `http` 已经包含 `/etc/nginx/conf.d/*.conf`，首次安装可按下例建立单独的软链接。路径已存在时停止，查明旧站点和原配置。现有服务使用其他布局时，按其实际加载目录安装。确保 Nginx 进程有权读取 `www/` 和必要的上级目录。

```sh
sudo ln -s "$PWD/figure-gallery.conf" /etc/nginx/conf.d/figure-gallery.conf
sudo nginx -t && sudo systemctl reload nginx
```

配置生成器本身不会安装软件、重载服务、修改 DNS 或开放端口。`nginx -t` 未通过时不要重载。核对 Nginx 版本、证书路径和已有站点配置。首次安装失败可撤销这次新建的链接。已运行的站点升级时，可将专属链接恢复为旧版本，然后再次检查和重载。

## 上线核验

- 进入美赛优秀绘图，试搜 M03885 并检查独立示范与数据下载。美赛图目提供论文定位，同类模板只示范相近画法。公开包中没有美赛论文原图或本地版入口。另检查期刊图例 N31 和原创模板 stat-ridges 的详情、收藏、对比和源码下载。
- 检查底部备案链接和证书。用手机查看预览。下载 `forecast.zip` 和 `N20.zip`，按各自 README 在新目录试画。
- `/api/items`、`/.git/config`、`/configure.py` 均应返回 404，POST 应返回 405。确认现有域名仍能正常访问。
- 下载包使用模拟数据。期刊示例的图号处可查看论文出处。程序、数据与预览以当前下载的同一 ZIP 为准，GitHub 上的本地 Skill 可能有不同的版本。
