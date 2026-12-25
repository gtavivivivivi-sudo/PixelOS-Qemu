<p align="center"><img src="docs/logo.svg" width="200" alt="PixelOS QEMU logo"></p>

<h1 align="center">PixelOS QEMU</h1>

<p align="center">An experimental, unofficial build of PixelOS (Android 17) for x86-64 virtual machines.<br>
<a href="https://gtavivivivivi-sudo.github.io/PixelOS-Qemu/">Website (EN / RU)</a></p>

> [!WARNING]
> **This is an independent hobby project.** It is not affiliated with, endorsed or supported by the PixelOS team, Google, the Android Open Source Project, QEMU or GitHub. All names and trademarks belong to their owners. Do not report problems with this build to PixelOS. Use at your own risk.
>
> **Это независимый любительский проект.** Он не связан ни с командой PixelOS, ни с Google, AOSP, QEMU или GitHub. Используйте на свой риск.

## Status

Work in progress. **There are no downloadable images yet.**

## How it works

The `pixelos-build` workflow runs on free GitHub Actions runners in five stages:

1. Tree analysis
2. Native libraries
3. Framework
4. System apps
5. Glue: `system`, `system_ext` and `product` images

Source: PixelOS `seventeen-qpr2`. Virtual hardware: Cuttlefish x86-64. The product definition is in [`device/darker/cf`](device/darker/cf).

## Running the build

Open **Actions → pixelos-build → Run workflow**. If all stages succeed, the images are in the `pixelos-images` artifact.

## По-русски

Экспериментальная сборка PixelOS на Android 17 для виртуальных машин x86-64. Работа ещё идёт, готовых образов нет.

## License

The scripts and files written for this repository are under the [Apache License 2.0](LICENSE). PixelOS, AOSP, Google apps and other downloaded components keep their own licenses and are not covered by it. Copyright 2026 DarkerStudios.
