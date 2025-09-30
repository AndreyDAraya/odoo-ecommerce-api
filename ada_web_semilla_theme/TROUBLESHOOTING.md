# Ada Web Theme - Homepage Troubleshooting Guide

## Issue: Homepage changes not visible

### Step 1: Verify Module Installation
1. Go to **Apps** in Odoo
2. Search for "Ada Innovation Labs Web Theme"
3. Make sure it shows as **Installed** (green)
4. If not, install it
5. If already installed, click **Upgrade** to apply latest changes

### Step 2: Clear All Caches
Execute these commands in your Odoo terminal:

```bash
# Restart Odoo service
sudo systemctl restart odoo

# Or if running manually:
# Kill the Odoo process and restart
```

In Odoo interface:
1. Go to **Settings** → **Developer Tools** → **Clear Assets Cache**
2. Also go to **Settings** → **Technical** → **Translations** → **Clear Cache**

### Step 3: Verify Homepage Setup
1. Go to **Website** → **Configuration** → **Pages**
2. Look for a page with URL "/" (slash)
3. Make sure it exists and points to the Ada homepage template

### Step 4: Manual Homepage Activation
If the above doesn't work, activate manually:

1. Go to **Website** → **Go to Website**
2. Enter **Edit Mode** (top right)
3. Go to **Page** → **Properties**
4. Set **Homepage** toggle to ON

### Step 5: Force Refresh Browser
1. Press **Ctrl+Shift+R** (Windows/Linux) or **Cmd+Shift+R** (Mac)
2. Or open browser in **Incognito/Private** mode
3. Try different browsers (Chrome, Firefox, Safari)

### Step 6: Database Update (Advanced)
If still not working, you may need to update database:

```sql
-- Connect to your Odoo database and run:
UPDATE website_page 
SET is_homepage = true 
WHERE url = '/' AND view_id = (
    SELECT id FROM ir_ui_view 
    WHERE key = 'ada_web_theme.homepage'
);
```

### Step 7: Alternative Manual Setup
Create homepage manually:
1. **Website** → **Pages** → **Create Page**
2. **URL**: `/` 
3. **Template**: Select "Ada Innovation Labs Homepage"
4. **Save** and **Publish**

### Step 8: Theme Activation
Ensure the theme is active:
1. **Website** → **Configuration** → **Website**
2. Check that Ada theme styles are applied
3. Body should have `ada-theme` class

## Expected Results
After these steps, you should see:
- New technology images in service cards
- Enhanced text descriptions
- Professional styling with Ada colors
- "Frontend & Apps", "Backend & Services", etc. sections

## Still Having Issues?
If none of the above work, the issue might be:
1. Different Odoo homepage template being used
2. Theme conflicts with other modules
3. Database corruption requiring rebuild

Contact support with:
- Odoo version
- Browser console errors (F12 → Console)
- Current homepage URL and content