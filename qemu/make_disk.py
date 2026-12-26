#!/usr/bin/env python3
"""EXPERIMENTAL: turn Android build images into disk.img + kernel + initrd for plain QEMU.
Usage: python make_disk.py <folder with *.img> [out folder]"""
import os, struct, sys, uuid, zlib
src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else 'vm'; os.makedirs(out, exist_ok=True)
read = lambda n: open(os.path.join(src, n), 'rb').read()
up = lambda n, a: (n + a - 1) // a * a

def boot_parts(name):
    d = read(name); assert d[:8] == b'ANDROID!', name
    ks, rs = struct.unpack_from('<II', d, 8)
    r = 4096 + up(ks, 4096)
    return d[4096:4096 + ks], d[r:r + rs]

def vendor_boot():
    d = read('vendor_boot.img'); assert d[:8] == b'VNDRBOOT'
    ver, page = struct.unpack_from('<II', d, 8); assert ver == 4, 'need header v4'
    rs = struct.unpack_from('<I', d, 24)[0]
    cmd = d[28:2076].split(b'\0')[0].decode()
    hs, dtb = struct.unpack_from('<II', d, 2096)
    table, _, _, bc = struct.unpack_from('<IIII', d, 2112)
    off = up(hs, page); rd = d[off:off + rs]
    off += up(rs, page) + up(dtb, page) + up(table, page)
    return rd, cmd, d[off:off + bc]

kernel = boot_parts('boot.img')[0]
generic = boot_parts('init_boot.img')[1]
vrd, cmdline, bootconfig = vendor_boot()
extra = '''androidboot.hardware=cutf_cvm
androidboot.slot_suffix=_a
androidboot.force_normal_boot=1
androidboot.boot_devices=pci0000:00/0000:00:10.0
androidboot.verifiedbootstate=orange
androidboot.lcd_density=512
androidboot.setupwizard_mode=OPTIONAL
androidboot.qemu=0
androidboot.hardware.egl=mesa
androidboot.hardware.gralloc=minigbm
androidboot.hardware.hwcomposer=ranchu
androidboot.hardware.hwcomposer.display_finder_mode=drm
androidboot.cpuvulkan.version=0
'''
bc = bootconfig.rstrip(b'\0\n') + b'\n' + extra.encode() + b'\0'
rd = vrd + generic
bc += b'\0' * (-(len(rd) + len(bc)) % 4)
open(f'{out}/kernel', 'wb').write(kernel)
open(f'{out}/initrd', 'wb').write(rd + bc + struct.pack('<II', len(bc), sum(bc) & 0xffffffff) + b'#BOOTCONFIG\n')
open(f'{out}/cmdline.txt', 'w').write(f'console=ttyS0 bootconfig {cmdline}'.strip())

def write_image(path, f, at):
    """Copy a raw or Android sparse image to offset `at`; return its full size."""
    with open(path, 'rb') as s:
        h = s.read(28)
        if h[:4] != b'\x3a\xff\x26\xed':
            s.seek(0); f.seek(at)
            while b := s.read(1 << 24): f.write(b)
            return os.path.getsize(path)
        _, _, _, fhs, chs, blk, total, chunks, _ = struct.unpack('<IHHHHIIII', h)
        s.seek(fhs); pos = at
        for _ in range(chunks):
            typ, _, n, size = struct.unpack('<HHII', s.read(chs)[:12]); length = n * blk
            if typ == 0xCAC1:
                f.seek(pos); left = length
                while left: b = s.read(min(left, 1 << 24)); f.write(b); left -= len(b)
            elif typ == 0xCAC2:
                v = s.read(4)
                if v != b'\0' * 4:
                    f.seek(pos)
                    for i in range(0, length, 1 << 20): f.write(v * (min(1 << 20, length - i) // 4))
            elif typ == 0xCAC4: s.read(4)
            if typ != 0xCAC4: pos += length
        return total * blk

MB = 1 << 20
parts = [(n + '_a', n + '.img', 0) for n in ('boot', 'init_boot', 'vendor_boot', 'vbmeta', 'vbmeta_system')]
parts += [('super', 'super.img', 0), ('misc', None, MB), ('metadata', None, 64 * MB), ('frp', None, MB), ('userdata', None, 8192 * MB)]
entries, at = [], MB
with open(f'{out}/disk.img', 'wb') as f:
    for name, img, size in parts:
        if img: size = write_image(os.path.join(src, img), f, at)
        end = at + up(size, MB)
        entries.append(struct.pack('<16s16sQQQ72s', uuid.UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4').bytes_le,
            uuid.uuid4().bytes_le, at // 512, end // 512 - 1, 0, name.encode('utf-16le')))
        at = end
    sectors = (at + MB) // 512
    table = b''.join(entries).ljust(128 * 128, b'\0'); guid = uuid.uuid4().bytes_le
    def header(me, other, tab):
        h = struct.pack('<8sIIIIQQQQ16sQIII', b'EFI PART', 0x10000, 92, 0, 0, me, other, 34, sectors - 34, guid, tab, 128, 128, zlib.crc32(table))
        return h[:16] + struct.pack('<I', zlib.crc32(h)) + h[20:]
    f.seek(446); f.write(struct.pack('<B3sB3sII', 0, b'\0\2\0', 0xEE, b'\xff' * 3, 1, min(sectors - 1, 0xffffffff)))
    f.seek(510); f.write(b'\x55\xaa')
    f.seek(512); f.write(header(1, sectors - 1, 2)); f.seek(1024); f.write(table)
    f.seek((sectors - 33) * 512); f.write(table)
    f.seek((sectors - 1) * 512); f.write(header(sectors - 1, 1, sectors - 33).ljust(512, b'\0'))
print('done:', out)
