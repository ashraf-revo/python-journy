import asyncio


async def fetch_data(url: str) -> str:
    print(f"fetch_data:{url}")
    await asyncio.sleep(1)
    print(f"finish:{url}")
    return url


async def process_data(url: str) -> str:
    print(f"process_data:{url}")
    await asyncio.sleep(1)
    return url.upper()


async def sequence_executor() -> None:
    start = asyncio.get_event_loop().time()
    data1 = await fetch_data("data1")
    await process_data(data1)
    await asyncio.sleep(1)
    data2 = await fetch_data("data2")
    await process_data(data2)

    end = asyncio.get_event_loop().time()

    print(f"finish:in {end - start}")


async def parallel_executor() -> None:
    start = asyncio.get_event_loop().time()

    data = await asyncio.gather(*[fetch_data(url) for url in ["data1", "data2"]])
    await asyncio.sleep(1)
    data = await asyncio.gather(*[process_data(url) for url in data])
    end = asyncio.get_event_loop().time()

    print(f"finish:in {end - start}")




if __name__ == "__main__":
    print("start")
    asyncio.run(parallel_executor())
    print("end")
