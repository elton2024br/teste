"""Create an IPS patch and verify that applying it reconstructs the target."""

import hashlib
from pathlib import Path
import sys


MAX_SIZE = 0x1000000


def apply(source, patch):
    if not patch.startswith(b"PATCH"):
        raise ValueError("Invalid IPS header.")
    rebuilt = bytearray(source)
    cursor = 5
    while True:
        if cursor + 3 > len(patch):
            raise ValueError("Truncated IPS record.")
        marker = patch[cursor:cursor + 3]
        if marker == b"EOF":
            cursor += 3
            if cursor != len(patch):
                raise ValueError("Unexpected data after IPS EOF marker.")
            return bytes(rebuilt)
        if cursor + 5 > len(patch):
            raise ValueError("Truncated IPS record header.")
        offset = int.from_bytes(marker, "big")
        size = int.from_bytes(patch[cursor + 3:cursor + 5], "big")
        cursor += 5
        if size == 0:
            if cursor + 3 > len(patch):
                raise ValueError("Truncated IPS RLE record.")
            run_size = int.from_bytes(patch[cursor:cursor + 2], "big")
            value = patch[cursor + 2]
            cursor += 3
            if run_size == 0 or offset + run_size > len(rebuilt):
                raise ValueError("IPS RLE record exceeds target size.")
            rebuilt[offset:offset + run_size] = bytes([value]) * run_size
        else:
            if cursor + size > len(patch):
                raise ValueError("Truncated IPS payload.")
            if offset + size > len(rebuilt):
                raise ValueError("IPS record exceeds target size.")
            rebuilt[offset:offset + size] = patch[cursor:cursor + size]
            cursor += size

def create(source,target):
    if len(source)!=len(target) or len(target)>MAX_SIZE:
        raise ValueError('This tool requires equal sizes up to 16 MiB.')
    patch=bytearray(b'PATCH'); pos=0
    while pos<len(target):
        if source[pos]==target[pos]:pos+=1;continue
        start=pos
        if start==0x454f46:start-=1
        pos+=1
        while pos<len(target) and pos-start<65535 and source[pos]!=target[pos]:pos+=1
        payload=target[start:pos]
        patch+=start.to_bytes(3,'big')+len(payload).to_bytes(2,'big')+payload
    patch+=b'EOF'
    if apply(source, patch) != target:
        raise AssertionError('Patch verification failed')
    return bytes(patch)

if __name__=='__main__':
    source,target,out=map(Path,sys.argv[1:])
    result=create(source.read_bytes(),target.read_bytes());out.write_bytes(result)
    print(f'Patch verified: {len(result)} bytes; target SHA-1 {hashlib.sha1(target.read_bytes()).hexdigest()}')
