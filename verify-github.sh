#!/bin/bash

# AI-Terminal GitHub Repository Verification Script

echo "🤖 AI-Terminal GitHub Repository Verification"
echo "==========================================="
echo ""

REPO_URL="https://github.com/luckyduckcode/AI-Terminal-GUI"
API_URL="https://api.github.com/repos/luckyduckcode/AI-Terminal-GUI"

echo "📡 Checking repository accessibility..."
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$REPO_URL")

if [ "$HTTP_STATUS" = "200" ]; then
    echo "✅ Repository is accessible (HTTP $HTTP_STATUS)"
else
    echo "❌ Repository not accessible (HTTP $HTTP_STATUS)"
    exit 1
fi

echo ""
echo "📊 Checking repository information..."
REPO_INFO=$(curl -s "$API_URL")

if echo "$REPO_INFO" | grep -q '"name": "AI-Terminal-GUI"'; then
    echo "✅ Repository name verified"
else
    echo "❌ Repository name not found"
    exit 1
fi

if echo "$REPO_INFO" | grep -q '"private": false'; then
    echo "✅ Repository is public"
elif echo "$REPO_INFO" | grep -q '"private": true'; then
    echo "🔒 Repository is private"
else
    echo "❓ Repository visibility unknown"
fi

echo ""
echo "🔗 Repository Links:"
echo "   Web: $REPO_URL"
echo "   API: $API_URL"
echo "   Clone: https://github.com/luckyduckcode/AI-Terminal-GUI.git"
echo "   SSH: git@github.com:luckyduckcode/AI-Terminal-GUI.git"

echo ""
echo "📝 Next Steps:"
echo "   1. Create a Personal Access Token on GitHub"
echo "   2. Run: git push -u origin main"
echo "   3. Enter username: luckyduckcode"
echo "   4. Enter password: [your PAT]"

echo ""
echo "✅ Verification complete!"