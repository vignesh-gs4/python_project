import requests

# 🔥 Paste your SerpAPI Key here
SERP_API_KEY = "0147c102b1211037db155584193419b78f7b931e5ad968c281715c2a49a7521b"

def serpapi_prices(product):
    url = "https://serpapi.com/search.json"

    params = {
        "engine": "google_shopping",
        "q": f'"{product}" buy online',
        "gl": "in",
        "hl": "en",
        "currency": "INR",
        "api_key": SERP_API_KEY
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status() # Raise error for bad responses
        data = response.json()
    except requests.RequestException:
        return []

    results = []

    if "shopping_results" in data:
        for item in data["shopping_results"]:

            store = item.get("source")
            price = item.get("price")
            title = item.get("title")
            image = item.get("thumbnail")
            link = item.get("link") or item.get("product_link")

            # ✅ Skip unrelated products
            if title and product.lower() not in title.lower():
                continue

            if store and price:
                # Convert price to integer for sorting
                price_num = price.replace("₹", "").replace(",", "").strip()
                try:
                    price_value = int(price_num)
                except ValueError:
                    price_value = None

                results.append({
                    "store": store,
                    "price": price,
                    "price_value": price_value,
                    "title": title,
                    "image": image,
                    "link": link
                })

    # ✅ Sort by Lowest Price First
    results = sorted(
        results,
        key=lambda x: x["price_value"] if x["price_value"] else 999999
    )

    return results
