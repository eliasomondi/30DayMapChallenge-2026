import sys, os
from multiprocessing import Pool
import render
def job(i):
    p = f"frames/f{i:05d}.png"
    if not os.path.exists(p): render.frame(i).save(p, compress_level=1)
    return i
if __name__ == "__main__":
    with Pool(os.cpu_count()) as pool:
        for k, _ in enumerate(pool.imap_unordered(job, range(render.NFR), chunksize=8)):
            if k % 200 == 0: print(k, flush=True)
    print("done", render.NFR)
