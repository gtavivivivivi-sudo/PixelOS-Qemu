# EXPERIMENTAL, not boot-tested. Usage: .\run.ps1 [-Vm vm] [-Mem 6144] [-Cpus 4]
param([string]$Vm = "vm", [int]$Mem = 6144, [int]$Cpus = 4)
$cmd = Get-Content "$Vm\cmdline.txt" -Raw
qemu-system-x86_64 -machine q35 -accel whpx,kernel-irqchip=off -accel tcg -cpu Nehalem -smp $Cpus -m $Mem `
  -kernel "$Vm\kernel" -initrd "$Vm\initrd" -append "$cmd" `
  -drive "file=$Vm\disk.img,format=raw,if=none,id=d0" -device virtio-blk-pci,drive=d0,bus=pcie.0,addr=0x10 `
  -device virtio-gpu-gl-pci,xres=720,yres=1560 -device virtio-tablet-pci -device virtio-keyboard-pci `
  -netdev user,id=n0 -device virtio-net-pci,netdev=n0 -display sdl,gl=on -serial mon:stdio
