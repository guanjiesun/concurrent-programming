import time
from pathlib import Path

import httpx

POP20_CC = 'CH IN US ID BR PK NG BD RU JP MX PH VN ET EG DE IR TR CD FR'.split(sep=' ')
BASE_URL = 'http://mp.ituring.com.cn/files/flags'
DEST_DIR = Path('serial-downloaded')

def save_flag(img: bytes, filename: str) -> None:
    """保存国旗到指定文件"""
    (DEST_DIR / filename).write_bytes(img)

def get_flag(cc: str, client: httpx.Client) -> bytes:
    """通过 GET 请求获取一个国家的国旗"""
    url = f'{BASE_URL}/{cc}/{cc}.gif'.lower()
    resp = client.get(url, timeout=6.1, follow_redirects=True)
    resp.raise_for_status()
    return resp.content

def download_one(cc: str, client: httpx.Client) -> None:
    """下载单个国家国旗并保存到文件"""
    image = get_flag(cc, client)            # GET 请求获取图片
    save_flag(image, f'{cc}.gif')   # 保存图片到文件
    print(cc, end=' ', flush=True)  # 打印国家代码

def main() -> None:
    """串行下载20个国家的国旗"""
    DEST_DIR.mkdir(exist_ok=True)

    start = time.perf_counter()
    # httpx.Client 是线程安全的异步客户端, 内部维护一个 TCP 连接池(若干个socket对象)
    with httpx.Client() as client:
        for cc in sorted(POP20_CC):
            download_one(cc, client)
    end = time.perf_counter()
    count = len(POP20_CC)

    print(f'\n{count} downloads in {(end-start):.2f}s')

if __name__ == '__main__':
    main()
