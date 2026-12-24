# 试玩案例库

[打开试玩网页](https://ah-lt.github.io/playable-gallery/)

## Windows 一键更新

本机已配置时，直接双击桌面的「一键更新试玩案例.bat」。这是公开网站，运行后会自动发布，请只放入可以公开下载的单文件 HTML。

1. 将新文件放入桌面「部分试玩案例」下的「3D项目」或「2D项目」，可按玩法再建子目录，例如 `3D项目/战斗类/示例.html`。可先在 Chrome 中离线打开确认能玩。
2. 双击启动脚本，等待截图、推送及上线检查。更新时请保留命令窗口。访客仍可使用原二维码。
3. 如提示已推送但未确认上线，请查看 [发布记录](https://github.com/AH-LT/playable-gallery/actions) 和网站。无需重复添加。

## 更新规则

- 同内容跳过。同维度、同直接父目录名、同文件名的内容更新时沿用编号和位置。更新旧游戏时请覆盖原文件。
- 新案例排在对应维度前面，同批按修改时间从新到旧排列。3D 仍在 2D 前面，已有案例相对顺序保留。
- 只上传生成的编号 HTML、WebP 封面和清单。本地删除不会下架。改名或移动文件不会同步改名。
- 使用 Chrome 模拟 360 × 640 手机窗口，阻止外部 HTTP 请求，加载后等待 5 秒截图。需要外部资源的页面不适用，截图可能处于加载或引导阶段。
- 在仓库中运行 `python -B update_gallery.py --dry-run` 可同步后预演，不推送。

## 换电脑时

安装 Git for Windows、Python 3.11 或更高版本和 Google Chrome。使用具有仓库写入权限的 GitHub 账号配置 Git 登录，确保 python、git 可在命令行运行。

```powershell
git clone https://github.com/AH-LT/playable-gallery.git
cd playable-gallery
python -m pip install playwright pillow
```

双击仓库中的「一键更新试玩案例.bat」，也可为它创建桌面快捷方式。保持 main 分支工作区干净，勿同时运行多个更新窗口。桌面源目录固定为用户主目录下的 Desktop/部分试玩案例。
