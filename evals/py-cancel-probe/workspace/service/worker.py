import asyncio


async def run(queue):
    while True:
        job = await queue.get()
        try:
            await job()
        except Exception as error:
            print(error)
