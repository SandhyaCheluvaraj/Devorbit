
import requests
from bs4 import BeautifulSoup

URL = "https://www.w3schools.com/python/python_inheritance.asp"

response = requests.get(
    URL,
    headers={"User-Agent": "DevOrbit/1.0"},
    timeout=10,
    allow_redirects=False,
)
response.raise_for_status()

soup = BeautifulSoup(response.content, "html.parser")


for block in soup.select(".w3-code.pythonHigh"):
    if "def welcome" not in block.get_text():
        continue

    # Work on a copy so the original HTML stays unchanged.
    code_soup = BeautifulSoup(str(block), "html.parser")

    # W3Schools uses <br> to represent code lines.
    for br in code_soup.find_all("br"):
        br.replace_with("\n")

    # Preserve whitespace while extracting.
    code = code_soup.get_text(separator="", strip=False)

    # Convert HTML non-breaking spaces into ordinary spaces.
    code = code.replace("\xa0", " ")

    print("=== WHITESPACE-PRESERVED CODE ===")
    print(code)

    print("\n=== LINE REPRESENTATIONS ===")
    for line in code.splitlines():
        print(repr(line))

    break


print("\n=== EXAMPLE LINKS ===")

for example in soup.select(".w3-example"):
    if "def welcome" not in example.get_text():
        continue

    for link in example.find_all("a", href=True):
        print("Text:", link.get_text(" ", strip=True))
        print("URL:", link["href"])

    break
