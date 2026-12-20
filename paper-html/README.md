# Making an HTML paper

Keep each paper in one folder. For a paper with a supplement and an HTML reader, the folder looks like this.

```text
content/research/<slug>/
  index.md
  Paper.pdf
  Supplement.pdf
  html/index.html
```

Use the paper's actual PDF filenames in the `pdf` and `supplementary` fields of `index.md`. Omit unavailable files and fields. For a revision, replace files in place to keep their URLs. New papers need no changes to `config.yaml`. Its individual PDF entries preserve old `/papers/` links.

Keep unfinished readers and private files outside the repository. Hugo publishes `html/index.html` even when the paper's `index.md` has `draft: true`. Copy the reader into place only when it is ready to share.

## For each paper

1. **Match the draft.** Start with a private copy of the latest working LaTeX, the figures, the bibliography and any supplement. Open the matching PDFs. Check the date, authors, acknowledgments and presentation venues. An earlier arXiv upload can look identical in the body and still have the wrong title page.
2. **Convert the text.** In the copy, put the main paper, appendices and supplement in reading order. Keep one title and one document, remove the supplement's duplicate cover and retain its numbering and references. Compile normally to resolve citations. For a combined source named `main.tex`, run `make4ht -u -f html5 main.tex mathml` from that folder. If conversion fails, simplify the preamble in the copy. For Gatekeeping, this meant removing PDF tagging and adapting custom cross-references and pseudocode.
3. **Assemble the reader.** Copy [reader.html](reader.html). Replace the sample material with the converted body, keeping the MathML and unique IDs. Bring in figure captions and notes, endnotes and both bibliographies. Make cross-references within the paper and supplement point to local `#id` targets. For offline use, put the images in data URLs and replace the font link with embedded Alegreya font faces.
4. **Add DOIs to the HTML references.** Keep DOIs out of Better BibTeX `.bib` exports so they never leak into paper PDFs. Maintain each paper's verified published DOIs in `paper-html/dois/<slug>.json` (keyed by citekey, with bare `10.xxxx/...` values from Zotero), then run `python3 paper-html/add_dois.py <slug>`. The script converts each bibliography section to `<ol class="entries">`, preserves `#X<citekey>` targets, adds minimal wrapping CSS, and appends plain `<a href="https://doi.org/...">https://doi.org/...</a>` links (no `rel`, `target`, or `citation_reference` meta tags). It is idempotent: re-run it after any `make4ht` rebuild or DOI-list edit.
5. **Fill in the [search and citation metadata](#search-and-citation-metadata).** Use the Hugo abstract page as the source for each new paper and revision.
6. **Check it against the PDFs.** Compare headings, equation numbers, accents and superscripts, algorithm steps, figure notes and references. Test a citation, a note and its return link, a proof, and links in both directions between paper and supplement. Try a phone width and a desktop width. Only wide formulas should need sideways scrolling.
7. **Add the reader.** Save the finished file at `content/research/<slug>/html/index.html`. The [paper links partial](../layouts/_partials/paper_links.html) checks for this file and puts `[html]` last, after `[supplementary material]` when present. It opens in the same tab. No front matter change is needed. Start `hugo server` and check the link on both the research list and the abstract page before the usual manual deployment. Leave generated `docs/` files alone.

The Gatekeeping preview used XeLaTeX and BibTeX for the reference copy and TeX4ht for HTML and MathML. The converter produced an intermediate page. The reader template supplies the layout, navigation and figure controls. Check the converted math separately even when every link works.

## Search and citation metadata

Hugo copies the reader unchanged. For a fresh copy of the [abstract page metadata](../layouts/_partials/paper_meta.html) with production URLs, run `hugo --destination /tmp/paper-check` and open `/tmp/paper-check/research/<slug>/index.html` as text.

- In the reader's `<head>`, write a short description based on the abstract. Set the canonical URL to `https://shunsukematsuno.github.io/research/<slug>/html/`.
- Copy the `citation_*` tags, including one `citation_author` per author in paper order. Keep the abstract URL and citation year. Leave `citation_pdf_url` on the abstract page only, where the PDF is in the [same directory as the abstract](https://scholar.google.com/intl/en/scholar/inclusion.html).
- Replace the sample JSON-LD with the abstract page's `ScholarlyArticle` block. Change only its top-level `url` to the reader's canonical URL. Keep the author identifiers, PDF link and `sameAs` links, including SSRN when available.
- Before publishing, check the title, authors, date and links against the visible page. Remove any preview `noindex` tag and check for leftover placeholders or localhost URLs.

## Keep the design consistent

- Follow the site's [paper page](../layouts/research/single.html). Use a white background, Alegreya, dark text and dark green links. Put the title, author names, full draft date and `[SSRN] [pdf]` above the abstract. Use the SSRN URL and the PDF filename from the paper's front matter. The PDF lives at `/research/<slug>/<filename>` on the site. Omit unavailable links. Skip the banner and arXiv link.
- Link Shunsuke Matsuno's name to [his homepage](https://shunsukematsuno.github.io/). For working papers, the full draft date is enough. Once published, add the journal citation and DOI below the authors.
- Keep the reading column at most 735 px wide. Use one column on phones. Keep acknowledgments expandable and the supplement on the same page. Preserve published numbering.
- Copy the bookmark rows into both Contents lists. Show sections initially. A section title jumps to it. Its arrow expands just its subsections. Use a plain link when a section has no children. Keep the desktop sidebar collapsible and phone Contents closed until tapped.
- For a revision, replace the same file, keep existing IDs where possible and repeat the PDF checks.
