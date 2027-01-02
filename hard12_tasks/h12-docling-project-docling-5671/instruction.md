You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

CSV: single-column URLs or times are split at the colon

### Bug
A CSV file with one column is split into two columns when its values contain `:`, such as URLs, times or timestamps. In my tests this starts at 22 data rows. Shorter files convert correctly. The conversion status is `SUCCESS`; the only sign is the "Inconsistent column lengths" warning.

A header like `url` has no delimiter, so `_sniff_dialect()` falls back to sniffing a larger sample (added in #3985). `csv.Sniffer` then picks `:`, even though it does not appear in the header. The check that stops the sample from switching a file to `:` only covers the case where the first line can be sniffed.

### Steps to reproduce
```python
from io import BytesIO

from docling.datamodel.base_models import DocumentStream, InputFormat
from docling.document_converter import DocumentConverter

csv_text = "url\n" + "".join(f"https://example.com/page{i}\n" for i in range(30))
result = DocumentConverter(allowed_formats=[InputFormat.CSV]).convert(
    DocumentStream(name="links.csv", stream=BytesIO(csv_text.encode()))
)
print(result.status)
print("\n".join(result.document.export_to_markdown().splitlines()[:4]))
```

Actual:
```
| url   |                      |
|-------|----------------------|
| https | //example.com/page0  |
```
Expected: one column, with each URL unchanged.

Possible fix: on this fallback, only accept `:` if it also splits the header record. Checking only the first line would break colon-separated files with a quoted multiline header. I have a fix with regression tests ready and would like to open a PR.

AI disclosure: Claude Code found this by reading the code, reproduced it by running the example above, and prepared the fix and tests. I reviewed this report before posting it.

### Docling version
main at 01f7db4

### Python version
3.11.0
