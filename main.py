import argparse
import pandas as pd
from scraper import scrape_book_details  # ✅ Changed to import the single-page scraper
from processor import process_review
from llm_client import analyze_review

OUTPUT_FILE = "reviews_output.csv"


def process_single_review(review: dict) -> dict:
    """
    Process one review:
    - chunk text
    - analyze each chunk
    - aggregate results
    """
    text = review.get("review_text", "")

    chunks = process_review(text)

    sentiments = []
    summaries = []

    for chunk in chunks:
        try:
            result = analyze_review(chunk)
            sentiments.append(result["sentiment"])
            summaries.append(result["summary"])
        except Exception as e:
            print(f"⚠️ LLM failed for chunk: {e}")
            continue

    # Simple aggregation strategy
    final_sentiment = sentiments[0] if sentiments else "Unknown"
    final_summary = " ".join(summaries)

    return {
        **review,
        "final_sentiment": final_sentiment,
        "final_summary": final_summary
    }


def main():
    # ✅ Set up argument parser to accept a URL from the command line
    parser = argparse.ArgumentParser(description="Scrape and analyze product reviews using LLMs.")
    parser.add_argument(
        "--url", 
        type=str, 
        required=True, 
        help="The URL of the product page to scrape (e.g., http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html)"
    )
    args = parser.parse_args()

    target_url = args.url
    print(f"🚀 Starting pipeline for URL: {target_url}")

    # Step 1: Scrape the specific URL provided by the user
    try:
        print("Fetching product data...")
        # Get the dictionary for the single book
        data = scrape_book_details(target_url) 
        
        # Wrap it in a list so the rest of your pipeline loop works seamlessly
        reviews_data = [data]
        print("✅ Successfully scraped product data.")
    except Exception as e:
        print(f"❌ Scraping failed: {e}")
        return

    processed_data = []

    # Step 2: Process + LLM
    for i, review in enumerate(reviews_data):
        print("Processing review text and calling LLM...")
        try:
            processed = process_single_review(review)
            processed_data.append(processed)
            print(f"✅ LLM Analysis complete. Sentiment: {processed['final_sentiment']}")
        except Exception as e:
            print(f"⚠️ Failed processing review: {e}")
            continue

    # Step 3: Save to CSV
    try:
        if processed_data:
            df = pd.DataFrame(processed_data)
            df.to_csv(OUTPUT_FILE, index=False)
            print(f"✅ Data saved successfully to {OUTPUT_FILE}")
        else:
            print("⚠️ No data to save.")
    except Exception as e:
        print(f"❌ Failed to save CSV: {e}")


if __name__ == "__main__":
    main()