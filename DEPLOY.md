# 部署到自己的云服务器

游戏只有一个静态文件 `index.html`，服务器只需要能把它发出去。
下面以 **Linux 服务器 + Nginx** 为例，第一次部署大约 10 分钟。

## 开始前确认

- 能用 SSH 登录服务器，并且有 sudo 权限。
- 云厂商控制台的安全组（防火墙）放行了 80 端口；要用 HTTPS 的话再放行 443。
- 服务器在中国大陆、又想用域名访问：域名必须先完成 ICP 备案，否则 80/443 会被拦截。
  没备案时可以先用 IP 访问，或者换一个非 80/443 的端口。

## 第一次部署

### 1. 安装 Nginx

```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y nginx

# CentOS / Rocky / Alibaba Cloud Linux / OpenCloudOS
sudo yum install -y nginx
sudo systemctl enable --now nginx
```

### 2. 把游戏文件放到服务器

在**自己的电脑**上，进入本仓库目录执行（换成你的登录用户和服务器地址）：

```bash
./deploy/deploy.sh root@你的服务器IP
```

脚本会把 `index.html` 上传到服务器的 `/var/www/word-tug/`。
如果登录用户不是 root，先在服务器上建好目录并把它交给这个用户：

```bash
sudo mkdir -p /var/www/word-tug && sudo chown $USER /var/www/word-tug
```

### 3. 配置站点

把配置模板传到服务器：

```bash
scp deploy/nginx.conf root@你的服务器IP:/etc/nginx/conf.d/word-tug.conf
```

登录服务器，编辑 `/etc/nginx/conf.d/word-tug.conf`，把 `server_name example.com;` 改成：

- 有域名：`server_name 你的域名;`
- 只用 IP：`server_name _;`

只用 IP 访问时，还要停用 Nginx 自带的默认站点，否则打开的是欢迎页：

```bash
# Ubuntu / Debian
sudo rm /etc/nginx/sites-enabled/default
# CentOS 系：把 /etc/nginx/nginx.conf 里自带的 server { ... } 整段注释掉
```

检查并生效：

```bash
sudo nginx -t && sudo systemctl reload nginx
```

### 4. 验证

浏览器打开 `http://你的域名或IP/`，应该看到游戏的设置页。逐项确认：

- [ ] 页面能打开，选动物后能开始一局。
- [ ] 有音效（要先点一下页面，浏览器才允许出声）。
- [ ] 单词能朗读。朗读用的是设备自带的语音，个别老旧电脑或安卓机没有英文语音时会没声音，这不是服务器的问题。
- [ ] 用手机打开同一个地址，竖屏能正常玩。

## 开启 HTTPS（有域名时建议做）

微信里打开 http 链接会有风险提示，HTTPS 可以避免。域名解析到服务器后执行：

```bash
# Ubuntu / Debian
sudo apt install -y certbot python3-certbot-nginx
# CentOS 系
sudo yum install -y certbot python3-certbot-nginx

sudo certbot --nginx -d 你的域名
```

certbot 会自动改好 Nginx 配置并定期续期证书。
也可以在云厂商控制台申请免费证书，然后按它的 Nginx 说明安装。

## 以后怎么更新

改完 `index.html` 后，在自己的电脑上再执行一次：

```bash
./deploy/deploy.sh root@你的服务器IP
```

不需要重启 Nginx。配置里已经让浏览器每次都检查新版本，学生刷新页面就能拿到更新。
记得同时把改动提交并推送到 GitHub，仓库和线上才一致。

### 另一种做法：服务器直接从 GitHub 拉

如果想在服务器上用 `git pull` 更新：

```bash
# 第一次
sudo git clone https://github.com/cryptocjing-lab/word-tug.git /var/www/word-tug
# 以后每次更新
cd /var/www/word-tug && sudo git pull
```

注意两点：

- 仓库是公开的，服务器不需要登录 GitHub 就能拉取。
- 大陆服务器访问 GitHub 经常很慢或超时，这种情况下用上面的上传脚本更稳。

## 看使用数据和意见反馈

页面会把匿名事件（打开、开局、打完、中途退出、老师写的意见）发到同域的 `/t`，
Nginx 把它们记在 `/var/log/nginx/word-tug-events` 里。这段配置已经在 `deploy/nginx.conf` 模板中；
如果服务器上用的是旧版配置，重新传一次模板、改好 `server_name`，再 `sudo nginx -t && sudo systemctl reload nginx`。

在自己的电脑上汇总：

```bash
ssh root@你的服务器IP cat /var/log/nginx/word-tug-events | python3 tools/stats.py
```

会列出每天的设备数、开局数、完成率，累计回访率，以及收到的意见。
没有配置 `/t` 的服务器（宝塔、Docker 等替代办法）上游戏照常能玩，只是没有统计，"提意见"会提示没发出去。

## 不用 Nginx 的替代办法

服务器上已经有别的网站服务（宝塔面板、Caddy、Apache、Docker）时，
只要新建一个静态站点，把 `index.html` 放进站点根目录即可，游戏对服务器没有任何特殊要求。

用 Docker 的一行写法：

```bash
docker run -d --name word-tug --restart unless-stopped -p 80:80 \
  -v /var/www/word-tug/index.html:/usr/share/nginx/html/index.html:ro nginx:alpine
```

## 常见问题

| 现象 | 原因和处理 |
|---|---|
| 浏览器一直转圈打不开 | 安全组没放行 80/443 端口；或大陆服务器的域名还没备案 |
| 打开是 Nginx 欢迎页 | 默认站点没停用，或 `server_name` 没改对 |
| 403 Forbidden | Nginx 读不到文件：`sudo chmod 755 /var/www/word-tug && sudo chmod 644 /var/www/word-tug/index.html`；CentOS 系再执行 `sudo restorecon -R /var/www/word-tug` |
| 更新后还是旧版 | 确认上传成功；微信内置浏览器缓存很顽固，在链接后面加 `?v=2` 再打开 |
| 进度没了 | 进度存在浏览器里。换了浏览器或设备、清了缓存、从 http 换成 https、换了域名，都会变成一份新的进度 |

## 关于数据

- 服务器不保存任何玩家数据，也没有数据库和登录。进度、金币、难词本、玩家名字全在玩家自己的浏览器里。
- 服务器只记匿名统计：事件类型、玩法、词库、一个随机生成的设备编号，以及老师主动写的意见。不记 IP、姓名和答题内容。
- 排行榜是同一个浏览器里多个玩家档案之间的排名，不是全班或全校联网排名。
- 页面里保留了 Claude 账户同步的代码，部署到自己的服务器后它检测不到 Claude 环境，会自动只用本地存储，不影响游戏。
- 想做跨设备进度和全校排行榜，需要另外开发后端（账号、数据库、接口），不在本文档范围内。
