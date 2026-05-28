# 🚀 WebScrape-AI

<p align="center">
  <strong>智能網頁內容抓取與 Markdown 轉換工具 - 專為 LLM 優化</strong>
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

## 🎉 什麼是 WebScrape-AI？

**WebScrape-AI** 是一個強大且輕量的 Python 函式庫，專門用於從網頁提取乾淨、結構化的內容，並將其轉換為 **LLM 友好的 Markdown 格式**。無論您是在構建 AI 應用、訓練語言模型，還是僅僅需要程序化地處理網頁內容，WebScrape-AI 都能讓這一切變得輕鬆簡單。

### 💡 為什麼選擇 WebScrape-AI？

- **🤖 LLM 優化**：輸出格式專門針對大型語言模型設計
- **⚡ 高效能**：支援異步批次處理數千個 URL
- **🎯 智能提取**：自動檢測並提取主要內容，去除廣告和雜亂資訊
- **📊 豐富元數據**：提取 Open Graph、Twitter Cards 和頁面元數據
- **🔧 開發者友好**：簡潔的 API，完整的類型提示

---

## ✨ 核心特性

| 特性 | 描述 | 狀態 |
|---------|-------------|--------|
| 📝 **智能 Markdown 轉換** | 高品質 HTML 轉 Markdown，保留格式 | ✅ |
| 🧠 **AI 內容提取** | 使用多種策略進行智能文章檢測 | ✅ |
| 📋 **表格提取** | 將 HTML 表格轉換為 Markdown 格式 | ✅ |
| 🖼️ **圖片與連結檢測** | 提取所有媒體和引用 | ✅ |
| 📊 **元數據提取** | OG 標籤、Twitter Cards、發布日期 | ✅ |
| ⚡ **異步批次處理** | 並發抓取多個 URL | ✅ |
| 🖥️ **精美 CLI** | 帶有進度指示器的豐富終端介面 | ✅ |
| 🔒 **速率限制** | 內建請求節流功能 | ✅ |

---

## 🚀 快速開始

### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install webscrape-ai

# 或從原始碼安裝
git clone https://github.com/gitstq/WebScrape-AI.git
cd WebScrape-AI
pip install -e .
```

### 基礎用法

```python
from webscrape_ai import WebScraper

# 建立抓取器
scraper = WebScraper()

# 抓取 URL
result = scraper.scrape("https://zh.wikipedia.org/wiki/網路爬蟲")

# 存取結果
print(result.markdown)           # Markdown 內容
print(result.metadata.title)     # 頁面標題
print(len(result.links))         # 找到的連結數量
print(len(result.images))        # 找到的圖片數量
```

### CLI 用法

```bash
# 抓取單個 URL
webscrape-ai scrape https://example.com

# 儲存到檔案
webscrape-ai scrape https://example.com -o output.md

# 獲取頁面元數據
webscrape-ai info https://example.com

# 從檔案批次抓取
webscrape-ai batch urls.txt -o ./output
```

---

## 📖 詳細使用指南

### Python API

#### 基礎抓取

```python
from webscrape_ai import WebScraper, ScrapeOptions

# 使用預設選項
scraper = WebScraper()
result = scraper.scrape("https://example.com")

# 使用自訂選項
options = ScrapeOptions(
    include_images=False,
    include_links=True,
    timeout=60,
    user_agent="MyBot/1.0"
)
scraper = WebScraper(options)
result = scraper.scrape("https://example.com")
```

#### 異步批次處理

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
            print(f"✓ {result.url}: {len(result.markdown)} 字元")
        else:
            print(f"✗ {result.url}: {result.error_message}")

asyncio.run(main())
```

#### 提取表格

```python
from webscrape_ai import WebScraper

scraper = WebScraper()
result = scraper.scrape("https://zh.wikipedia.org/wiki/程式語言列表")

for i, table in enumerate(result.tables):
    print(f"表格 {i+1}:")
    print(f"  表頭: {table.headers}")
    print(f"  列數: {len(table.rows)}")
```

### CLI 進階用法

```bash
# 帶詳細輸出的抓取
webscrape-ai scrape https://example.com -v

# JSON 輸出格式
webscrape-ai scrape https://example.com -f json -o data.json

# 自訂並發數的批次抓取
webscrape-ai batch urls.txt -c 10 -r 5.0 -o ./results

# 不抓取圖片
webscrape-ai scrape https://example.com --no-images
```

---

## 💡 設計理念

### 我們為什麼構建它

現有的網頁抓取工具通常會產生混亂、非結構化的輸出，需要大量後處理才能用於 LLM。WebScrape-AI 從一開始就以 AI 工作流為核心進行設計：

1. **乾淨輸出**：無廣告、導航欄或頁腳雜亂資訊
2. **結構化數據**：表格、列表和程式碼塊格式正確
3. **豐富上下文**：元數據提取為 AI 處理提供有價值的上下文
4. **可擴展**：異步架構高效處理大規模抓取

### 技術選型

- **BeautifulSoup4 + lxml**：穩健的 HTML 解析
- **html2text**：高品質 Markdown 轉換
- **trafilatura**：高級內容提取
- **Pydantic**：類型安全的數據模型
- **Rich**：精美的終端輸出

---

## 📦 打包與部署

### 從原始碼構建

```bash
# 克隆倉庫
git clone https://github.com/gitstq/WebScrape-AI.git
cd WebScrape-AI

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Windows 使用: venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt

# 開發模式安裝
pip install -e ".[dev]"

# 執行測試
pytest tests/ -v
```

### 發布到 PyPI

```bash
# 構建分發包
python -m build

# 上傳到 PyPI
python -m twine upload dist/*
```

---

## 🤝 貢獻指南

我們歡迎貢獻！詳情請參閱我們的 [貢獻指南](CONTRIBUTING.md)。

### 開發環境設定

```bash
# Fork 並克隆
git clone https://github.com/YOUR_USERNAME/WebScrape-AI.git
cd WebScrape-AI

# 安裝開發依賴
pip install -e ".[dev]"

# 安裝 pre-commit 鉤子
pre-commit install

# 執行測試
pytest tests/ -v --cov=webscrape_ai
```

### 報告問題

- 🐛 **Bug 報告**: [提交 Issue](https://github.com/gitstq/WebScrape-AI/issues/new?template=bug_report.md)
- 💡 **功能請求**: [提交 Issue](https://github.com/gitstq/WebScrape-AI/issues/new?template=feature_request.md)
- 📖 **文件**: [提交 Issue](https://github.com/gitstq/WebScrape-AI/issues/new)

---

## 📄 開源協議

本專案採用 **MIT 協議** 開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

## 🙏 致謝

- 靈感來自 [crawl4ai](https://github.com/unclecode/crawl4ai) 和其他優秀的網頁抓取工具
- 為 AI 社群用 ❤️ 構建

---

<p align="center">
  <strong>⭐ 如果這個專案對您有用，請在 GitHub 上給我們點個 Star！</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/WebScrape-AI">GitHub</a> •
  <a href="https://github.com/gitstq/WebScrape-AI/issues">Issues</a> •
  <a href="https://github.com/gitstq/WebScrape-AI/releases">Releases</a>
</p>
