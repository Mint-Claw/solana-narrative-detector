#!/usr/bin/env python3
"""
Quick test version of Solana Narrative Detection Tool
"""

import json
from datetime import datetime
from rich.console import Console

# Simple test data
mock_signals = {
    'defi': [
        {
            'source': 'defi_llama',
            'type': 'tvl_change', 
            'protocol': 'Jupiter',
            'change_percent': 45.2,
            'current_tvl': 2500000000,
            'timestamp': datetime.now().isoformat(),
            'signal_strength': 'high'
        }
    ],
    'github': [
        {
            'source': 'github',
            'type': 'viral_repo',
            'repo_name': 'solana-labs/solana-web3.js',
            'stars': 2850,
            'description': 'Solana Web3 SDK for JavaScript',
            'timestamp': datetime.now().isoformat(),
            'signal_strength': 'high'
        }
    ],
    'social': [
        {
            'source': 'social_mock',
            'type': 'trending_topic',
            'topic': 'Solana DePIN',
            'mentions': 2400,
            'sentiment': 'positive',
            'timestamp': datetime.now().isoformat(),
            'signal_strength': 'high'
        }
    ]
}

# Mock narratives
mock_narratives = [
    {
        'title': 'Solana DeFi Infrastructure Renaissance',
        'description': 'Major DeFi protocols on Solana showing significant growth with Jupiter leading TVL increases and new infrastructure projects gaining traction.',
        'evidence': ['Jupiter TVL surge +45%', 'Viral Web3 SDK adoption', 'DePIN discussions trending'],
        'signal_strength': 'high',
        'confidence': 85,
        'trend_direction': 'accelerating',
        'category': 'DeFi',
        'timeframe': 'medium-term',
        'build_ideas': [
            {
                'name': 'Solana DeFi Yield Aggregator',
                'description': 'Auto-optimize yields across Jupiter, Raydium, and other Solana DEXes',
                'target_audience': 'DeFi yield farmers',
                'technical_approach': 'Smart contracts + React frontend + Jupiter API integration',
                'unique_value_prop': 'Cross-protocol optimization with minimal transaction fees',
                'difficulty': 'Medium',
                'market_potential': 'High',
                'implementation_timeline': '8-10 weeks'
            },
            {
                'name': 'Solana DePIN Project Discovery',
                'description': 'Platform to discover and invest in emerging DePIN projects on Solana',
                'target_audience': 'Crypto investors interested in physical infrastructure',
                'technical_approach': 'Web app with on-chain data analysis and social sentiment',
                'unique_value_prop': 'First comprehensive DePIN project database for Solana',
                'difficulty': 'Easy',
                'market_potential': 'High',
                'implementation_timeline': '4-6 weeks'
            },
            {
                'name': 'Jupiter Trading Strategy Builder',
                'description': 'Visual strategy builder for automated trading on Jupiter DEX',
                'target_audience': 'Advanced traders and institutions',
                'technical_approach': 'Drag-and-drop interface + Jupiter API + strategy execution engine',
                'unique_value_prop': 'No-code trading automation specifically for Solana ecosystem',
                'difficulty': 'Hard',
                'market_potential': 'Medium',
                'implementation_timeline': '12-16 weeks'
            }
        ]
    },
    {
        'title': 'Solana Mobile Gaming Surge',
        'description': 'Increased gaming activity and mobile-first applications showing strong adoption patterns.',
        'evidence': ['Gaming repos trending', 'Mobile wallet integrations', 'NFT gaming volume spike'],
        'signal_strength': 'medium',
        'confidence': 72,
        'trend_direction': 'accelerating', 
        'category': 'Gaming',
        'timeframe': 'short-term',
        'build_ideas': [
            {
                'name': 'Solana Game Discovery Hub',
                'description': 'Steam-like platform for discovering and launching Solana blockchain games',
                'target_audience': 'Crypto gamers and NFT collectors',
                'technical_approach': 'Desktop app + web portal with wallet integration',
                'unique_value_prop': 'One-stop shop for all Solana gaming with integrated NFT management',
                'difficulty': 'Medium', 
                'market_potential': 'High',
                'implementation_timeline': '10-14 weeks'
            },
            {
                'name': 'Mobile-First NFT Game Builder',
                'description': 'No-code platform for creating mobile NFT games on Solana',
                'target_audience': 'Indie game developers and content creators',
                'technical_approach': 'Drag-and-drop game builder + Solana NFT minting + mobile SDK',
                'unique_value_prop': 'Easiest way to create blockchain games without coding',
                'difficulty': 'Hard',
                'market_potential': 'Medium',
                'implementation_timeline': '16-20 weeks'
            }
        ]
    }
]

