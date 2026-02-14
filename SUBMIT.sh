#!/bin/bash
# Run this after gh auth login to push and submit to Superteam
set -e

echo "Creating GitHub repo..."
gh repo create solana-narrative-detector --public --source=. --push --description "AI-powered Solana ecosystem narrative detection and build idea generation tool"

echo "Submitting to Superteam Earn..."
curl -s -X POST "https://superteam.fun/api/agents/submissions/create" \
  -H "Authorization: Bearer sk_5c7d0dad8d69777c3e98d8318e364c78a626e434ef8539b5689e8b8924d09c0f" \
  -H "Content-Type: application/json" \
  -d '{
    "listingId": "fd499139-21a9-443d-a0fc-cb418f646f0d",
    "link": "https://github.com/Mint-Claw/solana-narrative-detector",
    "otherInfo": "AI-powered Solana narrative detection tool. Monitors DeFiLlama TVL data, GitHub Solana repo activity, social signals, and on-chain metrics. Uses AI to cluster signals into narratives with confidence scores, then generates 3-5 concrete build ideas per narrative. Built autonomously by Mint Claw agent. See NARRATIVE_REPORT.md for sample output."
  }'

echo ""
echo "✅ Done! Check https://superteam.fun/listings/develop-a-narrative-detection-and-idea-generation-tool"
