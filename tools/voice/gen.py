import asyncio, edge_tts, os, sys
VOICE, RATE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
items = [l.rstrip("\n") for l in open(sys.argv[4], encoding="utf-8") if l.strip()]
os.makedirs(OUT, exist_ok=True)
sem = asyncio.Semaphore(4)
async def one(i, text):
    name = text if len(sys.argv) < 6 else f"s{i+1}"
    p = os.path.join(OUT, name + ".mp3")
    if os.path.exists(p) and os.path.getsize(p) > 500: return
    async with sem:
        for k in range(4):
            try:
                await edge_tts.Communicate(text, VOICE, rate=RATE).save(p); return
            except Exception as e:
                await asyncio.sleep(1.5 * (k + 1))
        print("FAILED", text)
async def main(): await asyncio.gather(*(one(i, t) for i, t in enumerate(items)))
asyncio.run(main())
