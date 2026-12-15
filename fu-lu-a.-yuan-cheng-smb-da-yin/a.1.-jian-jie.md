# A.1.简介

本文介绍如何从 NetBSD 机器打印到连接在 MS Windows 机器（或其他通过 SMB 共享打印机的机器）上的打印机。

下述设置已使用多年，用于从 NetBSD 机器向连接在 MS Windows PC 上的 HP Laserjet 4L 打印 PostScript 文档。它同时演示了两件事：1）调用 GhostScript 把 PS 输出转换为非 PS 打印机（此处为 HP-PCL）能理解的内容；2）配置 **/etc/printcap**，使 lpr 打印的内容送往支持 SMB 的远程打印机。
