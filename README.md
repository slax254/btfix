<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/vivobook-dark.png">
    <img src="assets/vivobook.png" alt="ASUS VivoBook" width="400">
  </picture>
</p>

# btfix

Makes the Linux `btusb` driver treat the Bluetooth adapter `13d3:3557`
(IMC Networks, Realtek chip) as a Realtek device.

## Supported laptops

What matters is the Bluetooth adapter, not the laptop model. Check yours:

```bash
lsusb -d 13d3:3557
```

If that prints nothing, this fix is not for your laptop. The same model can ship
with different wireless cards.

### Tested

| Laptop | Wireless card | Kernel |
|---|---|---|
| ASUS VivoBook X415EA (X1400EA) | Realtek RTL8821CE (Wi-Fi `10ec:c821`) | 6.18.68-1-MANJARO |

### Same adapter, not tested

Owners of these ASUS models have reported a `13d3:3557` adapter to
[linux-hardware.org](https://linux-hardware.org/?id=usb:13d3-3557) (checked
2026-12-30). The fix should apply to them, but nobody has confirmed it here.

| Series | Models |
|---|---|
| VivoBook E210 | E210KA, E210MA |
| VivoBook E410 | E410KA, E410MA |
| VivoBook E510 | E510KA, E510MA |
| VivoBook X415 | X415DA, X415EA, X415FA, X415JA, X415KA, X415MA |
| VivoBook X515 | X515DA, X515EA, X515EP, X515FA, X515JA, X515JP, X515MA, X515UA |
| VivoBook X543 / X705 | X543MA, X705MA |
| ASUS P1412 | P1412CEA |

The first letter varies by region and edition: an X515EA may be sold as F515EA,
X1500EA, F1500EA or R1500EA, for example.

## Why

The stock driver does not list this USB ID, so it runs the adapter as a generic
one and never loads Realtek's firmware. Kernels checked, none of which has the ID:
6.1.195, 6.6.165 and 6.18.68 (Manjaro).

## How it works

`build.py` takes the running kernel's own `btusb` module and:

1. changes one table entry from `13d3:3529` (a device this laptop does not have)
   to `13d3:3557`, keeping its Realtek and wideband speech flags;
2. removes the module signature, which the edit would invalidate;
3. writes the result to `btusb.ko` next to the script.

It stops without writing anything if the kernel already lists `13d3:3557`, or if
the table does not look as expected.

**Status:** working on kernel 6.18.68-1-MANJARO (tested 2026-12-30). The driver
loads `rtl8821c_fw.bin` (firmware version `0x75b8f098`) without errors, and a
Bluetooth audio device reconnects. Long-term stability has not been tested yet.

## Requirements

- Python 3 and `zstd`
- Secure Boot off, because the patched module is unsigned

## Build

```bash
python3 ~/btfix/build.py
```

## Test (lasts until reboot)

This disconnects Bluetooth devices. If loading fails, the stock driver is restored.

```bash
sudo rmmod btusb
sudo modprobe -a btrtl btintel btbcm btmtk
sudo insmod ~/btfix/btusb.ko enable_autosuspend=0 || sudo modprobe btusb
sudo dmesg | grep -iE 'RTL:|hci0' | tail
```

Success looks like `RTL:` lines that load `rtl_bt/rtl8821c_fw.bin` without errors.

`insmod` does not load dependencies, hence the `modprobe -a` line. It also
ignores `/etc/modprobe.d`, so `enable_autosuspend=0` is given by hand.

Undo:

```bash
sudo modprobe -r btusb
sudo modprobe btusb
```

If the adapter still misbehaves, power off fully: it can keep the loaded firmware
across a reboot.

## Install

Only after the test works:

```bash
sudo install -Dm644 ~/btfix/btusb.ko /usr/lib/modules/$(uname -r)/updates/btusb.ko
sudo depmod
```

Uninstall:

```bash
sudo rm /usr/lib/modules/$(uname -r)/updates/btusb.ko
sudo depmod
```

Reboot, or use the undo commands above, to switch to the stock driver.

## After a kernel update

Boot the new kernel, then build, test and install again. A `btusb.ko` only fits
the kernel version it was built from.

## Notes

- Loading an unsigned module marks the kernel as tainted.
- `btusb.ko` is not tracked in git; rebuild it with `build.py`.
- The lasting fix is adding `13d3:3557` to `btusb.c` in the upstream kernel.

## Credits

The [ASUS VivoBook wordmark](https://commons.wikimedia.org/wiki/File:ASUS_VivoBook_wordmark.png)
is from Wikimedia Commons, where it is listed as public domain; the dark-mode
version is recolored. ASUS and VivoBook are trademarks of ASUSTeK Computer Inc.
This project is not affiliated with or endorsed by ASUS.
