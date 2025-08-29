# Amazon Product Scraper

Amazon Product Scraper is a Python script designed to **search and collect product information from Amazon**, including price, rating, reviews, and product details.
It works via CLI (command line interface) and prints the results in a structured format.

---

## ✨ Features

* Search for products on Amazon
* Minimum and maximum price filters
* Fetch a specific number of products (e.g., 10, 20, 50)
* Collect product details:

  * Title
  * Price
  * Rating
  * Number of reviews
  * ASIN code
  * Product URL
* User-friendly output format (table-like display)
* Simple retry mechanism with random `User-Agent` to reduce blocking

## 🛠 Technologies Used

* Python 3.7+
* Requests
* BeautifulSoup4
* lxml

---

## 📦 Installation

Clone the repository:

```bash
git clone https://github.com/Falorenthebad/amazon-product-scraper.git
cd amazon-product-scraper
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

---

## ▶️ Usage

Run the script:

```bash
python amazon_product_scraper.py
```

You will be prompted to enter the following information:

1. **Search item:** Product to search (e.g., *laptop*)
2. **Min price USD (Optional):** Minimum price filter (optional)
3. **Max price USD (Optional):** Maximum price filter (optional)
4. **How many items to fetch (Default 10):** Number of products to fetch (e.g., *20*)

Example usage:

```
Search item: Wireless Headphones
Min price USD (Optional): 15
Max price USD (Optional): 50
How many items to fetch (Default 10): 3
```

Example output:

```
════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
                                            RESULTS (showing up to 3 items)
════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
01 | Soundcore Anker Life Q20 Hybrid Active Noise Cancelling Headphones, Wireless Over Ear Bluetooth Headphones, 60H Playtime, Hi-Res Audio, Deep Bass, Foam Ear Cups, Travel, Office, USB-C Charging
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
Price   : $20.00
Rating  : 4.5/5
Reviews : 89,846
ASIN    : B0DLKB5V35
URL     : https://www.amazon.com/Soundcore-Cancelling-Headphones-Wireless-Bluetooth/dp/B0DLKB5V35/ref=sr_1_1
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
02 | Uliptz Wireless Bluetooth Headphones, 65H Playtime, 6 EQ Sound Modes, HiFi Stereo Over Ear Headphones with Microphone, Foldable Lightweight Bluetooth 5.3 Headphone for Travel/Office/Cellphone/PC
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
Price   : $14.99
Rating  : 4.5/5
Reviews : 12,178
ASIN    : B09NNBBY8F
URL     : https://www.amazon.com/Uliptz-Bluetooth-Headphones-Microphone-Lightweight/dp/B09NNBBY8F/ref=sr_1_2
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
03 | Soundcore by Anker P20i True Wireless Earbuds, 10mm Drivers with Big Bass, Bluetooth 5.3, 30H Long Playtime, Water-Resistant, 2 Mics for AI Clear Calls, 22 Preset EQs, Customization via App
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
Price   : $19.99
Rating  : 4.4/5
Reviews : 72,980
ASIN    : B0BTYCRJSS
URL     : https://www.amazon.com/Soundcore-Wireless-Bluetooth-Water-Resistant-Customization/dp/B0BTYCRJSS/ref=sr_1_3
────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
                                                      End of list
════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
```