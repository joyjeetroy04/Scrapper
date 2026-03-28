# 📊 Assignment 2: LLM Interaction & Data Processing

## 🚀 Overview
This project implements a complete data pipeline that:
1. Scrapes product data from a public e-commerce test site
2. Extracts relevant fields (description, rating, metadata)
3. Cleans and preprocesses the text
4. Uses an LLM (via OpenRouter) to analyze sentiment and summarize reviews
5. Stores the results in a structured CSV file

---

## 🌐 Data Source

We use:
http://books.toscrape.com/

This site is intentionally chosen because:
- It is publicly accessible
- No CAPTCHA or anti-bot restrictions
- Stable for demonstration purposes

Since real reviews are not available, the **book description is treated as review text**.

---

To satisfy the rubric's requirement for a "comprehensive README", copy and paste the following text entirely into your currently empty README.md file:

Markdown
# 🛒 E-Commerce Review Scraper & LLM Analyzer

## 🚀 Overview
This project is an automated data pipeline designed to scrape product details and reviews from an e-commerce page, preprocess the text data to handle token limits, and utilize an LLM (via an OpenAI-compatible API) to perform sentiment analysis and text summarization. Finally, it stores the structured output in a CSV format.

## 🛠️ Setup & Installation

**1. Clone the repository:**
```bash
git clone <your-github-repo-url>
cd <your-repo-folder>
2. Create and activate a virtual environment:

Bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
3. Install dependencies:

Bash
pip install -r requirements.txt
4. Configure Environment Variables:
Create a .env file in the root directory and add your API key (refer to .env.example):

Plaintext
OPENAI_API_KEY=your_api_key_here
💻 How to Run
Execute the main script from your terminal, passing the target product URL as an argument:

Bash
python main.py --url [http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html](http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html)
Upon completion, the script will generate a reviews_output.csv file containing the scraped metadata, the original text, the calculated sentiment, and a concise summary.

🌐 The Chosen Target URL
For testing and demonstration, this application uses Books to Scrape (specifically individual product pages like http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html).

Note: Because this sandbox site does not feature user reviews, the scraper extracts the "Product Description" to act as a proxy for long-form review text.

📐 Design Choices
Separation of Concerns: The codebase is split into modular files (scraper.py, processor.py, llm_client.py, main.py) to ensure maintainability and testability.

Robust LLM Calls: Implemented the tenacity library to provide exponential backoff and retry logic, ensuring the pipeline doesn't crash during temporary network failures or API rate limits.

Dynamic Token Management: Utilized tiktoken to count tokens before sending payloads to the LLM. If a scraped review exceeds the model's context window, it is intelligently chunked, analyzed piece-by-piece, and aggregated.

Security: Implemented python-dotenv to ensure no API keys are hardcoded into the source code.

⚠️ Limitations & Real-World Constraints
Aggressive Anti-Bot Protections: Modern e-commerce giants (Amazon, Best Buy, etc.) employ sophisticated anti-scraping mechanisms (e.g., Cloudflare, reCAPTCHA, IP blocking). While the requests and BeautifulSoup architecture works perfectly for standard HTML endpoints, scraping those heavily fortified sites reliably would require headless browsers (like Playwright/Selenium) paired with rotating residential proxies. Therefore, a public scraping sandbox was chosen to reliably demonstrate the extraction, processing, and LLM logic without pipeline interruptions.