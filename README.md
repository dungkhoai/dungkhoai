<picture>
  <source media="(max-width: 600px)" srcset="assets/card-mobile.svg">
  <img src="assets/card.svg" width="100%" alt="dungkhoai: 10 years of experience in mobile, web, backend and developer tools. Live GitHub stats, languages and commit activity.">
</picture>

Developer with 10 years of experience across **mobile, web, backend and developer tools**.

Lately I build open source tools that make it faster to see what an app really looks like, point at what is wrong, and check that it got fixed.

## [Remote Simulator](https://github.com/dungkhoai/remote-simulator)

[![Release](https://img.shields.io/github/v/release/dungkhoai/remote-simulator?label=release&color=0a6fd6)](https://github.com/dungkhoai/remote-simulator/releases/latest)
![Server](https://img.shields.io/badge/server-macOS%20%7C%20Linux-444)
![App](https://img.shields.io/badge/app-iOS%20%7C%20Android-444)

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/simulator-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/simulator-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/simulator-wide-dark.svg">
  <img src="assets/simulator-wide-light.svg" width="100%" alt="A phone controlling the iOS Simulator and Android Emulator running on a computer">
</picture>

Use the apps in your iOS Simulator and Android Emulator from the phone in your hand, on the same Wi-Fi or away from it. Measure layouts, record the screen, and circle a bug to save a report with its log.

**Rust** server · **SwiftUI** and **Jetpack Compose** apps

[Get started](https://github.com/dungkhoai/remote-simulator#quick-start) · [Download](https://github.com/dungkhoai/remote-simulator/releases/latest)

## [Meatro Flow](https://github.com/dungkhoai/meatro-flow)

[![Release](https://img.shields.io/github/v/release/dungkhoai/meatro-flow?label=release&color=0a6fd6)](https://github.com/dungkhoai/meatro-flow/releases/latest)
![Desktop](https://img.shields.io/badge/desktop-Linux%20%7C%20macOS%20%7C%20Windows-444)

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/meatro-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/meatro-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/meatro-wide-dark.svg">
  <img src="assets/meatro-wide-light.svg" width="100%" alt="A screen with a marked bug, and the same screen captured again after the fix">
</picture>

A map of every screen in an Android, iOS or web app, with real screenshots and the taps that lead to each one. Recapture any screen with one command, and compare it before and after a fix.

**Rust** · desktop app, CLI and web viewer · captures with [Maestro](https://maestro.dev)

[Learn more](https://github.com/dungkhoai/meatro-flow#readme) · [Download](https://github.com/dungkhoai/meatro-flow/releases/latest)

## [clean-my-mac](https://github.com/dungkhoai/clean-my-mac)

A [Claude Code](https://claude.com/claude-code) skill that clears the disk space developers lose to build output, dependencies, simulators and unused Docker images. It asks which projects you are still working on before it deletes anything.

---

Remote Simulator and Meatro Flow both have an [MCP](https://modelcontextprotocol.io) server, so a coding agent such as Claude Code can read the marked bugs and their screenshots directly. Both are in English and Vietnamese.
