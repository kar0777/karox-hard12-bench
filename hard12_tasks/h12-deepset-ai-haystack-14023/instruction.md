You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

MarkdownToDocument joins words separated by a <br> tag

**Describe the bug**
`MarkdownToDocument` drops `<br>` tags without leaving any whitespace, so the words on either side become one word. `<br>` is the usual way to put a line break inside a Markdown table cell, Haystack's own docs contain 507 inline `<br>` tags in 157 files.

The joined words can't be found by keyword search. In the example below, `Create users<br>Reset passwords` becomes `Create usersReset passwords`, and a BM25 search for "reset" no longer finds the document.

`<br>`, `<br/>`, `<br />` and `<BR>` all behave the same and cause the bug.

**Error message**
None. The text is changed silently.

**Expected behavior**
Words separated by `<br>` stay separated. A Markdown hard break (two trailing spaces) already becomes a newline.

**Additional context**
AI assistance was used to find and reproduce this bug.

**To Reproduce**
```python
from haystack.components.converters import MarkdownToDocument
from haystack.dataclasses import ByteStream

markdown = "| Role | Duties |\n|---|---|\n| Admin | Create users<br>Reset passwords |\n"
result = MarkdownToDocument().run(sources=[ByteStream.from_string(markdown)])
print(result["documents"][0].content)
# | Role | Duties |
# |---|---|
# | Admin | Create usersReset passwords |
```

**FAQ Check**
- [x] Have you had a look at [our new FAQ page](https://docs.haystack.deepset.ai/docs/faq)?

**System:**
- OS: Windows 11
- Haystack version: 3.6.0-rc0 (main at 3b6328af6)

