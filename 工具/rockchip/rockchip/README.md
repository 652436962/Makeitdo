# Rockchip 平台学习笔记

本目录收录 **Rockchip（RK）系列 ARM 平台** 的系统移植与根文件系统制作教程笔记，按目标系统分为两个子目录。

## 目录结构

```
rockchip/
├── deepin_rockchip/    # deepin 25 移植（RK3588 / 香橙派 5 Plus）
└── ubuntu_rockchip/    # Ubuntu 根文件系统制作（arm64 / amd64）
```

## deepin_rockchip — deepin 25 移植

| 文档 | 内容 |
| --- | --- |
| [适配-deepin-25-实操教程.md](deepin_rockchip/适配-deepin-25-实操教程.md) | RK3588 适配 deepin 25 全流程：两种构建方案、内核配置与多场景烧录指南 |
| [香橙派5Plus移植deepin 25教程.md](deepin_rockchip/香橙派5Plus移植deepin 25教程.md) | 在香橙派 5 Plus（RK3588）上移植 deepin 25：环境准备、系统构建、内核编译与桌面部署 |

## ubuntu_rockchip — Ubuntu 根文件系统制作

| 文档 | 内容 |
| --- | --- |
| [arm64架构制作UBUNTU根文件系统.md](ubuntu_rockchip/arm64架构制作UBUNTU根文件系统.md) | 基于 Ubuntu arm64 base 包制作完整 rootfs（含 apt、systemd），适用于 RK 等 ARM 平台 |
| [amd64架构制作UBUNTU根文件系统.md](ubuntu_rockchip/amd64架构制作UBUNTU根文件系统.md) | x86_64 版制作流程，作为 arm64 版的参考基础 |
| `ubuntu-base-20.04.5-base-arm64.tar.gz` | Ubuntu 20.04.5 arm64 官方 base 根文件系统（约 25 MB），arm64 教程所用基础包 |
