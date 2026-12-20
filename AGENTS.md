# Working on my-website

This is Shunsuke Matsuno's English and Japanese academic site. Hugo builds it with the `hugo-sleek` theme. Keep the workflow manual and the templates simple.

## Research papers

- Use one folder per paper under `content/research/<slug>/`. Keep the abstract and metadata in `index.md`, the PDFs alongside it, and the optional standalone reader in `html/index.html`.
- Set `pdf` and `supplementary` to the actual filenames when available. The site detects the HTML reader automatically. New papers need no changes to `config.yaml`.
- Preserve existing slugs and filenames when revising papers. The PDF mounts in `config.yaml` keep old `/papers/*.pdf` links working. The `/papers/` listing redirects to `/research/`.
- Follow the [HTML paper workflow](paper-html/README.md) for conversion, design and citation metadata. Keep private drafts outside the repository. Hugo publishes the standalone reader even if the abstract is marked as a draft.
- Keep titles on the Research list linked to their abstract pages with the same appearance as plain text, including on hover. Keep `[html]` last and open it in the same tab.

## Preview and check

- Run `hugo server` from the repository root. For a production check, run `hugo --minify --printPathWarnings --destination /tmp/my-website-check` with a fresh output directory. Leave generated `docs/` files alone.
- Check the Research list, abstract page, PDF links and any HTML reader. For a revision, compare the title, authors, date and citation metadata across formats.
- Site templates are in `layouts/`. Theme styles are in `themes/hugo-sleek/assets/scss/`. The home pages are `content/_index.md` and `content/_index.ja.md`.

## Deployment and CV

The [deployment workflow](.github/workflows/hugo-deploy.yml) pins Hugo Extended and Dart Sass. It builds from `main` and publishes to `gh-pages`. Deployment is manual. Run `./update_pages.sh` only when asked to deploy. It can also push local commits.

Edit the CV in `assets/cv/cv.tex` and `assets/cv/cv_data/`. The workflow checks for changes against `cv-snapshot`, builds the CV with LuaLaTeX when needed and updates `static/cv/cv.pdf`.
