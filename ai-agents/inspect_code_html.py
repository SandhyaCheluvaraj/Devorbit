
import requests
from bs4 import BeautifulSoup

url = "https://www.w3schools.com/python/python_inheritance.asp"

response = requests.get(
    url,
    timeout=10,
    headers={"User-Agent": "DevOrbit/1.0"},
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

examples = soup.select(".w3-code")

for index, example in enumerate(examples):
    text = example.get_text(" ", strip=True)

    if "graduationyear" in text:
        print(f"\n--- Example {index} ---")
        print(example.prettify()[:4000])
        break
