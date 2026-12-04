# Supplementary material S1. Search strings

All searches were limited to 2015–2026, articles and conference papers,
English.

**Scopus, strand A (210 records).** The AND NOT clause is placed last
because Scopus evaluates AND NOT after all other operators.

    TITLE-ABS-KEY(("artificial intelligence" OR "machine learning" OR "deep learning" OR "computer vision" OR "demand forecast*" OR "dynamic pricing" OR "electronic shelf label*" OR IoT OR "internet of things" OR sensor* OR RFID OR "smart shelf" OR "smart fridge*") AND (supermarket* OR grocer* OR "food retail*" OR "retail store*" OR "convenience store*" OR "dark store*" OR "fulfil* cent*") AND ("food waste" OR "food loss" OR emission* OR "energy consumption" OR "carbon footprint" OR refrigerat* OR "environmental impact*")) AND (DOCTYPE(ar) OR DOCTYPE(cp)) AND PUBYEAR AFT 2014 AND PUBYEAR BEF 2027 AND LANGUAGE(english) AND NOT TITLE-ABS-KEY("electricity retail*" OR "retail electricity" OR "smart grid" OR "energy market*" OR "electricity market*" OR tariff*)

**Scopus, strand B (142 records).**

    TITLE("life cycle" OR "carbon footprint" OR embodied OR "environmental impact*" OR "e-waste") AND TITLE-ABS-KEY("electronic shelf label*" OR RFID OR "IoT device*" OR "smart packaging" OR "intelligent packaging" OR "edge device*" OR "smart label*" OR "wireless sensor*") AND (DOCTYPE(ar) OR DOCTYPE(cp)) AND PUBYEAR AFT 2014 AND PUBYEAR BEF 2027 AND LANGUAGE(english)

**IEEE Xplore (333 records; year range 2015–2026).** The technology
block was dropped because the command search limits the number of terms
and almost all IEEE records concern technology.

    ("All Metadata":supermarket* OR "All Metadata":grocer* OR "All Metadata":"food retail*" OR "All Metadata":"retail store*" OR "All Metadata":"convenience store*") AND ("All Metadata":"food waste" OR "All Metadata":"energy consumption" OR "All Metadata":refrigerat* OR "All Metadata":emission* OR "All Metadata":"carbon footprint")

**Web of Science Core Collection, strand A (140 records) and strand B
(96 records).** Advanced Search; year, document-type and language limits
were written into the query.

    (TS=(("artificial intelligence" OR "machine learning" OR "deep learning" OR "computer vision" OR "demand forecast*" OR "dynamic pricing" OR "electronic shelf label*" OR IoT OR "internet of things" OR sensor* OR RFID OR "smart shelf" OR "smart fridge*") AND (supermarket* OR grocer* OR "food retail*" OR "retail store*" OR "convenience store*" OR "dark store*" OR "fulfil* cent*") AND ("food waste" OR "food loss" OR emission* OR "energy consumption" OR "carbon footprint" OR refrigerat* OR "environmental impact*")) AND PY=(2015-2026) AND DT=(Article OR Proceedings Paper) AND LA=(English)) NOT TS=("electricity retail*" OR "retail electricity" OR "smart grid" OR "energy market*" OR "electricity market*" OR tariff*)

    TI=("life cycle" OR "carbon footprint" OR embodied OR "environmental impact*" OR "e-waste") AND TS=("electronic shelf label*" OR RFID OR "IoT device*" OR "smart packaging" OR "intelligent packaging" OR "edge device*" OR "smart label*" OR "wireless sensor*") AND PY=(2015-2026) AND DT=(Article OR Proceedings Paper) AND LA=(English)
