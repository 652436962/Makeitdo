# arm64架构制作UBUNTU根文件系统

> **参考文档**：[制作UBUNTU根文件系统（x86_64版）](https://zaiqiang-dong.github.io/linux/filesystem/make-ubuntu-initrd/make-ubuntu-initrd.html)
> 本文在参考文档基础上，将架构改为 **arm64（aarch64）**，适用于 RK（Rockchip）等 ARM 平台。

### 1.概述


之前的文章我们介绍过根文件系统原理,但是我们使用的 rootfs 是根据busybox制作来出的，但是这个rootfs过于简单，还有很多功能是没有的，今天基于ubuntu提供的arm64 base包来制作一个比较完善的rootfs,具备apt install、systemd等功能。


### 2.制作


#### 2.1 获取基础包


从这里（[https://cdimage.ubuntu.com/ubuntu-base/releases/](https://cdimage.ubuntu.com/ubuntu-base/releases/)）,可以下载到各个版本的ubuntu base包，这里我用20.04.5为例，下载arm64架构的base包，通过下面的方式来下载：


```
wget https://cdimage.ubuntu.com/ubuntu-base/releases/20.04.5/release/ubuntu-base-20.04.5-base-arm64.tar.gz
```


之后解压到base目录：


```
mkdir base
tar -xvf ./ubuntu-base-20.04.5-base-arm64.tar.gz -C base
```


解压之后如所示，这就是最初的包，其实里面已经有很多功能，比如软件安装功能等等


```
ls ./base
bin  boot  dev  etc  home  lib  lib32  lib64  libx32  media  mnt  opt  proc  root  run  sbin  srv  sys  tmp  usr  var
```


#### 2.2 配置


1. 配置DNS,这里我们直接我电脑里的解析文件，我这边是ubuntu,DNS文件在/etc/resolv.conf


```
cp /etc/resolv.conf ./base/etc
```


1. 切换系统根目录 通过下面的指令就可以切换系统根目录到base目录


```
sudo chroot base /bin/bash
```


后面加 /bin/bash 是因为我使用的shell是zsh,而 base 包里本身不含有 zsh


这样我们就成功切换根目录，如下


```
root@M:/# ls
bin  boot  dev  etc  home  lib  lib32  lib64  libx32  media  mnt  opt  proc  root  run  sbin  srv  sys  tmp  usr  var
root@M:/#
```


之后执行apt update，准备安装软件


你可能会遇到如下错误


```
root@M:/# apt update
Get:1 http://archive.ubuntu.com/ubuntu focal InRelease [265 kB]
Get:2 http://security.ubuntu.com/ubuntu focal-security InRelease [109 kB]
Err:2 http://security.ubuntu.com/ubuntu focal-security InRelease
Couldn't create temporary file /tmp/apt.conf.HeoxFW for passing config to apt-key
Err:1 http://archive.ubuntu.com/ubuntu focal InRelease
Couldn't create temporary file /tmp/apt.conf.t765yW for passing config to apt-key
Get:3 http://archive.ubuntu.com/ubuntu focal-updates InRelease [114 kB]
Err:3 http://archive.ubuntu.com/ubuntu focal-updates InRelease
Couldn't create temporary file /tmp/apt.conf.I7juzX for passing config to apt-key
Get:4 http://archive.ubuntu.com/ubuntu focal-backports InRelease [101 kB]
Err:4 http://archive.ubuntu.com/ubuntu focal-backports InRelease
Couldn't create temporary file /tmp/apt.conf.oD5jt5 for passing config to apt-key
Reading package lists... Done
W: GPG error: http://security.ubuntu.com/ubuntu focal-security InRelease: Couldn't create temporary file /tmp/apt.conf.HeoxFW for passing config to apt-key
E: The repository 'http://security.ubuntu.com/ubuntu focal-security InRelease' is not signed.
N: Updating from such a repository can't be done securely, and is therefore disabled by default.
N: See apt-secure(8) manpage for repository creation and user configuration details.
W: GPG error: http://archive.ubuntu.com/ubuntu focal InRelease: Couldn't create temporary file /tmp/apt.conf.t765yW for passing config to apt-key
E: The repository 'http://archive.ubuntu.com/ubuntu focal InRelease' is not signed.
N: Updating from such a repository can't be done securely, and is therefore disabled by default.
N: See apt-secure(8) manpage for repository creation and user configuration details.
W: GPG error: http://archive.ubuntu.com/ubuntu focal-updates InRelease: Couldn't create temporary file /tmp/apt.conf.I7juzX for passing config to apt-key
E: The repository 'http://archive.ubuntu.com/ubuntu focal-updates InRelease' is not signed.
N: Updating from such a repository can't be done securely, and is therefore disabled by default.
N: See apt-secure(8) manpage for repository creation and user configuration details.
W: GPG error: http://archive.ubuntu.com/ubuntu focal-backports InRelease: Couldn't create temporary file /tmp/apt.conf.oD5jt5 for passing config to apt-key
E: The repository 'http://archive.ubuntu.com/ubuntu focal-backports InRelease' is not signed.
N: Updating from such a repository can't be done securely, and is therefore disabled by default.
N: See apt-secure(8) manpage for repository creation and user configuration details.
```


这个错误是因为，当前根目录下的tmp目录不可写的原因，通过chmod 777 ./tmp就可以解决。


之后你可能会遇到如下问题


```
root@M:/# apt update
0% [Waiting for headers] [Waiting for headers]^C
root@M:/#
```


就是一真卡在这里不动，通过rm /var/lib/apt/lists/* -rf来解决。解决如上问题就可以apt update,之后就可以安装需要的软件了

1. 安装软件


下面的软件一般是系统基础软件，还有一些是网络相关的软件


```
# 这个是为了在安装tzdata,避免交互
export DEBIAN_FRONTEND=noninteractive

# 执行更新
apt update
apt -y upgrade

apt install -y sudo
apt install -y systemd systemd-sysv
apt install -y linux-base
apt install -y util-linux
apt install -y expect
apt install -y gdisk parted u-boot-tools
apt install -y file
apt install -y findutils
apt install -y net-tools
apt install -y network-manager
apt install -y iproute2
apt install -y isc-dhcp-client
apt install -y ethtool
apt install -y ntp
apt install -y wireless-tools
apt install -y dhcpcd5
apt install -y resolvconf
apt install -y avahi-utils
apt install -y iw
```

1. 配置用户


```
passwd root
```


当然也可以通过下面的指令来避免交互


```
echo "passwd" | passwd --stdin root
```


这里我只配置的root用户，你也可以配置其他的一些普通用户。

1. 其他配置


```
rm -rf /etc/hosts /etc/hostname
touch /etc/hosts /etc/hostname

cat <<-EOF > /etc/hostname
$HOSTNAME
EOF

cat <<-EOF > /etc/hosts
127.0.0.1 localhost
127.0.1.1 $HOSTNAME
# The following lines are desirable for IPv6 capable hosts
#::1     localhost ip6-localhost ip6-loopback
#fe00::0 ip6-localnet
#ff00::0 ip6-mcastprefix
#ff02::1 ip6-allnodes
#ff02::2 ip6-allrouters
EOF

chown root:root /usr/bin/sudo
chmod 4755 /usr/bin/sudo
```

1. 打包rootfs.img


通过下面的指令，我们就可以将前面制作的rootfs放到rootfs.img中。


```
rootfssize=1024M
rootfsimg=rootfs.img
rootfstmp=rtmp

# 创建img文件
if [ -f  $rootfsimg ];then
rm -rf $rootfsimg
fi
dd if=/dev/zero of=$rootfsimg bs=$rootfssize count=2 status=progress
if [ -d  $rootfstmp ];then
rm -rf $rootfstmp
fi
# 创建临时挂载目录
mkdir $rootfstmp

mkfs.ext4 $rootfsimg

# 挂载img
mount -t ext4 $rootfsimg $rootfstmp

# 复制文件到
cp -rf ./base/* $rootfstmp

umount $rootfstmp
```


### 3. 测试


arm64架构下，PC主机上可以使用qemu-system-aarch64模拟virt机器来测试，命令和参数如下：


```
qemu-system-aarch64 \
-M virt -m 1024 -smp 1 \
-cpu cortex-a72 \
-kernel ./rk-build-out/arch/arm64/boot/Image \
-drive file=../rootfs/rootfs.img,if=none,format=raw,id=hd0 \
-device virtio-blk-device,drive=hd0 \
-nographic \
-netdev tap,ifname=tap0,script=no,downscript=no,id=m \
-device virtio-net-device,netdev=m \
-append "root=/dev/vda rw console=ttyAMA0 rootfstype=ext4"
```


根据你自己的环境修改你的参数配置,最好可以把它放到一个脚本中，因为这个命令实在是参数太多，方便修改,我这里放到setup-qemu.sh。其中：
- `-kernel` 指向编译好的arm64内核镜像 `Image`（Rockchip SDK 内核编译输出为 `arch/arm64/boot/Image`）
- `-M virt` 是 qemu 的 arm64 通用虚拟机器；若在你的 RK 板子上运行，则不需要 qemu，直接将 `rootfs.img` 烧写到板载 eMMC/SD 对应分区即可
- arm64 virt 机器下磁盘设备为 `/dev/vda`，串口控制台为 `ttyAMA0`
- 网络部分同样需要先建立 tap0 虚拟网卡，方式与参考文档一致：


```
sudo brctl addbr br0
sudo brctl addif br0 enp4s0
sudo ifconfig enp4s0 0
sudo dhclient br0
sudo ip tuntap add dev tap0 mode tap
sudo brctl addif br0 tap0
sudo ip link set dev tap0 up
sudo ifconfig tap0 192.168.122.123 netmask 192.168.122.255
```


其中enp4s0 是我的物理网卡，你修改成你自己的网卡,下面是测试的结果


**测试**


![测试](https://zaiqiang-dong.github.io/assets/test.4daac7ad.svg)


- 在视频最后会出现hostname login: qemu-system-aarch64: terminating on signal 15 from pid 228717 (/bin/zsh)这不是系统异常通过，而我从为了录制的需要，从另外一个终端kill掉了。


### 4. 小结


从上面的过程来看，制作一个基于ubuntu base（arm64）的包之后，我们几乎就拥有了一个相对完整的系统，即使一些工具没有，也可以通过apt install来安装，甚至你可以安装 DWM这种窗口管理系统，成为一个真正的系统。

对于 RK（Rockchip）平台，此 rootfs.img 即为烧写到板子的根文件系统镜像，配合 SDK 编译的内核（Image + dtb）与 u-boot 即可启动。


---
*参考文档：[制作UBUNTU根文件系统（x86_64版）](https://zaiqiang-dong.github.io/linux/filesystem/make-ubuntu-initrd/make-ubuntu-initrd.html)*
