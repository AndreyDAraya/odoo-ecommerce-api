#!/usr/bin/env python3
"""
Ada Web Theme - Homepage Verification Script
Run this script to verify and activate the Ada Innovation Labs homepage.
"""

print("=" * 60)
print("ADA WEB THEME - HOMEPAGE VERIFICATION")
print("=" * 60)

# Instructions for manual verification
verification_steps = [
    "1. UPGRADE MODULE:",
    "   • Go to Apps → Search 'Ada Innovation Labs Web Theme'",
    "   • Click 'Upgrade' button",
    "   • Wait for completion",
    "",
    "2. CLEAR CACHES:",
    "   • Go to Settings → Developer Tools → Clear Assets Cache",
    "   • Restart your browser (Ctrl+Shift+R)",
    "",
    "3. VERIFY HOMEPAGE:",
    "   • Go to Website → Configuration → Pages",
    "   • Look for page with URL: '/'",
    "   • Ensure it uses 'Ada Innovation Labs Homepage' template",
    "",
    "4. ACTIVATE HOMEPAGE:",
    "   • If not active, go to the page and edit it",
    "   • Set 'Homepage' toggle to ON",
    "   • Save and Publish",
    "",
    "5. FORCE REFRESH:",
    "   • Open website in new incognito window",
    "   • Check for new content and images",
    "",
    "6. EXPECTED RESULTS:",
    "   ✓ Service cards with SVG technology icons",
    "   ✓ Enhanced descriptions for all services",
    "   ✓ 'Frontend & Apps', 'Backend & Services' sections",
    "   ✓ Professional Ada Innovation Labs styling",
    "",
    "7. TROUBLESHOOTING:",
    "   • If still not working, check browser console (F12)",
    "   • Ensure no JavaScript errors",
    "   • Check if ada-theme CSS class is applied to body",
    "   • Try different browser",
]

for step in verification_steps:
    print(step)

print("=" * 60)
print("If you're still having issues, check the TROUBLESHOOTING.md file")
print("for advanced debugging steps.")
print("=" * 60)