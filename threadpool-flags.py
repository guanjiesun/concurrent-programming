import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import httpx

POP20_CC = 'CH IN US ID BR PK NG BD RU JP MX PH VN ET EG DE IR TR CD FR'.split(sep=' ')
BASE_URL = 'http://mp.ituring.com.cn/files/flags'
DEST_DIR = Path('threadpool-downloaded')

def save_flag(img: bytes, filename: str) -> None:
    """保存图片到指定文件"""
    (DEST_DIR / filename).write_bytes(img)

def get_flag(cc: str, client: httpx.Client) -> bytes:
    """使用 HTTP GET 请求获取国旗"""
    url = f'{BASE_URL}/{cc}/{cc}.gif'.lower()
    resp = client.get(url, timeout=6.1, follow_redirects=True)
    resp.raise_for_status()
    return resp.content

def download_one(cc: str, client: httpx.Client) -> None:
    """下载并保存一个国旗"""
    image = get_flag(cc, client)
    save_flag(image, f'{cc}.gif')
    print(cc, end=' ', flush=True)

def main() -> None:
    """使用线程池下载20个国家的国旗"""
    DEST_DIR.mkdir(exist_ok=True)

    start = time.perf_counter()
    # httpx.Client 是线程安全的客户端, 内部维护一个 TCP 连接池(也就是若干个 socket 文件描述符, 一个 socket fd 表示一条 TCP 连接)
    with httpx.Client() as client:
        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(download_one, cc, client) for cc in sorted(POP20_CC)]
            for f in futures:
                f.result()
        count = len(futures)
    end = time.perf_counter()

    print(f'\n{count} downloads in {(end-start):.2f}s')


if __name__ == '__main__':
    main()
