#!/usr/bin/env python3
"""用 UTF-8 文件名标志打包目录（避免 Windows/解压工具出现乱码）。"""
import os
import sys
import zipfile


def zipdir(src, out):
    src = os.path.abspath(src)
    parent = os.path.dirname(src)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(src):
            dirs.sort()
            files.sort()
            for d in dirs:
                full = os.path.join(root, d)
                z.write(full, os.path.relpath(full, parent) + "/")
            for f in files:
                full = os.path.join(root, f)
                z.write(full, os.path.relpath(full, parent))
    print("wrote", out)


if __name__ == "__main__":
    zipdir(sys.argv[1], sys.argv[2])
