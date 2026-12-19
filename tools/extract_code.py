import re
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
out = Path(sys.argv[2])
blocks = re.findall(r"```(?:python|py)?[ \t]*\r?\n(.*?)```", src, flags=re.S)
cand = [b for b in blocks if "def rank_paths" in b]
if not cand:
    sys.exit(f"ERROR: no code block with rank_paths among {len(blocks)} block(s). Do NOT edit anything; send response.md to the assistant.")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(cand[0].replace("\r\n", "\n"), encoding="utf-8", newline="\n")
print(f"saved {out} ({len(cand[0].splitlines())} lines); blocks with rank_paths: {len(cand)}; used the FIRST one")