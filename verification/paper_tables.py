"""Read the published numerical rows offline. As a script, extract them again from the PDF."""
from hashlib import sha256
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PDF = HERE.parent / "paper/hypercube-c4.pdf"
ROWS = HERE / "tables.tsv"
PDF_SHA = "5dcb72925c9aa02d77bf98ef5d697d47bf37c371d980238fad86a81ede3d052f"
ROWS_SHA = "b9c91ec28871f696e2228c360d6b606167b7af5de900deb24e9b4973bbbf9555"


def load_tables():
    if sha256(PDF.read_bytes()).hexdigest() != PDF_SHA:
        raise ValueError("Unexpected manuscript PDF. Check the version before replaying.")
    data = ROWS.read_bytes()
    if sha256(data).hexdigest() != ROWS_SHA:
        raise ValueError("The PDF extracts do not match this revision.")
    tables = {}
    for line in data.decode("utf-8").splitlines()[1:]:
        page, ref, key, values = line.split("\t")
        table = tables.setdefault(ref, {})
        if key in table:
            raise ValueError(f"Repeated key {key} on page {page}")
        table[key] = values.split()
    return tables


def extract(doc):
    """Read the numerical columns, in print order, from this 29-page edition."""
    def text(page):
        return " ".join(doc[page-1].get_text().replace("−", "-").split())

    first = text(2).split("Table 1.")[1].split("1.1. Proof overview")[0]
    names = ["Dimension n", "Previous upper bound", "Known lower bound", "Upper bound (this work)"]
    for name in names:
        values = re.match(r"[\d ]+", first.split(name)[1].strip())[0].strip()
        yield 2, "1", name, values

    second = text(7).split("Table 2.")[1].split("4.2. Verification")[0]
    for m, a, b, minimum in re.findall(r"(\d{3}) (\d{3}), (\d{3}) (\d{2})", second):
        yield 7, "2", m, f"{a} {b} {minimum}"

    prices = text(8).split("Table 3. Upper bounds")[1].split("Quantity Upper bound")[1]
    for index, match in enumerate(re.finditer(r"(\d+\.\d{9})(?: (-\d+\.\d{9})\(m -683\))?", prices), 1):
        yield 8, "3", str(index), match[0].split("(m")[0]

    page = text(22)
    names, triples = page.split("For folded, ")[1].split("Substitution in (B.7)")[0].split(", respectively")
    keys = ["folded"] + names.split(", ")
    for key, triple in zip(keys, re.findall(r"\((\d+, \d+, \d+)\)", triples), strict=True):
        yield 22, "B.8", key, triple.replace(",", "")
    losses = page.split("Among 3202 oriented")[1].split("This proves Lemma 5.2.")[0]
    yield 22, "B.8", "loss minima", " ".join(re.findall(r"\b\d{9,}\b", losses))

    cases = page.split("Table 7. Refutations")[1].split("The root.")[0]
    group = None
    for label, key, variables, clauses in re.findall(r"(?:\b([BCD]) )?(\w+) (\d{6}) (\d{6,7})\b", cases):
        group = label or group
        yield 22, "7", key, f"{group} {variables} {clauses}"

    parameters = text(25).split("Table 8.")[1].split("Exact value")[1]
    for key, value in re.findall(r"\b([BtsI]|[CMKUV][56]) [A-Za-z -]+? (-?\d{12,}(?:/\d+)?)", parameters):
        yield 25, "8", key, value


def compare_pdf():
    import pymupdf  # Only needed for the independent PDF extraction.
    with pymupdf.open(PDF) as doc:
        header = "page\treference\trow\tvalues\n"
        rows = "".join(f"{p}\t{ref}\t{k}\t{v}\n" for p, ref, k, v in extract(doc))
        if (header + rows).encode("utf-8") != ROWS.read_bytes():
            raise ValueError("Published numerical rows and extracted PDF text differ.")
        links = {link.get("uri", "") for page in doc for link in page.get_links()}
        for name in ("q7-304-review.zip", "q8-analytic-v4.zip", "asymptotic-certificate.zip"):
            if not any(uri.endswith("/"+name) for uri in links):
                raise ValueError(f"Missing PDF link to {name}")
    tables = load_tables()
    print("PASS numerical extracts from Tables 1, 2, 3, 7, 8 and Appendix B.8")
    print("PASS three archive links in PDF,", sum(map(len, tables.values())), "numerical rows")


if __name__ == "__main__":
    compare_pdf()
