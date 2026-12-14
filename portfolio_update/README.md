# Portfolio + CV update — ANMG HR Policy Copilot

This folder contains the changes for **https://github.com/mhamdimno/mywebsite** so this project appears next to Tawseem.

## What was added

- **`portfolioFDE.html`** — a new project card linking to `projects/anmg-hr-copilot/index.html`.
- **`cv.html`** — a new "Selected FDE Projects" entry for *ANMG HR Policy Copilot*.
- **`projects/anmg-hr-copilot/index.html`** — the full case-study page (problem, solution, security, evaluation, scope, links).
- **`img/projects/anmg-hr-copilot.svg`** — the project cover image.

## Option A — apply the patch (recommended)

```bash
git clone https://github.com/mhamdimno/mywebsite.git
cd mywebsite
git checkout -b add-anmg-hr-copilot
git am < /path/to/portfolio_update/mywebsite-anmg-hr-copilot.patch
# review, then:
git push -u origin add-anmg-hr-copilot
# open a PR, or merge to master and push
```

## Option B — manual copy

1. Copy `new-files/projects/anmg-hr-copilot/` into your repo's `projects/`.
2. Copy `new-files/img/projects/anmg-hr-copilot.svg` into your repo's `img/projects/`.
3. Apply the two HTML edits (see the patch) to `portfolioFDE.html` and `cv.html`.

## After pushing

- Update the "Code:" link in `projects/anmg-hr-copilot/index.html` to the real GitHub URL of the HR copilot repo (currently points to your profile as a placeholder).
- If you use GitHub Pages, confirm the new page renders at
  `https://<your-site>/projects/anmg-hr-copilot/`.

## Suggested commit message

```
Add ANMG HR Policy Copilot to FDE portfolio and CV
```
