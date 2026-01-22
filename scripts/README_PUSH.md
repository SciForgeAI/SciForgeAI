# Pushing to GitHub

## Option A: Use GitHub CLI (recommended)
1) Create an empty repo on GitHub named `SciForgeAI`
2) In this folder:
```bash
git init
git add -A
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<USER>/SciForgeAI.git
git push -u origin main
```

## Option B: Use the helper script with username + token
```bash
export GITHUB_USERNAME="<USER>"
export GITHUB_TOKEN="<TOKEN>"
export GITHUB_REPO="SciForgeAI"
bash scripts/push_to_github.sh
```

**Note:** tokens can be exposed via shell history or process lists. Use fine-grained tokens and revoke if leaked.