console = Console()

def main():
    console.print("[bold green]🚀 Solana Narrative Detection Tool - Test Mode[/bold green]")
    console.print("Using mock data to demonstrate functionality...")
    
    # Create report structure
    report = {
        'meta': {
            'generated_at': datetime.now().isoformat(),
            'tool_version': '1.0.0-test',
            'analysis_period_days': 7,
            'total_signals_collected': sum(len(signals) for signals in mock_signals.values()),
            'narratives_identified': len(mock_narratives)
        },
        'executive_summary': f"""
        Test analysis of {sum(len(signals) for signals in mock_signals.values())} signals across the Solana ecosystem reveals {len(mock_narratives)} emerging narratives.
        
        The strongest signal points to: "{mock_narratives[0]['title']}" (Confidence: {mock_narratives[0]['confidence']}%)
        - {mock_narratives[0]['description']}
        
        Key Findings:
        - 2 high-confidence narratives identified
        - 3 high-strength signals detected 
        - Primary categories: DeFi, Gaming
        
        Recommendation: Focus on DeFi infrastructure and mobile gaming opportunities with immediate attention to yield optimization tools.
        """.strip(),
        'detected_narratives': mock_narratives,
        'signal_sources': {
            source: {
                'total_signals': len(signals),
                'top_signals': [
                    {
                        'type': s.get('type'),
                        'description': s.get('description', s.get('topic', s.get('protocol', '')))[:100],
                        'strength': s.get('signal_strength')
                    }
                    for s in signals
                ]
            }
            for source, signals in mock_signals.items()
        },
        'recommendations': [
            {
                'type': 'immediate_opportunity',
                'narrative': mock_narratives[0]['title'],
                'recommendation': f"High-confidence narrative. Consider immediate development of DeFi yield optimization tools. The market appears ready for innovation in cross-protocol yield farming."
            },
            {
                'type': 'development',
                'recommendation': f'{sum(len(n.get("build_ideas", [])) for n in mock_narratives)} specific build ideas generated. Prioritize ideas with "Easy" difficulty and "High" market potential for quick wins.'
            }
        ]
    }
    
    # Save report
    with open('test_report.json', 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    console.print("\n✅ [green]Test report saved to test_report.json[/green]")
    
    # Display summary
    from rich.table import Table
    
    table = Table(title="🔥 Detected Solana Narratives (Test Mode)")
    table.add_column("Rank", style="cyan")
    table.add_column("Narrative", style="magenta")
    table.add_column("Confidence", style="green")
    table.add_column("Signal Strength", style="yellow") 
    table.add_column("Build Ideas", style="blue")
    
    for i, narrative in enumerate(mock_narratives, 1):
        table.add_row(
            str(i),
            narrative['title'][:40] + "..." if len(narrative['title']) > 40 else narrative['title'],
            f"{narrative['confidence']}%",
            narrative['signal_strength'],
            str(len(narrative['build_ideas']))
        )
    
    console.print("\n")
    console.print(table)
    
    console.print("\n[yellow]This is a test run with mock data. Run 'python main.py' for real data collection.[/yellow]")

if __name__ == "__main__":
    main()