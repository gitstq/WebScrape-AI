# 🚀 WebScrape-AI

<p align="center">
  <strong>智能网页内容抓取与 Markdown 转换工具 - 专为 LLM 优化</strong>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.zh-TW.md">繁體中文</a> |
  <a href="README.md">English</a>
</p>

<p align="center">
  <a href="https://github.com/gitstq/WebScrape-AI/releases">
    <img src="https://img.shields.io/github/v/release/gitstq/WebScrape-AI?color=blue" alt="Release">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/github/license/gitstq/WebScrape-AI?color=green" alt="License">
  </a>
  <a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python">
  </a>
  <a href="https://github.com/gitstq/WebScrape-AI/stargazers">
    <img src="https://img.shields.io/github/stars/gitstq/WebScrape-AI?style=social" alt="Stars">
  </a>
</p>

---

## 🎉 什么是 WebScrape-AI？

**WebScrape-AI** 是一个强大且轻量的 Python 库，专门用于从网页提取干净、结构化的内容，并将其转换为 **LLM 友好的 Markdown 格式**。无论您是在构建 AI 应用、训练语言模型，还是仅仅需要程序化地处理网页内容，WebScrape-AI 都能让这一切变得轻松简单。

### 💡 为什么选择 WebScrape-AI？

- **🤖 LLM 优化**：输出格式专门针对大型语言模型设计
- **⚡ 高性能**：支持异步批量处理数千个 URL
- **🎯 智能提取**：自动检测并提取主要内容，去除广告和杂乱信息
- **📊 丰富元数据**：提取 Open Graph、Twitter Cards 和页面元数据
- **🔧 开发者友好**：简洁的 API，完整的类型提示

---

## ✨ 核心特性

| 特性 | 描述 | 状态 |
|---------|-------------|--------|
| 📝 **智能 Markdown 转换** | 高质量 HTML 转 Markdown，保留格式 | ✅ |
| 🧠 **AI 内容提取** | 使用多种策略进行智能文章检测 | ✅ |
| 📋 **表格提取** | 将 HTML 表格转换为 Markdown 格式 | ✅ |
| 🖼️ **图片与链接检测** | 提取所有媒体和引用 | ✅ |
| 📊 **元数据提取** | OG 标签、Twitter Cards、发布日期 | ✅ |
| ⚡ **异步批量处理** | 并发抓取多个 URL | ✅ |
| 🖥️ **精美 CLI** | 带有进度指示器的丰富终端界面 | ✅ |
| 🔒 **速率限制** | 内置请求节流功能 | ✅ |

---

## 🚀 快速开始

### 安装

```bash
# 从 PyPI 安装（推荐）
pip install webscrape-ai

# 或从源码安装
git clone https://github.com/gitstq/WebScrape-AI.git
cd WebScrape-AI
pip install -e .
```

### 基础用法

```python
from webscrape_ai import WebScraper

# 创建抓取器
scraper = WebScraper()

# 抓取 URL
result = scraper.scrape("https://zh.wikipedia.org/wiki/网络爬虫")

# 访问结果
print(result.markdown)           # Markdown 内容
print(result.metadata.title)     # 页面标题
print(len(result.links))         # 找到的链接数量
print(len(result.images))        # 找到的图片数量
```

### CLI 用法

```bash
# 抓取单个 URL
webscrape-ai scrape https://example.com

# 保存到文件
webscrape-ai scrape https://example.com -o output.md

# 获取页面元数据
webscrape-ai info https://example.com

# 从文件批量抓取
webscrape-ai batch urls.txt -o ./output
```

---

## 📖 详细使用指南

### Python API

#### 基础抓取

```python
from webscrape_ai import WebScraper, ScrapeOptions

# 使用默认选项
scraper = WebScraper()
result = scraper.scrape("https://example.com")

# 使用自定义选项
options = ScrapeOptions(
    include_images=False,
    include_links=True,
    timeout=60,
    user_agent="MyBot/1.0"
)
scraper = WebScraper(options)
result = scraper.scrape("https://example.com")
```

#### 异步批量处理

