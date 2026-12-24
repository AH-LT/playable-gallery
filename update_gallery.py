"""从桌面导入单文件试玩案例，保留已发布的编号和自定义顺序。"""
from pathlib import Path
import argparse, hashlib, io, json, shutil, subprocess, sys, tempfile, time
from urllib.request import urlopen
from urllib.error import URLError
from PIL import Image
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parent
SOURCE = Path.home() / 'Desktop' / '部分试玩案例'
REMOTE = 'https://github.com/AH-LT/playable-gallery.git'
URL = 'https://ah-lt.github.io/playable-gallery/'
PREFIX = 'const games='

# 执行 Git 命令，失败时保留原始错误信息
def git(folder, *args):
    return subprocess.check_output(['git', '-C', str(folder), *args], encoding='utf8').strip()

# 按文件内容识别重复案例
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').digest()

# 生成离线手机首屏，异常时停止本次发布
def capture(browser, folder, number):
    page = browser.new_page(viewport={'width':360,'height':640}, is_mobile=True, has_touch=True)
    page.route('http**://**', lambda route: route.abort())
    page.goto((folder/f'{number}.html').as_uri(), wait_until='domcontentloaded')
    page.wait_for_timeout(5000)
    image = Image.open(io.BytesIO(page.screenshot())).convert('RGB')
    if max(hi-lo for lo,hi in image.getextrema()) < 8:
        raise RuntimeError(f'{number} 号封面为空白，请检查 HTML 是否可以独立运行')
    image.save(folder/f'{number}.webp', quality=83)
    page.close()

# 在临时副本内更新清单，按分类和名称匹配原有编号
def prepare(folder, source):
    manifest = folder/'list.js'
    rows = json.loads(manifest.read_text(encoding='utf8').removeprefix(PREFIX))
    known = {tuple(row[1:]):row[0] for row in rows}
    hashes = {row[0]:digest(folder/f'{row[0]}.html') for row in rows}
    number = max(hashes, default=0)
    added, changed = [], []
    paths = sorted(source.rglob('*.html'), key=lambda p:p.stat().st_mtime, reverse=True)
    if not paths:
        raise ValueError(f'未找到 HTML，请检查 {source}')
    for path in paths:
        parts = path.relative_to(source).parts
        if parts[0] not in ('2D项目','3D项目'):
            raise ValueError(f'请把文件放进 2D项目 或 3D项目 子目录：{path.name}')
        key = (path.stem, parts[0][:2], path.parent.name)
        if any(c in path.stem for c in '<>&'):
            raise ValueError(f'请去掉文件名中的特殊字符 < > &：{path.name}')
        value = digest(path)
        if value in hashes.values():
            continue
        if key in known:
            idx = known[key]
            if idx in changed:
                raise ValueError(f'同分类下有重名文件：{path.name}')
            print('替换', idx, path.name)
        else:
            number += 1
            idx = number
            known[key] = idx
            added.append([idx,*key])
            print('新增', idx, path.name)
        shutil.copyfile(path, folder/f'{idx}.html')
        hashes[idx] = value
        changed.append(idx)
    if changed:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader'])
            for idx in changed:
                print('生成封面', idx)
                capture(browser, folder, idx)
            browser.close()
        manifest.write_text(PREFIX+json.dumps(added+rows,ensure_ascii=False), encoding='utf8')
    print(f'新增 {len(added)}，替换 {len(changed)-len(added)}，跳过 {len(paths)-len(changed)}')
    return changed

# 用线上文件内容确认 GitHub Pages 已发布本次变更
def verify(folder, changed):
    pending = {name:(folder/name).read_bytes() for name in ['list.js',*[f'{i}.html' for i in changed]]}
    for attempt in range(30):
        time.sleep(6)
        for name in list(pending):
            try:
                with urlopen(URL+name+'?v='+str(time.time_ns()), timeout=15) as response:
                    if response.read() == pending[name]:
                        del pending[name]
                    else:
                        break
            except (URLError,TimeoutError) as error:
                print('等待发布', error)
                break
        if not pending:
            print('已核对线上清单和游戏文件', URL)
            return
    raise RuntimeError('已推送，但尚未确认上线，请检查 GitHub Actions 和网络')

# 先同步远端，在临时目录完成截图和提交，避免失败时污染原仓库
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if git(SITE,'remote','get-url','origin').removesuffix('.git') != REMOTE.removesuffix('.git'):
        raise RuntimeError('请使用 AH-LT/playable-gallery 的 HTTPS 克隆仓库')
    if git(SITE,'status','--porcelain') or git(SITE,'branch','--show-current')!='main':
        raise RuntimeError('请先处理本地修改并切换至 main 分支')
    print('同步 GitHub 仓库…')
    git(SITE,'pull','--ff-only','origin','main')
    if git(SITE,'rev-parse','HEAD') != git(SITE,'rev-parse','origin/main'):
        raise RuntimeError('本地有未推送的提交，请先检查')
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)/'gallery'
        git(SITE,'clone','-c','core.autocrlf=false','--quiet','--shared',str(SITE),str(folder))

        changed = prepare(folder,args.source)
        if args.dry_run or not changed:
            print('未上传任何文件')
            return
        git(folder,'add','list.js',*[f'{i}.{ext}' for i in changed for ext in ('html','webp')])
        git(folder,'-c','user.name=AH-LT','-c','user.email=AH-LT@users.noreply.github.com','commit','-m','更新试玩案例及封面')
        print('正在上传到 GitHub…')
        git(folder,'push',REMOTE,'HEAD:main')
        print('已推送，正在等待网站发布…')
        git(SITE,'pull','--ff-only','origin','main')
        verify(folder, changed)

if __name__ == '__main__':
    main()

