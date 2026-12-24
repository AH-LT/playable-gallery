# 试玩案例库

[打开试玩网页](https://ah-lt.github.io/playable-gallery/)

手机扫码即可试玩，无需登录。

[![试玩案例库二维码](./qr.png)](https://ah-lt.github.io/playable-gallery/)

## Windows 一键更新

本机已配置时，直接双击桌面的「一键更新试玩案例.bat」。这是公开网站，运行后会自动发布，请只放入可以公开下载的单文件 HTML。

1. 双击「一键更新试玩案例.bat」，拖入一个或多个独立 HTML，也可点击蓝色区域选择文件。只发布窗口中列出的文件，不需要先复制到桌面目录。
2. 检查分类。优先识别 2D项目、3D项目 目录或唯一匹配的原案例名，其他使用当前选项（初始为 3D / 其他）。选中一行或多行后可更改分类。移除选中不会删除源文件。
3. 点击「提交发布」，等待自动截图、推送及上线核对，完成后可点击「打开网页」。原二维码不变。拖入的文件不会自动回写桌面案例目录。
4. 如已推送但未确认上线，请查看 [发布记录](https://github.com/AH-LT/playable-gallery/actions)。命令行旧版仍会扫描桌面目录，避免用旧文件覆盖新版。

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
python -m pip install playwright pillow tkinterdnd2
```

双击仓库中的「一键更新试玩案例.bat」，也可为它创建桌面快捷方式。保持 main 分支工作区干净，勿同时运行多个更新窗口。命令行默认源目录为用户主目录下的 Desktop/部分试玩案例。
