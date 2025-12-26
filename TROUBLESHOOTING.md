# Troubleshooting Build Errors

## Issue: "Operation not permitted" Error

If you're seeing this error, it's likely due to macOS security restrictions or the `#` character in your folder path.

### Solution 1: Grant Full Disk Access (Recommended)

1. Open **System Settings** (or System Preferences on older macOS)
2. Go to **Privacy & Security** → **Full Disk Access**
3. Click the **+** button
4. Add:
   - **Terminal** (or iTerm, or whatever terminal you're using)
   - **Node.js** (usually at `/opt/homebrew/bin/node` or `/usr/local/bin/node`)
5. Restart your terminal
6. Try `npm run dev` again

### Solution 2: Remove Quarantine Attributes

Run this command in your project directory:
```bash
xattr -rc node_modules
xattr -rc .next
```

### Solution 3: Fix Folder Path (Best Long-term Solution)

The `#` character in your folder name (`ATTEMPT#2`) can cause issues. Consider:

1. **Rename the folder** (remove the `#`):
   ```bash
   cd "/Users/abdullah/Documents/University/Semester 7/Big Data Analytics/PROJECT"
   mv "ATTEMPT#2" "ATTEMPT2"
   ```

2. Then reinstall:
   ```bash
   cd ATTEMPT2
   rm -rf node_modules .next
   npm install
   npm run dev
   ```

### Solution 4: Use a Different Terminal

Sometimes the issue is terminal-specific. Try:
- Using **iTerm2** instead of Terminal
- Using **VS Code's integrated terminal**
- Running from a different terminal app

### Solution 5: Reinstall Everything

```bash
# Clean everything
rm -rf node_modules .next package-lock.json

# Clear npm cache
npm cache clean --force

# Reinstall
npm install --legacy-peer-deps

# Try again
npm run dev
```

### Quick Fix Script

I've created a `fix-permissions.sh` script. Run:
```bash
./fix-permissions.sh
npm run dev
```

## Still Having Issues?

If none of these work, the issue is likely macOS security. Check:
1. System Settings → Privacy & Security → Files and Folders
2. Make sure Terminal/Node has access to:
   - Documents folder
   - Full Disk Access (if available)

## Alternative: Use Docker

If permissions continue to be an issue, you can run the app in Docker to bypass macOS restrictions.

