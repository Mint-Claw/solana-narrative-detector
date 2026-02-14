"""
Report generator for Solana narrative detection results
"""

import json
from datetime import datetime
from typing import List, Dict, Any

class ReportGenerator:
    """Generates comprehensive reports from narrative analysis"""
    
    def generate_report(self, narratives: List[Dict[str, Any]], signals: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate a comprehensive narrative report"""
        
        # Sort narratives by confidence score
        sorted_narratives = sorted(
            narratives, 
            key=lambda x: x.get('confidence', 0), 
            reverse=True
        )
        
        # Generate summary statistics
        stats = self._generate_stats(signals, sorted_narratives)
        
        # Create the main report
        report = {
            'meta': {
                'generated_at': datetime.now().isoformat(),
                'tool_version': '1.0.0',
                'analysis_period_days': 7,
                'total_signals_collected': stats['total_signals'],
                'narratives_identified': len(sorted_narratives)
            },
            'executive_summary': self._generate_executive_summary(sorted_narratives, stats),
            'detected_narratives': sorted_narratives,
            'signal_sources': self._summarize_signal_sources(signals),
            'methodology': {
                'data_sources': [
                    'DeFiLlama - Protocol TVL and DeFi metrics',
                    'GitHub - Repository activity and developer engagement', 
                    'Social Media - RSS feeds and trending topics',
                    'Dune Analytics - On-chain transaction data'
                ],
                'analysis_approach': 'AI-powered clustering and trend detection',
                'signal_scoring': 'Multi-factor scoring based on volume, velocity, and novelty'
            },
            'recommendations': self._generate_recommendations(sorted_narratives)
        }
        
        return report
    
    def _generate_stats(self, signals: Dict[str, List[Dict[str, Any]]], narratives: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics"""
        total_signals = sum(len(source_signals) for source_signals in signals.values())
        
        # Count signals by strength
        signal_strengths = {'high': 0, 'medium': 0, 'low': 0}
        for source_signals in signals.values():
            for signal in source_signals:
                strength = signal.get('signal_strength', 'medium')
                if strength in signal_strengths:
                    signal_strengths[strength] += 1
        
        # Count narratives by confidence
        high_confidence = len([n for n in narratives if n.get('confidence', 0) >= 70])
        medium_confidence = len([n for n in narratives if 40 <= n.get('confidence', 0) < 70])
        low_confidence = len([n for n in narratives if n.get('confidence', 0) < 40])
        
        return {
            'total_signals': total_signals,
            'signal_strengths': signal_strengths,
            'narrative_confidence': {
                'high': high_confidence,
                'medium': medium_confidence,
                'low': low_confidence
            }
        }
    
    def _generate_executive_summary(self, narratives: List[Dict[str, Any]], stats: Dict[str, Any]) -> str:
        """Generate executive summary of findings"""
        
        if not narratives:
            return "No significant narratives detected in the current analysis period."
        
        top_narrative = narratives[0]
        high_conf_count = stats['narrative_confidence']['high']
        
        summary = f"""
        Analysis of {stats['total_signals']} signals across the Solana ecosystem reveals {len(narratives)} emerging narratives.
        
        The strongest signal points to: "{top_narrative['title']}" (Confidence: {top_narrative.get('confidence', 0):.0f}%)
        - {top_narrative.get('description', 'No description available')}
        
        Key Findings:
        - {high_conf_count} high-confidence narratives identified
        - {stats['signal_strengths']['high']} high-strength signals detected
        - Primary categories: {', '.join(set(n.get('category', 'General') for n in narratives[:3]))}
        
        Recommendation: Focus on the top 3 narratives for immediate opportunities, with particular attention to {top_narrative.get('category', 'the leading category')}.
        """.strip()
        
        return summary
    
    def _summarize_signal_sources(self, signals: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Summarize signal sources and their contributions"""
        source_summary = {}
        
        for source, source_signals in signals.items():
            # Count by signal type
            type_counts = {}
            for signal in source_signals:
                signal_type = signal.get('type', 'unknown')
                type_counts[signal_type] = type_counts.get(signal_type, 0) + 1
            
            # Count by strength
            strength_counts = {'high': 0, 'medium': 0, 'low': 0}
            for signal in source_signals:
                strength = signal.get('signal_strength', 'medium')
                if strength in strength_counts:
                    strength_counts[strength] += 1
            
            source_summary[source] = {
                'total_signals': len(source_signals),
                'signal_types': type_counts,
                'signal_strengths': strength_counts,
                'top_signals': [
                    {
                        'type': s.get('type'),
                        'description': s.get('description', s.get('title', ''))[:100],
                        'strength': s.get('signal_strength')
                    }
                    for s in sorted(source_signals, key=lambda x: x.get('signal_strength', '') == 'high', reverse=True)[:3]
                ]
            }
        
        return source_summary
    
    def _generate_recommendations(self, narratives: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if not narratives:
            return [{'type': 'general', 'recommendation': 'Continue monitoring for emerging signals'}]
        
        # Recommendations based on top narratives
        for i, narrative in enumerate(narratives[:3], 1):
            category = narrative.get('category', 'General')
            confidence = narrative.get('confidence', 0)
            
            if confidence >= 70:
                recommendations.append({
                    'type': 'immediate_opportunity',
                    'narrative': narrative['title'],
                    'recommendation': f"High-confidence narrative #{i}. Consider immediate development of related products. The market appears ready for innovation in {category.lower()}."
                })
            elif confidence >= 50:
                recommendations.append({
                    'type': 'monitor_closely', 
                    'narrative': narrative['title'],
                    'recommendation': f"Medium-confidence narrative #{i}. Monitor closely for signal strengthening. Prepare for potential opportunities in {category.lower()}."
                })
        
        # General strategic recommendations
        if len([n for n in narratives if n.get('trend_direction') == 'accelerating']) >= 2:
            recommendations.append({
                'type': 'strategic',
                'recommendation': 'Multiple accelerating narratives detected. Consider diversifying development efforts across top categories.'
            })
        
        # Build idea recommendations
        total_build_ideas = sum(len(n.get('build_ideas', [])) for n in narratives)
        if total_build_ideas > 0:
            recommendations.append({
                'type': 'development',
                'recommendation': f'{total_build_ideas} specific build ideas generated. Prioritize ideas with "Easy" difficulty and "High" market potential for quick wins.'
            })
        
        return recommendations
    
    def generate_markdown_report(self, report_data: Dict[str, Any]) -> str:
        """Generate a markdown version of the report for GitHub README"""
        
        md = f"""# Solana Narrative Detection Report

*Generated on {report_data['meta']['generated_at'][:10]}*

## 🎯 Executive Summary

{report_data['executive_summary']}

## 🔥 Top Narratives

"""
        
        for i, narrative in enumerate(report_data['detected_narratives'][:5], 1):
            md += f"""### {i}. {narrative['title']}
**Confidence:** {narrative.get('confidence', 0):.0f}% | **Category:** {narrative.get('category', 'General')} | **Trend:** {narrative.get('trend_direction', 'Unknown')}

{narrative.get('description', 'No description available')}

#### 💡 Build Ideas
"""
            for j, idea in enumerate(narrative.get('build_ideas', [])[:3], 1):
                md += f"""
{j}. **{idea.get('name', 'Unnamed Project')}**
   - {idea.get('description', 'No description')}
   - Target: {idea.get('target_audience', 'General users')}
   - Difficulty: {idea.get('difficulty', 'Unknown')} | Market Potential: {idea.get('market_potential', 'Unknown')}
"""
            
            md += "\n---\n\n"
        
        md += f"""## 📊 Data Sources

Analyzed **{report_data['meta']['total_signals_collected']} signals** from:
- DeFiLlama (DeFi protocols and TVL data)
- GitHub (Repository activity and trends)
- Social Media (RSS feeds and trending topics)  
- Dune Analytics (On-chain metrics)

## 🎯 Recommendations

"""
        
        for rec in report_data.get('recommendations', []):
            md += f"- **{rec['type'].replace('_', ' ').title()}:** {rec['recommendation']}\n"
        
        md += f"""
## 📈 Signal Summary

| Source | Total Signals | High Strength | Medium Strength | Low Strength |
|--------|---------------|---------------|-----------------|--------------|
"""
        
        for source, data in report_data.get('signal_sources', {}).items():
            strengths = data.get('signal_strengths', {})
            md += f"| {source.title()} | {data.get('total_signals', 0)} | {strengths.get('high', 0)} | {strengths.get('medium', 0)} | {strengths.get('low', 0)} |\n"
        
        md += f"""
---

*This report was generated by the Solana Narrative Detection Tool as part of a Superteam bounty submission.*
"""
        
        return md