
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import sqlite3


# --------------------------------------------------
# 1. WEB SCRAPING FUNCTION
# --------------------------------------------------

def scrape_books(pages=10):

    # Website URL
    base_url = "https://books.toscrape.com/catalogue/page-{}.html"

    # Store all scraped books
    all_books = []

    # Visit each page
    for page in range(1, pages + 1):

        print(f"Scraping page {page}/{pages}...")

        url = base_url.format(page)

        try:
            # Send HTTP GET request
            res = requests.get(url)

            # Check for HTTP errors
            res.raise_for_status()

        except requests.exceptions.RequestException as e:

            print(f"Failed to fetch page {page}: {e}")
            continue

        # Parse HTML content
        soup = BeautifulSoup(res.text, 'html.parser')

        # Find all book containers
        books = soup.select('article.product_pod')

        # Extract information from each book
        for book in books:

            title = book.h3.a['title']

            price_text = book.select_one('p.price_color').text

            price = float(
                price_text.replace('Â', '').replace('£', '').strip()
            )

            availability = book.select_one(
                'p.instock.availability'
            ).text.strip()

            rating_word = book.select_one(
                'p.star-rating'
            )['class'][1]

            rating = [
                'Zero', 'One', 'Two', 'Three', 'Four', 'Five'
            ].index(rating_word)

            # Convert relative image path into full URL
            image_rel_url = book.select_one('img')['src']

            image_url = (
                "https://books.toscrape.com/"
                + image_rel_url.replace('../', '')
            )

            # Add book details to list
            all_books.append({
                'Title': title,
                'Price': price,
                'Availability': availability,
                'Rating': rating,
                'Image_URL': image_url
            })

        # Wait before requesting the next page
        time.sleep(2)

    # Convert collected records into DataFrame
    return pd.DataFrame(all_books)


# --------------------------------------------------
# 2. MAIN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":

    print("Starting scraping for all 10 pages...")

    # Step 1: Run scraper and create DataFrame
    df = scrape_books(pages=10)

    # Step 2: Save data into CSV file
    df.to_csv("books.csv", index=False)

    # Step 3: Connect to SQLite database
    conn = sqlite3.connect("books.db")

    # Step 4: Insert DataFrame into SQL table
    df.to_sql(
        "books",
        conn,
        if_exists="replace",
        index=False
    )

    # Step 5: Close database connection
    conn.close()

    print(
        f"Done! {len(df)} books saved to CSV and SQLite database."
    )
