import time
import asyncio
from pathlib import Path

import httpx

POP20_CC = 'CH IN US ID BR PK NG BD RU JP MX PH VN ET EG DE IR TR CD FR'.split(sep=' ')
BASE_URL = 'http://mp.ituring.com.cn/files/flags'
DEST_DIR = Path('async-downloaded')

async def save_flag(img, filename):
    """保存国旗到指定文件"""
    (DEST_DIR / filename).write_bytes(img)

async def get_flag(client: httpx.AsyncClient, cc: str):
    """异步 GET 请求获取指定国家国旗"""
    url = f'{BASE_URL}/{cc}/{cc}.gif'.lower()
    # 调用 await client.get 时, client 会从连接池中获取一个空闲连接使用, 如果没有空闲连接, 则会异步新建一个连接 (创建一个新的 socket fd)
    resp = await client.get(url, timeout=6.1, follow_redirects=True)
    resp.raise_for_status()
    return resp.content

async def download_one(client: httpx.AsyncClient, cc: str):
    """下载单个国家的国旗并保存到文件"""
    image = await get_flag(client, cc)
    await save_flag(image, f'{cc}.gif')
    print(cc, end=' ', flush=True)

async def main():
    """异步下载20个国家的国旗"""
    DEST_DIR.mkdir(exist_ok=True)

    start = time.perf_counter()
    async with httpx.AsyncClient() as client:
        # httpx.AsyncClient 是线程安全的异步客户端, 内部维护一个 TCP 连接池(也就是若干个 socket 文件描述符, 一个 socket fd表示一条 TCP 连接)
        coros = [download_one(client, cc) for cc in sorted(POP20_CC)]  # 由协程对象构成的列表
        await asyncio.gather(*coros)                                   # gather 并发执行所有下载任务
    count = len(coros)
    end = time.perf_counter()

    print(f'\n{count} downloads in {(end-start):.2f}s')

if __name__ == '__main__':
    asyncio.run(main())
