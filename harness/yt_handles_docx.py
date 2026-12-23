import zipfile, re, json, sys
docx = sys.argv[1]
z = zipfile.ZipFile(docx)
xml = z.read("word/document.xml").decode("utf8", "ignore")
urls = list(dict.fromkeys(re.findall(r"https://(?:www\.)?youtube\.com/@[A-Za-z0-9_.\-]+", xml)))
json.dump(urls, open(sys.argv[2], "w"))
print(f"handles: {len(urls)}")
