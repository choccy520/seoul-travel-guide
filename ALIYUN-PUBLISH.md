# <ROOT_DOMAIN> 首尔攻略发布

线上地址：**https://<CUSTOM_DOMAIN>/**（已上线，HTTP 同址可访问）

根域名 https://<ROOT_DOMAIN>/ 是穿戴甲商城，发布攻略时不要修改根域名记录。
攻略一律走子域名 `seoul`。

## 当前发布架构

| 项 | 值 |
|---|---|
| Bucket | `<OSS_BUCKET>` |
| 区域 | 香港 `oss-cn-hongkong`（免 ICP 备案，跨境访问稳定） |
| 静态网站托管 | 已开启，默认首页 `index.html`，错误页同样指向 `index.html` |
| Bucket ACL | 公共读 |
| Bucket 自定义域名 | `<CUSTOM_DOMAIN>`（已绑定，含 HTTPS 证书） |
| DNS 记录 | 云解析 DNS：`seoul` CNAME → `<OSS_BUCKET>.oss-cn-hongkong.aliyuncs.com` |
| 所有权校验记录 | `_dnsauth.seoul` TXT（OSS CNAME token，保留即可） |
| HTTPS 证书 | Let's Encrypt ECDSA，由 certbot 签发后上传至 OSS，2027-03-11 到期 |

页面完全自包含：13 张照片全部内嵌 base64，无外链图片、无本地相对路径，
所以整个 `publish/index.html`（约 1.4 MB）就是全部产物。

## 重新发布内容

```bash
cd outputs/seoul-5d4n
python3 deploy_oss.py          # 建桶/开静态托管/上传
python3 deploy_oss.py --check  # 只核对线上文件
```

`publish/index.html` 与 `publish/江南三美首尔旅行-手机离线版.html` 会被一起上传，
后者是同一份内容的副本，供读者保存到手机离线看。

当前线上版本（2026-12-22）是 `preview/index.html`（PDF 图文完善版，约 6.6 MB）。
发布新版本时先把新文件落到 `publish/` 再跑部署脚本：

```bash
cp -f preview/index.html publish/index.html
cp -f preview/index.html publish/江南三美首尔旅行-手机离线版.html
python3 deploy_oss.py
```

上一版备份在 `publish-backup-2026-12-11/`，需要回滚时复制回去再跑一次部署脚本。


## 绑定域名

```bash
python3 bind_domain.py           # 幂等：重建校验 TXT、写 CNAME、绑定自定义域名
python3 bind_domain.py --status  # 查看当前 DNS 记录与 OSS 绑定状态
```

## 证书与自动续期

证书由 certbot 通过 DNS-01 签发，ACME 挑战记录由 `certbot_dns_hook.py` 通过
阿里云 DNS API 自动增删。续期后需要把新证书重新上传 OSS，由 `bind_https.py` 完成。

```bash
sh ~/<CERTS_DIR>/renew.sh --dry-run   # 演练
sh ~/<CERTS_DIR>/renew.sh             # 实际续期（cron 每天 04:23 自动执行）
```

crontab 条目：

```
23 4 * * * /bin/sh ~/<CERTS_DIR>/renew.sh >> ~/<CERTS_DIR>/renew.log 2>&1
```

证书目录 `~/<CERTS_DIR>/`，仅在本机保存，不进仓库。

## 凭证与最小权限

凭据保存在 `~/<OSS_CREDENTIALS>`（权限 0600），由 RAM 控制台页面直接
写入本机，密钥不经过对话与 shell 历史。

RAM 账号：

- `<RAM_USER>` —— 部署与续期用的机器人账号，只挂两个自定义策略：
  - `<OSS_POLICY>`：本 Bucket 的对象读写、静态网站/ACL 配置、CNAME 绑定，
    以及 `<ROOT_DOMAIN>` 这一条 DNS 区域的解析记录增删查
  - `<OSS_POLICY>`：`yundun-cert` 证书服务，用于把续期后的证书上传到 OSS
- 旧的宽权限账号 `<RAM_USER>`（PowerUserAccess）已于 2026-12-11 删除并移入回收站。

注意：OSS 的 CNAME 相关 RAM 动作名是 `oss:PutCname` / `oss:ListCname` /
`oss:CreateCnameToken` / `oss:GetCnameToken`，不是 `oss:PutBucketCname`；
带证书绑定时还需要 `yundun-cert:CreateSSLCertificate`。

## 发布后检查

浏览器打开：https://<CUSTOM_DOMAIN>/

检查首屏标题、机场路线、5 天切换、预算、图片和手机横向滚动。
DNS 生效可能需要几分钟到几小时。