```python
import asyncio
from webscrape_ai import AsyncWebScraper

async def main():
    urls = [
        "https://example.com/page1",
        "https://example.com/page2",
        "https://example.com/page3",
    ]
    
    async with AsyncWebScraper(max_concurrent=5) as scraper:
        results = await scraper.scrape_multiple(urls)
        
    for result in results:
        if result.success:
            print(f"✓ {result.url}: {len(result.markdown)} 字符")
        else:
            print(f"✗ {result.url}: {result.error_message}")

asyncio.run(main())
```

#### 提取表格

```python
from webscrape_ai import WebScraper

scraper = WebScraper()
result = scraper.scrape("https://zh.wikipedia.org/wiki/编程语言列表")

for i, table in enumerate(result.tables):
    print(f"表格 {i+1}:")
    print(f"  表头: {table.headers}")
    print(f"  行数: {len(table.rows)}")
```

### CLI 高级用法

```bash
# 带详细输出的抓取
webscrape-ai scrape https://example.com -v

# JSON 输出格式
webscrape-ai scrape https://example.com -f json -o data.json

# 自定义并发数的批量抓取
webscrape-ai batch urls.txt -c 10 -r 5.0 -o ./results

# 不抓取图片
webscrape-ai scrape https://example.com --no-images
```

---

## 💡 设计理念

### 我们为什么构建它

现有的网页抓取工具通常会产生混乱、非结构化的输出，需要大量后处理才能用于 LLM。WebScrape-AI 从一开始就以 AI 工作流为核心进行设计：

1. **干净输出**：无广告、导航栏或页脚杂乱信息
2. **结构化数据**：表格、列表和代码块格式正确
3. **丰富上下文**：元数据提取为 AI 处理提供有价值的上下文
4. **可扩展**：异步架构高效处理大规模抓取

### 技术选型

- **BeautifulSoup4 + lxml**：稳健的 HTML 解析
- **html2text**：高质量 Markdown 转换
- **trafilatura**：高级内容提取
- **Pydantic**：类型安全的数据模型
- **Rich**：精美的终端输出

---

## 📦 打包与部署

### 从源码构建

```bash
# 克隆仓库
git clone https://github.com/gitstq/WebScrape-AI.git
cd WebScrape-AI

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows 使用: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 开发模式安装
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v
```

### 发布到 PyPI

```bash
# 构建分发包
python -m build

# 上传到 PyPI
python -m twine upload dist/*
```

---

## 🤝 贡献指南

我们欢迎贡献！详情请参阅我们的 [贡献指南](CONTRIBUTING.md)。

### 开发环境设置

```bash
# Fork 并克隆
git clone https://github.com/YOUR_USERNAME/WebScrape-AI.git
cd WebScrape-AI

# 安装开发依赖
pip install -e ".[dev]"

# 安装 pre-commit 钩子
pre-commit install

# 运行测试
pytest tests/ -v --cov=webscrape_ai
```

### 报告问题

- 🐛 **Bug 报告**: [提交 Issue](https://github.com/gitstq/WebScrape-AI/issues/new?template=bug_report.md)
- 💡 **功能请求**: [提交 Issue](https://github.com/gitstq/WebScrape-AI/issues/new?template=feature_request.md)
- 📖 **文档**: [提交 Issue](https://github.com/gitstq/WebScrape-AI/issues/new)

---

## 📄 开源协议

本项目采用 **MIT 协议** 开源 - 详见 [LICENSE](LICENSE) 文件。

---

## 🙏 致谢

- 灵感来自 [crawl4ai](https://github.com/unclecode/crawl4ai) 和其他优秀的网页抓取工具
- 为 AI 社区用 ❤️ 构建

---

<p align="center">
  <strong>⭐ 如果这个项目对您有用，请在 GitHub 上给我们点个 Star！</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/WebScrape-AI">GitHub</a> •
  <a href="https://github.com/gitstq/WebScrape-AI/issues">Issues</a> •
  <a href="https://github.com/gitstq/WebScrape-AI/releases">Releases</a>
</p>
