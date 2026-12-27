# ShizuSU 中文模块仓库

适用于 MMRL 的第三方兼容索引。[数据来源 ShizuSU-Modules](https://github.com/qianyumeng0228/ShizuSU-Modules)。模块归各自作者所有，仓库只存放索引和构建所需的文件。

## 在 MMRL 中使用

打开「仓库」，点右上角的「＋」。如果输入栏已经显示 `https://`，从 `raw.githubusercontent.com` 开始填写即可。

**中文专区** 直接显示有中文简介的条目，适合日常浏览。

```text
https://raw.githubusercontent.com/hasu6969/shizusu-mmrl-index/main/zh/
```

**完整仓库** 同时提供中文和其他语言的条目，包含中文专区的全部内容。

```text
https://raw.githubusercontent.com/hasu6969/shizusu-mmrl-index/main/
```

也可以在「ShizuSU 中文模块仓库」里搜索 `category:中文简介`。目录保留原文，将含汉字且未检测到日文假名的简介标为「中文简介」。语言判断可能有误，英文条目没有自动翻译。

## 数据与限制

- [上游索引](https://qianyumeng0228.github.io/ShizuSU-Modules/json/modules.json)有些条目缺少 MMRL 要求的 `track.type`。构建时为直链 ZIP 补上 `ONLINE_ZIP`，保留版本号、原始下载地址和来源信息。
- 只收录有公开 GitHub ZIP 链接的启用条目。部分版本编码和文件大小在上游为零，更新提示可能不准确。索引不下载、检查或执行模块包，也不继承上游的已验证标识。
- 收录不代表适合当前设备。请在作者页面核对安卓版本、设备、架构、Root 框架以及安装要求。
- GitHub Actions 每天计划在北京时间 11 点 23 分运行，支持在 Actions 页面手动触发。遇到异常链接、重复 ID、时间回退或条目大幅减少时构建会失败，保留上次成功的目录。

在本机使用 Python 3.10 或更新版本运行 `python -m unittest -v` 和 `python sync.py` 即可复现。生成文件为[完整索引](json/modules.json)和[中文索引](zh/json/modules.json)。索引依据上游 [MIT 许可证](LICENSE) 分发，不改变各模块的授权条件。
