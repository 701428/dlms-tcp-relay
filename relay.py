import asyncio, logging, os
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)
MAGIC = b"\x50\x52\x58\x59"

async def pipe(r, w):
    try:
        while True:
            d = await r.read(65536)
            if not d: break
            w.write(d); await w.drain()
    except: pass
    finally:
        try: w.close()
        except: pass

class Relay:
    def __init__(self):
        self._hq = asyncio.Queue()
        self._cq = asyncio.Queue()
    async def run(self):
        dp = int(os.environ.get("DATA_PORT", 4059))
        cp = int(os.environ.get("CTRL_PORT", 4060))
        ds = await asyncio.start_server(self._hes, "0.0.0.0", dp)
        cs = await asyncio.start_server(self._cli, "0.0.0.0", cp)
        log.info("Relay data=%d ctrl=%d", dp, cp)
        asyncio.create_task(self._pair())
        async with ds, cs:
            await asyncio.gather(ds.serve_forever(), cs.serve_forever())
    async def _hes(self, r, w):
        log.info("HES %s", w.get_extra_info("peername"))
        await self._hq.put((r, w))
    async def _cli(self, r, w):
        try: m = await asyncio.wait_for(r.readexactly(4), timeout=15)
        except: w.close(); return
        if m != MAGIC: w.close(); return
        log.info("Client tunnel up")
        await self._cq.put((r, w))
    async def _pair(self):
        while True:
            hr,hw = await self._hq.get()
            cr,cw = await self._cq.get()
            log.info("Paired")
            asyncio.create_task(pipe(hr, cw))
            asyncio.create_task(pipe(cr, hw))

asyncio.run(Relay().run())
