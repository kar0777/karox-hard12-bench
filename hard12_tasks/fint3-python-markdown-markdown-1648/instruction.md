You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

HTML comment inside inline raw HTML creates malformed output

Originally mis-filed against Zensical as zensical/zensical#981. @squidfunk [graciously deduced](https://github.com/zensical/zensical/issues/981#issuecomment-5865544666) this project as the root cause. The [repro repo](https://github.com/posita/zensical-picture-repro/) illustrates via Zensical, but let me know if I should provide a more compact version that doesn't rely on that as the vehicle.

### Context

Discovered while investigating zensical/zensical#975.

### Bug description

This (in `docs/symptom.md`) ...

```md
<picture>
  <!-- TODO(@posita): https://github.com/zensical/zensical/issues/975 - What the heck? 👉 -->
  <source media="(prefers-color-scheme: dark)" srcset="../images/example.svg">
  <img alt="Example" src="../images/example.svg">
</picture>
```

... renders as this (in `site/symptom/index.html`) ...

```html
<p><picture>
  <!-- TODO(@posita): https://github.com/zensical/zensical/issues/975 - What the heck? 👉 --></p>
<p><source media="(prefers-color-scheme: dark)" srcset="../images/example.svg">
  <img alt="Example" src="../../images/example.svg">
</picture></p>
```

Note the insertion of `</p> ... <p>` in the middle of the `<picture> ... </picture>` block immediately after the comment.

### Reproduction / Steps to reproduce

```sh
git clone https://github.com/posita/zensical-picture-repro.git
cd zensical-picture-repro
git checkout posita/0/comment-in-picture-destroys-picture  # branch pertaining to this issue
zensical build --clean
grep --after-context=4 '<picture>' site/symptom/index.html
```

### Environment

```
% uname -prism
Linux 7.1.5-76070105-generic x86_64 x86_64 x86_64
% python3 --version
Python 3.11.15
% zensical --version
0.0.65
```

### Related links

Repro: https://github.com/posita/zensical-picture-repro/tree/posita/0/comment-in-picture-destroys-picture
Zip file: https://github.com/posita/zensical-picture-repro/archive/refs/heads/posita/0/comment-in-picture-destroys-picture.zip

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- markdown/htmlparser.py handle_comment: a comment containing a blank line inside an open inline tag, e.g. `<picture>\n<!-- a\n\nb -->\n<img src="x">\n</picture>`, is now appended raw to cleandoc instead of being stashed. The block parser then splits the comment at the blank line into two paragraphs, so its text is shown as escaped content. Before the change the comment was stashed whole. It should be stashed inline, without added blank lines.
- markdown/htmlparser.py in_open_inline_tag: inline_tag_re also matches autolinks and tags in code spans. For `See <https://example.com>\n<!-- note -->` it takes `https` as an open tag (likewise for `` `<picture>` `` in backticks), so the following line's comment is no longer a standalone block and ends up inside the `<p>`. Previously it was a separate raw block. Autolinks and code spans must not count as open tags.
- markdown/extensions/md_in_html.py: the bug remains inside `<div markdown="1">`. There the content is collected for mdstack, not in `cleandoc`, which in_open_inline_tag inspects, so `<picture>\n<!-- c -->\n<img src="x">\n</picture>` within that div returns False; HTMLExtractorExtra.handle_empty_tag gets is_block=True and adds `\n\n` after the comment, splitting the picture across paragraphs. It should stay in one paragraph.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
