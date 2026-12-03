
from knowledge.webpage import extract_webpage

url = "https://www.w3schools.com/python/python_inheritance.asp"

source = extract_webpage(url)

print("Title:", source.title)
print("Total characters:", len(source.content))

print("\n--- CODE BLOCK CHECK ---")

print(
    "Contains ```python:",
    "```python" in source.content,
)

print(
    "Contains class Student:",
    "class Student" in source.content,
)

print(
    "Contains super():",
    "super()" in source.content,
)

print("\n--- SUPER SECTION ---")

position = source.content.find("## Use the super() Function")

if position != -1:
    print(source.content[position:position + 1500])
else:
    print("Super section not found.")
