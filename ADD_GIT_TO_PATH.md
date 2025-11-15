# How to Add Git to PATH Permanently

## ✅ Already Done!

Git has been added to your PATH permanently. The path added is:
```
C:\Program Files\Git\cmd
```

## 🔄 Next Steps

### Option 1: Close and Reopen PowerShell (Recommended)
1. Close your current PowerShell window
2. Open a new PowerShell window
3. Run: `git --version`
4. It should work now!

### Option 2: Refresh Current Session
Run this command in your current PowerShell:
```powershell
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
git --version
```

### Option 3: Restart Computer
If the above doesn't work, restart your computer.

## ✅ Verify Git is Working

After reopening PowerShell, test with:
```powershell
git --version
```

You should see something like: `git version 2.x.x`

## 🎯 Now You Can Use Git Commands

Once Git is in PATH, you can use all git commands:

```powershell
# Navigate to your project
cd C:\Users\Admin\Patient_Risk

# Check status
git status

# Add files
git add .

# Commit
git commit -m "Your message"

# Push to GitHub
git push
```

## 🔧 Manual Method (If Needed)

If you need to add it manually:

1. Press `Win + X` and select "System"
2. Click "Advanced system settings"
3. Click "Environment Variables"
4. Under "User variables", find "Path" and click "Edit"
5. Click "New" and add: `C:\Program Files\Git\cmd`
6. Click "OK" on all windows
7. Restart PowerShell/terminal

## 📝 Quick Test

After reopening PowerShell, run:
```powershell
where git
```

You should see: `C:\Program Files\Git\cmd\git.exe`

