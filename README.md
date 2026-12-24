# 首尔跨年 5 天 4 晚攻略引擎

生成一个**单文件、自包含、手机友好**的首尔旅行攻略页面：内嵌实景照片、每日时间线、
机场入境步骤、交通方案、预算计算器、离线清单与打印样式。配套脚本可把页面发布到
阿里云 OSS 并绑定自定义域名 + HTTPS。

线上示例：<https://seoul.starboxst.com/>

## 这个仓库是什么

不是一次性的成品，而是**可重跑的生成 + 发布链路**：

```
index.template.html  ┐
style.css            ├─→ build.py ─→ 单文件 HTML（图片 base64 内嵌）
trip-data.js         │
flights.js           │
restaurants.js       │
crew-budget.js       │
currency.js          │
app.js               ┘
                          ↓
                    deploy_oss.py ─→ 阿里云 OSS 静态托管
                          ↓
                    bind_domain.py ─→ CNAME + 域名所有权校验
                          ↓
                    bind_https.py  ─→ Let's Encrypt 证书绑定
```

## 目录

| 文件 | 作用 |
|---|---|
| `index.template.html` | 页面骨架，含 `/* STYLES */` `/* DATA */` `/* APP */` 三个占位标记 |
| `build.py` | 把 CSS/JS/图片内联进模板，产出最终 HTML；构建后自检占位符已全部替换 |
| `verify.py` | Playwright 端到端回归：交互、预算计算、四种屏宽无横向溢出、零 JS 错误、打印 |
| `add_mobile_fallbacks.py` | 无 JS 时的兜底内容（航班卡、地图静态图） |
| `assets/` | 照片原图 + 每张的 `source` 来源说明（JSON） |
| `trip-data.js` | 每日路线、景点、餐厅、时间线 |
| `flights.js` | 航班与同行者数据（机票、机场交通、住宿天数） |
| `restaurants.js` | 餐厅评分、地址、营业时间 |
| `crew-budget.js` | 预算计算逻辑（分摊规则、机场交通模式） |
| `currency.js` | 双币显示：韩元 ↔ 人民币自动换算 |
| `findings.md` | 调研记录：每个价格、评分、开放时间的原始出处 |
| `ALIYUN-PUBLISH.md` | 发布与运维手册（DNS、证书续期、RAM 最小权限） |

## 构建

```bash
python3 build.py
# → 江南Style三美巡礼·欧尼们的首尔吃逛旅行～.html
```

产物是**单文件**：照片全部 base64 内嵌，无外链图片、无相对路径依赖，
整个 HTML 可以直接发给别人或存进手机离线看。

## 验证

```bash
python3 verify.py
```

需要 Playwright 与本地 Chrome。截图落在 `qa/`。

## 设计要点

- **离线可用**：断网后所有正文与照片仍可读，联网只用于打开地图与来源链接
- **多档屏宽**：320 / 390 / 768 / 1440 均无横向溢出
- **无 JS 兜底**：禁用 JS 后航班卡与静态地图仍可见（`flights-fallback.html`、`map-fallback.html`）
- **双币**：原币金额旁自动附换算参考，汇率可调
- **打印**：打印样式包含全部五天行程
- **键盘可达**：面板可切换、图片可翻页、Escape 关闭、焦点归还

## 数据出处

`findings.md` 记录了每个关键数字的来源。原则是**不采信二手攻略**：

- 票价、门票、公交票价 → 运营商/官方官网原文
- 餐厅评分 → 原平台页面；遇 403/406/432 时用 Naver 索引快照，并同时给出原页与索引链接
- 开放时间 → 官网或官方运营方公告
- 汇率 → 手动设定参考值，非实时汇率，页面已注明

## 发布

见 [ALIYUN-PUBLISH.md](ALIYUN-PUBLISH.md)。要点：

- OSS 香港区域（免 ICP 备案，跨境访问稳定）
- 域名绑定需要两条记录：CNAME 指向 Bucket + `_dnsauth` TXT 所有权校验
- HTTPS 用 certbot DNS-01 签发，cron 每日续期后重新上传
- 凭据只在本机，0600 权限，不进仓库；RAM 账号按最小权限配置

## 许可

MIT，见 [LICENSE](LICENSE)。
