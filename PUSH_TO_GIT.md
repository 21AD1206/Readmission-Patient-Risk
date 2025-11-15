# How to Push This Project to Git

## Step 1: Install Git (if not installed)

### Windows:
1. Download Git from: https://git-scm.com/download/win
2. Install with default settings
3. Restart your terminal/PowerShell

### Verify Installation:
```bash
git --version
```

## Step 2: Configure Git (First Time Only)

```bash
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

## Step 3: Initialize Repository

```bash
# Navigate to project directory
cd C:\Users\Admin\Patient_Risk

# Initialize git (already done if you see .git folder)
git init
```

## Step 4: Add Files

```bash
# Add all files (respects .gitignore)
git add .

# Check what will be committed
git status
```

## Step 5: Create Initial Commit

```bash
git commit -m "Initial commit: Patient Readmission Risk Prediction System"
```

## Step 6: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `Patient_Risk` (or your preferred name)
3. Description: "Patient Readmission Risk Prediction using ML"
4. Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

## Step 7: Connect and Push

```bash
# Add remote repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/Patient_Risk.git

# Or if using SSH:
# git remote add origin git@github.com:YOUR_USERNAME/Patient_Risk.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 8: Verify

Visit your repository on GitHub to confirm all files are uploaded.

## Files Included in Repository

The following files will be pushed:
- ✅ All Python scripts (`.py` files)
- ✅ Documentation (`.md` files)
- ✅ Configuration files (`requirements.txt`, `.gitignore`)
- ✅ Sample input file (`sample_input.json`)

## Files Excluded (via .gitignore)

- ❌ Model files (`.joblib`, `model.tar.gz`) - too large
- ❌ Data files (`.csv`) - too large
- ❌ Virtual environment (`venv/`)
- ❌ Preprocessed data files
- ❌ Log files

## Alternative: Using GitHub Desktop

1. Download GitHub Desktop: https://desktop.github.com/
2. Sign in with your GitHub account
3. File → Add Local Repository
4. Select `C:\Users\Admin\Patient_Risk`
5. Write commit message
6. Click "Commit to main"
7. Click "Publish repository"

## Troubleshooting

### If you get "repository not found":
- Check repository name and username
- Verify you have access to the repository

### If you get authentication errors:
- Use Personal Access Token instead of password
- Generate token: GitHub → Settings → Developer settings → Personal access tokens

### If files are too large:
- Large files (>100MB) need Git LFS
- Or exclude them in `.gitignore` (already done for model/data files)

## Next Steps After Pushing

1. Add repository description on GitHub
2. Add topics/tags: `machine-learning`, `healthcare`, `sagemaker`, `streamlit`
3. Consider adding a license file
4. Enable GitHub Actions for CI/CD (optional)

