
import requests
from bs4 import BeautifulSoup

URL = (
    "https://www.w3schools.com/python/trypython.asp"
    "?filename=demo_inheritance_add_method"
)

response = requests.get(
    URL,
    headers={"User-Agent": "DevOrbit/1.0"},
    timeout=10,
    allow_redirects=False,
)

response.raise_for_status()

soup = BeautifulSoup(response.content, "html.parser")

print("=== TEXTAREAS ===")
for textarea in soup.find_all("textarea"):
    print("ID:", textarea.get("id"))
    print("CONTENT:")
    print(repr(textarea.get_text()[:2000]))

print("\n=== CODE ELEMENTS ===")
for code in soup.find_all("code"):
    text = code.get_text()
    if "class Student" in text:
        print(repr(text[:2000]))

print("\n=== PAGE TITLE ===")
print(soup.title.get_text(strip=True) if soup.title else "No title")
