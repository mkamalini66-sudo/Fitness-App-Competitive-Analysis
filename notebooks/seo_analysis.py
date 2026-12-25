
import requests
import pandas as pd
from bs4 import BeautifulSoup

websites = {
    "Nike Training Club": "https://www.nike.com/ntc-app",
    "Freeletics": "https://www.freeletics.com"
}

results = []

for app_name, url in websites.items():

    print("\nAnalyzing:", app_name)

    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=20
        )

        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.get_text(strip=True) if soup.title else "Not found"

        meta = soup.find("meta", attrs={"name": "description"})
        description = meta.get("content", "") if meta else "Not found"

        heading = soup.find("h1")
        h1 = heading.get_text(strip=True) if heading else "Not found"

        canonical_tag = soup.find("link", rel="canonical")
        canonical = canonical_tag.get("href", "") if canonical_tag else "Not found"

        results.append({
            "Application": app_name,
            "Website": url,
            "Status_Code": response.status_code,
            "Page_Title": title,
            "Meta_Description": description,
            "H1_Heading": h1,
            "Canonical_URL": canonical
        })

        print("Status:", response.status_code)
        print("Title:", title)
        print("H1:", h1)

    except requests.RequestException as error:
        print("Website request failed:", error)

        results.append({
            "Application": app_name,
            "Website": url,
            "Status_Code": "Request Failed",
            "Page_Title": "",
            "Meta_Description": "",
            "H1_Heading": "",
            "Canonical_URL": ""
        })

if results:
    df = pd.DataFrame(results)

    df.to_csv(
        "reports/seo_analysis_results.csv",
        index=False
    )

    print("\nSEO ANALYSIS COMPLETED!")
    print(df.to_string(index=False))
    print("\nResults saved in reports folder.")
