import email.utils
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup

# exempt index.html from parse if it exists (unsure if this works)
#if page.name == "index.html":
#    continue

# Variables I think
rss = ET.Element("rss", version="2.0")
channel = ET.SubElement(rss, "channel")

SITE = "https://lucacpu.gay/"
PATH = "Projects"

# check the projects folder for html files
for page in Path("Projects").rglob("*.html"):
# ask git for the creation date
    out = subprocess.run(
        ["git", "log", "--diff-filter=A", "--follow", "--format=%aI", "--", str(page)],
        capture_output=True, text=True, check=True
    ).stdout.splitlines()
    date = datetime.fromisoformat(out[-1])
    ##  do the actual RSS shit 🫩

    # grabs the link
    link = SITE + page.as_posix()
    # html parsing
    soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
    meta = soup.find("meta", attrs={"name": "description"})
    description = meta.get("content", "") if meta else ""
    # title = soup.find("meta", attrs={"title"})
    title = soup.title.get_text(strip=True) if soup.title else page.stem
    # RSS demands a different fucking date format cause its difficult
    pub_date = email.utils.format_datetime(date)

    # building the actual fucking xml
    item = ET.SubElement(channel, "item")
    ET.SubElement(item, "title").text = title
    ET.SubElement(item, "link").text = link
    ET.SubElement(item, "description").text = description
    ET.SubElement(item, "guid").text = link
    ET.SubElement(item, "pubDate").text = pub_date
    ET.indent(rss)
    ET.ElementTree(rss).write("feed.xml", encoding="utf-8", xml_declaration=True)
    print(page, "->", repr(description))
print("saved feed.xml")


