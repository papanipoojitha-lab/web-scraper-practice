import requests
from bs4 import BeautifulSoup
import csv
import time
from collections import Counter

# Website URL
url = "https://quotes.toscrape.com/"
quotes_data = []

print("Starting Web Scraper...\n")

try:
    while url:
        print("Scraping:", url)

        response = requests.get(url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Extract quotes
        quotes = soup.find_all("div", class_="quote")

        for item in quotes:
            quote = item.find("span", class_="text").text.strip()
            author = item.find("small", class_="author").text.strip()

            tags = [
                tag.text.strip()
                for tag in item.find_all("a", class_="tag")
            ]

            quotes_data.append({
                "quote": quote,
                "author": author,
                "tags": ", ".join(tags)
            })

        # Find next page
        next_page = soup.select_one("li.next a")

        if next_page:
            url = requests.compat.urljoin(
                url, next_page["href"]
            )
            time.sleep(1)
        else:
            url = None

except requests.exceptions.RequestException as error:
    print("Network Error:", error)

# Save data in CSV
if quotes_data:
    with open("quotes.csv", "w", newline="",
              encoding="utf-8-sig") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["quote", "author", "tags"]
        )

        writer.writeheader()
        writer.writerows(quotes_data)

    # Calculate facts
    authors = Counter(
        item["author"] for item in quotes_data
    )

    all_tags = []

    for item in quotes_data:
        all_tags.extend(
            item["tags"].split(", ")
        )

    print("\n--- SCRAPING COMPLETED ---")
    print("Total Quotes:", len(quotes_data))
    print("Most Common Author:", authors.most_common(1)[0])
    print("Most Common Tag:", Counter(all_tags).most_common(1)[0])
    print("Unique Authors:", len(authors))

    print("\nCSV file saved successfully!")

else:
    print("No data collected. Please try again.")