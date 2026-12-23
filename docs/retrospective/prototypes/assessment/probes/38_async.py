import asyncio

async def work(n: int) -> int:
    await asyncio.sleep(0)
    return n * 2

async def main() -> None:
    rs = await asyncio.gather(work(1), work(2), work(3))
    print(rs, sum(rs))

asyncio.run(main())
