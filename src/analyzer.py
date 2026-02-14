"""
AI-powered narrative analysis for Solana ecosystem signals
"""

import json
import openai
import anthropic
from typing import List, Dict, Any, Optional
from datetime import datetime
import time

class NarrativeAnalyzer:
    """Analyzes signals to identify narratives and generate build ideas"""
    
    def __init__(self, openai_key: Optional[str] = None, anthropic_key: Optional[str] = None):
        self.openai_client = openai.OpenAI(api_key=openai_key) if openai_key else None
        self.anthropic_client = anthropic.Anthropic(api_key=anthropic_key) if anthropic_key else None
        
    def identify_narratives(self, signals_by_source: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """Identify emerging narratives from collected signals"""
        
        # Prepare signal summary for AI analysis
        signal_summary = self._prepare_signal_summary(signals_by_source)
        
        prompt = f"""
        Analyze the following Solana ecosystem signals and identify emerging narratives. 
        Focus on trends that show acceleration, novelty, or significant momentum.
        
        SIGNALS:
        {signal_summary}
        
        For each narrative identified, provide:
        1. Title (concise, descriptive)
        2. Description (2-3 sentences explaining the narrative)
        3. Evidence (specific signals supporting this narrative)
        4. Signal_strength (high/medium/low based on data quality and volume)
        5. Confidence (0-100 percentage of how confident you are)
        6. Trend_direction (accelerating/stable/declining)
        7. Timeframe (short-term/medium-term/long-term opportunity)
        8. Category (DeFi, Gaming, Mobile, Infrastructure, Social, etc.)
        
        Return ONLY valid JSON with an array of narrative objects. No other text.
        Prioritize QUALITY over quantity - better to have 3-5 strong narratives than 10 weak ones.
        """
        
        try:
            if self.anthropic_client:
                response = self._call_anthropic(prompt)
            elif self.openai_client:
                response = self._call_openai(prompt)
            else:
                # Fallback to rule-based analysis
                return self._fallback_narrative_detection(signals_by_source)
                
            # Parse JSON response
            try:
                narratives = json.loads(response)
                if isinstance(narratives, list):
                    return narratives
                else:
                    return narratives.get('narratives', [])
            except json.JSONDecodeError:
                print("Warning: AI response was not valid JSON, using fallback")
                return self._fallback_narrative_detection(signals_by_source)
                
        except Exception as e:
            print(f"Error in AI narrative analysis: {e}")
            return self._fallback_narrative_detection(signals_by_source)
    
    def generate_build_ideas(self, narrative: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate 3-5 concrete build ideas for a given narrative"""
        
        prompt = f"""
        Given this Solana ecosystem narrative, generate 3-5 concrete product/project ideas that builders could create.
        
        NARRATIVE:
        Title: {narrative['title']}
        Description: {narrative['description']}
        Category: {narrative.get('category', 'General')}
        Evidence: {narrative.get('evidence', 'Not provided')}
        
        For each build idea, provide:
        1. Name (catchy, memorable product name)
        2. Description (1-2 sentences explaining what it does)
        3. Target_audience (who would use this)
        4. Technical_approach (high-level how it would be built)
        5. Unique_value_prop (what makes it different/better)
        6. Difficulty (Easy/Medium/Hard to build)
        7. Market_potential (Low/Medium/High)
        8. Implementation_timeline (weeks/months estimate)
        
        Focus on ideas that:
        - Are actually buildable by developers
        - Address real user needs emerging from this narrative
        - Have clear go-to-market potential
        - Leverage Solana's unique strengths
        
        Return ONLY valid JSON with an array of build idea objects. No other text.
        """
        
        try:
            if self.anthropic_client:
                response = self._call_anthropic(prompt)
            elif self.openai_client:
                response = self._call_openai(prompt)
            else:
                return self._fallback_build_ideas(narrative)
            
            # Parse JSON response
            try:
                ideas = json.loads(response)
                if isinstance(ideas, list):
                    return ideas
                else:
                    return ideas.get('build_ideas', [])
            except json.JSONDecodeError:
                print("Warning: AI response was not valid JSON for build ideas")
                return self._fallback_build_ideas(narrative)
                
        except Exception as e:
            print(f"Error generating build ideas: {e}")
            return self._fallback_build_ideas(narrative)
    
    def _prepare_signal_summary(self, signals_by_source: Dict[str, List[Dict[str, Any]]]) -> str:
        """Prepare a concise summary of signals for AI analysis"""
        summary = []
        
        for source, signals in signals_by_source.items():
            summary.append(f"\n=== {source.upper()} SIGNALS ===")
            
            # Group signals by type
            by_type = {}
            for signal in signals:
                signal_type = signal.get('type', 'unknown')
                if signal_type not in by_type:
                    by_type[signal_type] = []
                by_type[signal_type].append(signal)
            
            for signal_type, type_signals in by_type.items():
                summary.append(f"\n{signal_type.upper()}:")
                for signal in type_signals[:5]:  # Limit to top 5 per type
                    desc = signal.get('description', signal.get('title', ''))[:100]
                    strength = signal.get('signal_strength', 'medium')
                    summary.append(f"  - [{strength}] {desc}")
                    
                    # Add relevant metrics
                    if 'change_percent' in signal:
                        summary.append(f"    Change: {signal['change_percent']:.1f}%")
                    if 'value' in signal:
                        summary.append(f"    Value: {signal['value']:,}")
        
        return '\n'.join(summary)[:4000]  # Limit length for AI context
    
    def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic API"""
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=4000,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception as e:
            print(f"Anthropic API error: {e}")
            raise
    
    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=4000,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI API error: {e}")
            raise
    
    def _fallback_narrative_detection(self, signals_by_source: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """Fallback rule-based narrative detection when AI is unavailable"""
        narratives = []
        
        # Analyze high-signal patterns
        all_signals = []
        for signals in signals_by_source.values():
            all_signals.extend(signals)
        
        # Group by categories/topics
        categories = {}
        for signal in all_signals:
            category = signal.get('category', signal.get('type', 'general'))
            if category not in categories:
                categories[category] = []
            categories[category].append(signal)
        
        # Generate narratives for categories with multiple strong signals
        for category, signals in categories.items():
            high_signals = [s for s in signals if s.get('signal_strength') == 'high']
            
            if len(high_signals) >= 2:  # At least 2 high-strength signals
                narratives.append({
                    'title': f"Growing {category.title()} Activity on Solana",
                    'description': f"Multiple strong signals indicate accelerating activity in {category}.",
                    'evidence': [s.get('description', s.get('title', ''))[:100] for s in high_signals[:3]],
                    'signal_strength': 'high' if len(high_signals) >= 3 else 'medium',
                    'confidence': min(80, 40 + len(high_signals) * 10),
                    'trend_direction': 'accelerating',
                    'category': category.title(),
                    'timeframe': 'medium-term'
                })
        
        return narratives[:5]  # Limit to top 5
    
    def _fallback_build_ideas(self, narrative: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fallback build ideas when AI is unavailable"""
        category = narrative.get('category', 'General').lower()
        
        # Template ideas based on category
        idea_templates = {
            'defi': [
                {
                    'name': 'Solana Yield Optimizer',
                    'description': 'Auto-compound yield farming across multiple Solana protocols',
                    'target_audience': 'DeFi power users',
                    'technical_approach': 'Smart contracts + React frontend',
                    'unique_value_prop': 'Cross-protocol optimization with minimal fees',
                    'difficulty': 'Medium',
                    'market_potential': 'High',
                    'implementation_timeline': '8-12 weeks'
                },
                {
                    'name': 'Solana Portfolio Tracker',
                    'description': 'Real-time portfolio tracking across all Solana DeFi positions',
                    'target_audience': 'DeFi investors',
                    'technical_approach': 'Web app with Solana RPC integration',
                    'unique_value_prop': 'Comprehensive Solana ecosystem coverage',
                    'difficulty': 'Easy',
                    'market_potential': 'Medium',
                    'implementation_timeline': '4-6 weeks'
                }
            ],
            'mobile': [
                {
                    'name': 'Solana Social Commerce',
                    'description': 'Mobile-first social commerce platform with crypto payments',
                    'target_audience': 'Gen Z consumers',
                    'technical_approach': 'React Native + Solana Pay',
                    'unique_value_prop': 'Instant crypto payments with social features',
                    'difficulty': 'Hard',
                    'market_potential': 'High',
                    'implementation_timeline': '16-20 weeks'
                }
            ],
            'gaming': [
                {
                    'name': 'Solana Game Launcher',
                    'description': 'Steam-like launcher for Solana blockchain games',
                    'target_audience': 'Crypto gamers',
                    'technical_approach': 'Electron app + web3 integration',
                    'unique_value_prop': 'Unified gaming experience with NFT management',
                    'difficulty': 'Medium',
                    'market_potential': 'High',
                    'implementation_timeline': '12-16 weeks'
                }
            ]
        }
        
        # Return relevant templates or generic ones
        if category in idea_templates:
            return idea_templates[category]
        else:
            return [
                {
                    'name': f'Solana {narrative["title"].split()[0]} Tool',
                    'description': f'Tool to leverage the {narrative["title"].lower()} trend',
                    'target_audience': 'Solana developers and users',
                    'technical_approach': 'Web application with Solana integration',
                    'unique_value_prop': 'First to market in this emerging narrative',
                    'difficulty': 'Medium',
                    'market_potential': 'Medium',
                    'implementation_timeline': '8-12 weeks'
                },
                {
                    'name': f'{narrative["category"]} Analytics Dashboard',
                    'description': f'Real-time analytics for the {narrative["category"].lower()} space',
                    'target_audience': 'Analysts and traders',
                    'technical_approach': 'Dashboard with API integrations',
                    'unique_value_prop': 'Comprehensive data aggregation',
                    'difficulty': 'Easy',
                    'market_potential': 'Medium',
                    'implementation_timeline': '4-8 weeks'
                }
            ]