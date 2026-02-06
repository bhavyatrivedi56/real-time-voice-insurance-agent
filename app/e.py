import asyncio
# asysnc function executes co-currently meaning they can be run whitout pausing the entire code. another async function can execute while a fucnction waits for e,g.(user input, i/o, livekit creating room)
#normal function executes sequentally meaning onw after another.

#calling async function returns corotine object not executes it unless it is await.ed or created a task for it,



async def main():
    async def listen_audio(audio):
        while True:
            await asyncio.sleep(0.1)
            print("listning to audio")

        await asyncio.sleep(0.1)

    async def sending_audio(audio):
        while True:
            await asyncio.sleep(0.1)
            print("sending audio")

        await asyncio.sleep(0.1)
    await asyncio.Event().wait()
