#!/usr/bin/env python3
"""
Solana Narrative Detection Tool
Built for Superteam bounty - detects emerging narratives in Solana ecosystem
"""

import os
import json
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any
import click
from rich.console import Console
from rich.table import Table
from dotenv import load_dotenv

from src.data_collectors import (
    DefiLlamaCollector,
    GitHubCollector, 
    SocialCollector,
    DuneCollector
)
from src.analyzer import NarrativeAnalyzer
from src.report_generator import ReportGenerator

load_dotenv()
console = Console()

@click.command()
@click.option('--output', '-o', default='report.json', help='Output file for narrative report')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
@click.option('--days', '-d', default=7, help='Days of historical data to analyze')
def main(output: str, verbose: bool, days: int):
    """Solana Narrative Detection Tool - Identifies emerging narratives in the Solana ecosystem"""
    
    console.print("[bold green]🚀 Solana Narrative Detection Tool[/bold green]")
    console.print(f"Analyzing {days} days of Solana ecosystem data...")
    
    try:
        # Initialize components
        collectors = {
            'defi': DefiLlamaCollector(),
            'github': GitHubCollector(os.getenv('GITHUB_TOKEN')),
            'social': SocialCollector(),
            'dune': DuneCollector(os.getenv('DUNE_API_KEY'))
        }
        
        analyzer = NarrativeAnalyzer(
            openai_key=os.getenv('OPENAI_API_KEY'),
            anthropic_key=os.getenv('ANTHROPIC_API_KEY')
        )
        
        report_gen = ReportGenerator()
        
        # Collect data
        console.print("\n[blue]📊 Collecting data from multiple sources...[/blue]")
        all_signals = {}
        
        for name, collector in collectors.items():
            with console.status(f"Collecting {name} data..."):
                try:
                    signals = collector.collect_signals(days_back=days)
                    all_signals[name] = signals
                    console.print(f"✅ {name}: {len(signals)} signals collected")
                except Exception as e:
                    console.print(f"⚠️  {name}: Error - {str(e)}")
                    if verbose:
                        console.print(f"    Details: {e}")
        
        # Analyze narratives
        console.print("\n[blue]🧠 Analyzing signals for narratives...[/blue]")
        with console.status("Running AI analysis..."):
            narratives = analyzer.identify_narratives(all_signals)
        
        console.print(f"✅ Identified {len(narratives)} potential narratives")
        
        # Generate build ideas
        console.print("\n[blue]💡 Generating build ideas...[/blue]")
        enriched_narratives = []
        for narrative in narratives:
            with console.status(f"Generating ideas for: {narrative['title'][:50]}..."):
                build_ideas = analyzer.generate_build_ideas(narrative)
                narrative['build_ideas'] = build_ideas
                enriched_narratives.append(narrative)
        
        # Generate report
        report = report_gen.generate_report(enriched_narratives, all_signals)
        
        # Save output
        with open(output, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        console.print(f"\n✅ [green]Report saved to {output}[/green]")
        
        # Display summary
        display_summary(enriched_narratives)
        
    except KeyboardInterrupt:
        console.print("\n[red]❌ Interrupted by user[/red]")
    except Exception as e:
        console.print(f"\n[red]❌ Error: {str(e)}[/red]")
        if verbose:
            import traceback
            console.print(traceback.format_exc())

def display_summary(narratives: List[Dict[str, Any]]):
    """Display a summary table of detected narratives"""
    table = Table(title="🔥 Detected Solana Narratives")
    table.add_column("Rank", style="cyan")
    table.add_column("Narrative", style="magenta") 
    table.add_column("Confidence", style="green")
    table.add_column("Signal Strength", style="yellow")
    table.add_column("Build Ideas", style="blue")
    
    for i, narrative in enumerate(narratives[:10], 1):
        table.add_row(
            str(i),
            narrative['title'][:40] + "..." if len(narrative['title']) > 40 else narrative['title'],
            f"{narrative.get('confidence', 0):.1f}%",
            narrative.get('signal_strength', 'Medium'),
            str(len(narrative.get('build_ideas', [])))
        )
    
    console.print("\n")
    console.print(table)

if __name__ == "__main__":
    main()