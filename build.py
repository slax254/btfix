"""Make a copy of this kernel's btusb driver that treats 13d3:3557 as Realtek.
It reuses the table slot of 13d3:3529 (a device this laptop does not have)."""
import os, re, struct, subprocess
rel = os.uname().release
src = f'/usr/lib/modules/{rel}/kernel/drivers/bluetooth/btusb.ko.zst'
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'btusb.ko')
d = bytearray(subprocess.check_output(['zstd', '-dcq', src]))
ent = lambda pid: struct.pack('<HHH', 3, 0x13d3, pid)
assert d.count(ent(0x3557)) == 0, 'This kernel already knows 13d3:3557: patch not needed'
assert d.count(ent(0x3529)) == 1, 'Table slot not found: not patching'
i = d.find(ent(0x3529))
info = struct.unpack_from('<Q', d, i + 24)[0]
real = [struct.unpack_from('<Q', d, m.start() + 24)[0]
        for m in re.finditer(re.escape(struct.pack('<HH', 3, 0x0bda)), bytes(d))]
assert info == 0x210000 and real and all(x & 0x10000 for x in real), 'Unexpected flags: not patching'
struct.pack_into('<H', d, i + 4, 0x3557)
m = b'~Module signature appended~\n'
if d.endswith(m):
    n = struct.unpack('>I', d[-len(m) - 4:-len(m)])[0]
    d = d[:-(len(m) + 12 + n)]
with open(out, 'wb') as f:
    f.write(d)
print('built', out, 'for', rel)
