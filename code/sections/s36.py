"""Section 36: Too Big for Memory, Too Many Threads (listings from the guide)."""
import heapq
import tempfile

def sort_big_file(lines, chunk_size, out):
    """Sort lines (each ending in a newline), holding about chunk_size at a time."""
    runs = []
    chunk = []
    def flush():
        run = tempfile.TemporaryFile("w+")
        run.writelines(sorted(chunk))
        run.seek(0)
        runs.append(run)
        chunk.clear()
    for line in lines:
        chunk.append(line)
        if len(chunk) == chunk_size:
            flush()
    if chunk:
        flush()
    out.writelines(heapq.merge(*runs))
    for run in runs:
        run.close()
    return len(runs)

with tempfile.TemporaryFile("w+") as out:
    lines = (f"{i * 7919 % 10_007:05d}\n" for i in range(10_007))
    runs = sort_big_file(lines, 1_000, out)
    out.seek(0)
    result = out.read().split()
print(runs, "runs;", result[:3], result == sorted(result), len(result))
