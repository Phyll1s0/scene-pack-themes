# 景匣主题馆

一个给 [景匣 ScenePack](https://github.com/Phyll1s0/scene-pack) 分享 Mac 桌面主题的地方。先在网页里看桌面、打开菜单、切到夜晚。喜欢哪一套，就下载对应的 `.scenepack`。

[逛主题馆](https://phyll1s0.github.io/scene-pack-themes/) · [下载文件](https://github.com/Phyll1s0/scene-pack-themes/releases) · [投稿自己的主题](https://github.com/Phyll1s0/scene-pack-themes/issues/new?template=theme.yml)

## 第一次用

1. [安装景匣](https://github.com/Phyll1s0/scene-pack#安装景匣)，建议 Mac 1.10.3 或更新版本。
2. 在主题馆点「下载主题」或「下载完整版」，双击下载的文件。文件不用解压。
3. 先看景匣的导入预览。想保留原来的锁屏或解锁动画，可以取消对应的勾选。也可以先点「只收藏」。

在景匣首页点「恢复原貌」可以停用效果，已经收藏的包会保留。导入主题不会替你同意系统或浏览器弹出的授权请求。

## 分享

[投稿说明](CONTRIBUTING.md) · [素材与版权](NOTICE.md) · [报告问题](https://github.com/Phyll1s0/scene-pack-themes/issues/new?template=report.yml)

主题安装包放在 Releases。这里只保存主题目录、预览、静态网页和维护工具。网页由 GitHub Pages 发布，无需单独注册账号。收藏只记在你的浏览器里。

## 主题下载

| 主题 | 体验 | 下载 |
| --- | --- | --- |
| [枫丹 · 水道漫游](https://phyll1s0.github.io/scene-pack-themes/fontaine/) | 点派蒙开菜单，锁屏走石桥，解锁开门。附独立的 Google 水宫夜景 | [66.5 MB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/collection-01/Fontaine.scenepack) |
| [璃月 · 千帆归港](https://phyll1s0.github.io/scene-pack-themes/liyue/) | 四时段港口。完整版带与枫丹相同的石桥锁屏和解锁开门 | [完整版 63.3 MB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/liyue-1.9.1/Liyue-Full.scenepack) · [原版无视频 25.2 MB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/collection-01/Liyue.scenepack) |
| [天之算枢 · 罗斯凯利法](https://phyll1s0.github.io/scene-pack-themes/roscaelifer/) | 07 频道、应用仓库与原创列车锁屏 | [46.4 MB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/collection-01/Roscaelifer.scenepack) · [不含锁屏 23.6 MB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/collection-01/Roscaelifer-NoLock.scenepack) |
| [潮汐电台](https://phyll1s0.github.io/scene-pack-themes/tidal/) | 沿岸灯塔、日夜桌面和两段短片 | [15.1 MB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/collection-01/Tidal-Radio.scenepack) |
| [七号线 · 星港总站](https://phyll1s0.github.io/scene-pack-themes/starport/) | 复古车站和频道菜单 | [10.8 MB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/collection-01/Starport.scenepack) |
| [方野 · 远行者](https://phyll1s0.github.io/scene-pack-themes/blockwild/) | 方块小岛和像素营地 | [69.5 KB](https://github.com/Phyll1s0/scene-pack-themes/releases/download/collection-01/Blockwild.scenepack) |

《原神》《绝区零》主题为非官方同人作品。游戏角色与画面版权归米哈游及相关权利人所有，仅供个人使用，禁止商用。其余三套原创主题按各自的 MIT 许可提供。所有主题均不含音乐。

## 本地预览和维护

用 Python 3.9 或更新版本，在仓库根目录执行以下命令。

```sh
python3 tools/build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

打开 [本地主题馆](http://127.0.0.1:8000/)。页面用相对路径，可以部署在子目录。正式站点使用 GitHub Pages 的 `main /docs`，无需服务器和数据库。

- 页头灯塔由景匣的 [Icon.swift](https://github.com/Phyll1s0/scene-pack/blob/main/pack/Icon.swift) 绘制，标签页用小尺寸的简化图形。
- [catalog.json](docs/catalog.json) 是主题目录。一个 `id` 对应一页，`download` 保存版本、组件、文件大小、SHA-256 和下载地址，`alternatives` 保存同套主题的可选版本。
- 两个主题使用相同的录屏时，在复用视频的主题里填入视频来源的主题 ID，如 `"videoSource": "fontaine"`。网站共用一份预览文件，下载的每个完整版都带独立原片。
- 页面展示压缩过的静态图和无声预览。景匣的画面来自 Mac 版离屏渲染，使用示例应用。交互热区与渲染时的位置对应。使用者下载的是独立的主题原包。
- 更新目录或预览后执行 `python3 tools/build.py`。只检查不写入可用 `python3 tools/build.py --check`。校验本地下载目录用 `python3 tools/verify.py 下载目录`。
- 浏览器测试可选。用已安装的 Playwright 和 Chrome 运行 `node tools/browser.cjs`，用 `WEBKIT=1 node tools/browser.cjs` 复测 WebKit。默认访问本地 8000 端口，支持 `BASE` 指向以斜线结尾的站点根地址。
