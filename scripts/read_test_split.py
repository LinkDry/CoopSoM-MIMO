import collections
import concurrent.futures
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path


BASE = Path(os.environ.get("COOPSOM_ASSETS", Path(__file__).resolve().parent)).resolve()
SIZE = 21146700611
URL = "https://ucla.app.box.com/index.php?" + urllib.parse.urlencode({
    "rm": "box_download_shared_file", "shared_name": "vxetzti0z0dv97yeh1jgxdprxxqucs2a",
    "file_id": "f_1621736219709",
})
MEMBER = re.compile(r"(?P<scene>\d{4}_\d\d_\d\d_\d\d_\d\d_\d\d)/(?P<agent>\d+)/(?P<frame>\d+)\.(?P<kind>yaml|pcd)$")


class RangeFile(io.RawIOBase):
    def __init__(self, block_size=1 << 16):
        self.pos = self.start = 0
        self.data = b""
        self.block_size = block_size

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, SIZE)[whence] + offset
        if self.pos < 0:
            raise OSError("negative ZIP position")
        return self.pos

    def seekable(self):
        return True

    def read(self, count=-1):
        count = max(0, min(SIZE - self.pos, count if count >= 0 else SIZE))
        if not count:
            return b""
        end = self.pos + count
        if not (self.start <= self.pos and end <= self.start + len(self.data)):
            stop = min(SIZE, self.pos + max(count, self.block_size)) - 1
            request = urllib.request.Request(URL, headers={"User-Agent":"Mozilla/5.0", "Range":f"bytes={self.pos}-{stop}"})
            with urllib.request.urlopen(request, timeout=35) as response:
                assert response.status == 206 and response.headers.get("Content-Range") == f"bytes {self.pos}-{stop}/{SIZE}"
                self.data = response.read()
                assert len(self.data) == stop + 1 - self.pos
            self.start = self.pos
        result = self.data[self.pos-self.start:end-self.start]
        self.pos = end
        return result


def main():
    archive = BASE / "assets" / "test-012.zip"
    src = archive if archive.exists() else RangeFile()
    with zipfile.ZipFile(src) as bundle:
        groups = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(dict)))
        for info in bundle.infolist():
            match = MEMBER.search(info.filename)
            if match:
                scene, agent, frame, kind = match.groups()
                groups[scene][agent][frame][kind] = info.filename
        print("scenes", [(scene, [(a,len(f)) for a,f in sorted(gps.items())]) for scene,gps in sorted(groups.items())], flush=True)
        if len(sys.argv) <= 1:
            return
        per_scene = int(sys.argv[1])
        jobs = []
        manifest = []
        for scene, agents in sorted(groups.items()):
            if len(agents) < 2:
                continue
            ego, remote = sorted(agents)[:2]
            frames = sorted(f for f in agents[ego].keys() & agents[remote].keys()
                            if all(set(agents[a][f]) == {"yaml","pcd"} for a in (ego,remote)))
            if len(frames) < per_scene:
                continue
            frames = [frames[(i * (len(frames)-1)) // (per_scene-1)] for i in range(per_scene)]
            for frame in frames:
                manifest.append({"scene":scene,"frame":frame,"ego":ego,"teammate":remote})
                for agent in (ego,remote):
                    for kind,name in agents[agent][frame].items():
                        item = bundle.getinfo(name)
                        jobs.append((item, Path(scene,agent,f"{frame}.{kind}")))
        if not manifest:
            raise RuntimeError("No multi-agent clips in package")
        root = BASE / f"opv2v-test012-{per_scene}per-scene"
        root.mkdir(exist_ok=True)
        if archive.exists():
            for item, rel in jobs:
                out = root / rel
                out.parent.mkdir(parents=True,exist_ok=True)
                out.write_bytes(bundle.read(item))
        else:
            import struct, zlib
            def unpack(job):
                item,rel = job
                for attempt in range(3):
                    try:
                        src_file = RangeFile(item.compress_size + 1024)
                        src_file.seek(item.header_offset)
                        header = src_file.read(30)
                        assert header[:4] == b"PK\x03\x04"
                        name_size,extra_size = struct.unpack_from("<HH",header,26)
                        src_file.seek(name_size+extra_size,1)
                        payload = src_file.read(item.compress_size)
                        assert item.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED)
                        data = zlib.decompress(payload,-15) if item.compress_type == zipfile.ZIP_DEFLATED else payload
                        assert len(data) == item.file_size and zlib.crc32(data) == item.CRC
                        out = root / rel
                        out.parent.mkdir(parents=True,exist_ok=True)
                        out.write_bytes(data)
                        break
                    except (OSError, AssertionError) as error:
                        if attempt == 2:
                            raise RuntimeError(f"Cannot read {item.filename}") from error
            with concurrent.futures.ThreadPoolExecutor(8) as workers:
                for index,_ in enumerate(workers.map(unpack,jobs),1):
                    if index % 20 == 0:
                        print(f"validated {index}/{len(jobs)}",flush=True)
        (BASE / f"{root.name}-manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
        print(root,len(manifest),len(jobs), "CRC-verified members",flush=True)


if __name__ == "__main__":
    main()
