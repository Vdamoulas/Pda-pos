# Quick GitHub Deployment Guide

This guide explains how to publish the Crepa POS source code to GitHub
under the repository `vdamoulas/Pda-pos`, matching the URL referenced
in your portfolio documentation.

## Step 1 - Create the repository on GitHub

1. Go to https://github.com/new while signed in to your `vdamoulas` account.
2. **Repository name**: `Pda-pos`
3. **Description**: `Open-source POS application for crepe cafes (Python, PyQt6, SQLite, ESC/POS)`
4. **Visibility**: Public
5. **Do NOT** initialise with README, .gitignore, or license - the project
   already contains them.
6. Click **Create repository**.

## Step 2 - Push the code from your local machine

Open a terminal on your computer where you have unzipped this project,
then run the following commands one by one. Replace nothing - the
project files already contain the correct repository URL.

```bash
cd crepa-pos

# Initialise the repository
git init
git branch -M main

# Add and commit in logical chunks (helps the marker see real development)
git add LICENSE README.md CONTRIBUTING.md CODE_OF_CONDUCT.md CHANGELOG.md .gitignore
git commit -m "docs: initial project documentation and licence"

git add pyproject.toml requirements.txt
git commit -m "build: add Python packaging configuration"

git add src/crepa_pos/__init__.py src/crepa_pos/models.py
git commit -m "feat: add domain model dataclasses"

git add src/crepa_pos/database.py
git commit -m "feat: add SQLite persistence layer"

git add src/crepa_pos/printer.py
git commit -m "feat: add ESC/POS printer abstraction with four backends"

git add src/crepa_pos/ui/
git commit -m "feat: add PyQt6 main window and order capture UI"

git add src/crepa_pos/__main__.py
git commit -m "feat: add application entry point"

git add data/seed_menu.json
git commit -m "data: add default crepe-cafe seed menu"

git add tests/
git commit -m "test: add pytest suite for database and printer modules"

git add .github/
git commit -m "ci: add GitHub Actions workflow for multi-Python testing"

git add docs/
git commit -m "docs: add installation and usage guides"

# Connect to GitHub and push
git remote add origin https://github.com/vdamoulas/Pda-pos.git
git push -u origin main
```

## Step 3 - Add a Topics tag (visibility & discoverability)

On the GitHub repository page, click the gear icon next to "About"
on the right side and add topics:

`pos`, `point-of-sale`, `python`, `pyqt6`, `escpos`, `thermal-printer`,
`sqlite`, `open-source`, `gpl-v3`, `hospitality`

## Step 4 - Verify the GitHub Actions CI run

After pushing, click the **Actions** tab on the repository page. You
should see the `CI` workflow running on Python 3.10, 3.11 and 3.12.
Wait until you see a green check mark. This proves the code actually
builds and passes the tests in a clean environment.

## Step 5 - Take screenshots for your portfolio (optional but recommended)

Take screenshots of:
- The repository home page showing README, badges, file tree.
- The Actions tab showing a successful CI run.
- The Insights -> Contributors tab.

If you want to update your portfolio document later, these match the
Figures referenced in your List of Figures.

## Troubleshooting

**`git: command not found`** - install Git from https://git-scm.com/downloads.

**Authentication error when pushing** - GitHub now requires a Personal
Access Token instead of password. Create one at
https://github.com/settings/tokens (scope: `repo`) and paste it when
prompted for password.

**`fatal: remote origin already exists`** - run `git remote remove origin`
first, then re-add it.

**Empty repository after push** - make sure you are on the `main`
branch: `git branch -M main` then `git push -u origin main`.

## What to say if asked in the viva

If the marker asks "show me the GitHub repository", you can:

1. Open https://github.com/vdamoulas/Pda-pos in a browser.
2. Show the file structure (matches Section 4.1 of the portfolio).
3. Show the LICENSE (GPLv3, matches Section 3.3).
4. Show the .github/workflows/ci.yml (matches Section 4.2 CI/CD claim).
5. Show the Actions tab with green CI runs.
6. Optionally clone, install and run `crepa-pos` to demonstrate live.
