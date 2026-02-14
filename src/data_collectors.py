"""
Data collectors for various Solana ecosystem signals
"""

import requests
import time
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
import feedparser
from bs4 import BeautifulSoup

class BaseCollector(ABC):
    """Base class for data collectors"""
    
    @abstractmethod
    def collect_signals(self, days_back: int = 7) -> List[Dict[str, Any]]:
        """Collect signals from the data source"""
        pass

class DefiLlamaCollector(BaseCollector):
    """Collector for DeFiLlama Solana ecosystem data"""
    
    def __init__(self):
        self.base_url = "https://api.llama.fi"
        
    def collect_signals(self, days_back: int = 7) -> List[Dict[str, Any]]:
        """Collect DeFi signals from DeFiLlama"""
        signals = []
        
        try:
            # Get Solana protocols
            protocols_url = f"{self.base_url}/protocols"
            response = requests.get(protocols_url, timeout=10)
            response.raise_for_status()
            
            protocols = response.json()
            solana_protocols = [p for p in protocols if 'Solana' in p.get('chains', [])]
            
            # Get TVL data for top protocols
            for protocol in solana_protocols[:20]:  # Limit to top 20
                try:
                    protocol_url = f"{self.base_url}/protocol/{protocol['slug']}"
                    proto_response = requests.get(protocol_url, timeout=10)
                    proto_data = proto_response.json()
                    
                    # Extract TVL trend
                    tvl_data = proto_data.get('tvl', [])
                    if len(tvl_data) >= 2:
                        recent_tvl = tvl_data[-1]['totalLiquidityUSD']
                        week_ago_tvl = tvl_data[-min(7, len(tvl_data))]['totalLiquidityUSD']
                        
                        change_pct = ((recent_tvl - week_ago_tvl) / week_ago_tvl * 100) if week_ago_tvl > 0 else 0
                        
                        signals.append({
                            'source': 'defi_llama',
                            'type': 'tvl_change',
                            'protocol': protocol['name'],
                            'category': protocol.get('category', 'Unknown'),
                            'change_percent': change_pct,
                            'current_tvl': recent_tvl,
                            'timestamp': datetime.now().isoformat(),
                            'signal_strength': 'high' if abs(change_pct) > 20 else 'medium' if abs(change_pct) > 10 else 'low'
                        })
                        
                        # Look for unusual activity patterns
                        if abs(change_pct) > 50:  # Significant change
                            signals.append({
                                'source': 'defi_llama',
                                'type': 'unusual_activity',
                                'protocol': protocol['name'],
                                'description': f"Large TVL change: {change_pct:.1f}%",
                                'change_percent': change_pct,
                                'timestamp': datetime.now().isoformat(),
                                'signal_strength': 'high'
                            })
                    
                    time.sleep(0.5)  # Rate limiting
                    
                except Exception as e:
                    print(f"Error collecting protocol {protocol['name']}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error collecting DeFi data: {e}")
        
        return signals

class GitHubCollector(BaseCollector):
    """Collector for GitHub Solana development activity"""
    
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token
        self.headers = {'Authorization': f'token {github_token}'} if github_token else {}
        
    def collect_signals(self, days_back: int = 7) -> List[Dict[str, Any]]:
        """Collect GitHub development signals"""
        signals = []
        
        try:
            # Search for trending Solana repos
            query = "solana language:rust created:>2024-01-01"
            search_url = f"https://api.github.com/search/repositories"
            
            params = {
                'q': query,
                'sort': 'updated',
                'order': 'desc',
                'per_page': 50
            }
            
            response = requests.get(search_url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                repos = response.json()['items']
                
                for repo in repos:
                    # Get recent activity
                    commits_url = f"https://api.github.com/repos/{repo['full_name']}/commits"
                    since_date = (datetime.now() - timedelta(days=days_back)).isoformat()
                    
                    try:
                        commits_response = requests.get(
                            commits_url, 
                            headers=self.headers,
                            params={'since': since_date, 'per_page': 100},
                            timeout=10
                        )
                        
                        if commits_response.status_code == 200:
                            commits = commits_response.json()
                            
                            signals.append({
                                'source': 'github',
                                'type': 'repo_activity',
                                'repo_name': repo['full_name'],
                                'description': repo.get('description', ''),
                                'stars': repo['stargazers_count'],
                                'recent_commits': len(commits),
                                'topics': repo.get('topics', []),
                                'language': repo.get('language'),
                                'timestamp': datetime.now().isoformat(),
                                'signal_strength': 'high' if len(commits) > 20 else 'medium' if len(commits) > 5 else 'low'
                            })
                            
                            # Check for viral growth
                            if repo['stargazers_count'] > 100:
                                signals.append({
                                    'source': 'github',
                                    'type': 'viral_repo',
                                    'repo_name': repo['full_name'],
                                    'stars': repo['stargazers_count'],
                                    'description': f"Popular Solana repo: {repo.get('description', '')}",
                                    'topics': repo.get('topics', []),
                                    'timestamp': datetime.now().isoformat(),
                                    'signal_strength': 'high'
                                })
                        
                        time.sleep(1)  # Rate limiting
                        
                    except Exception as e:
                        print(f"Error getting commits for {repo['full_name']}: {e}")
                        continue
            
        except Exception as e:
            print(f"Error collecting GitHub data: {e}")
        
        return signals

class SocialCollector(BaseCollector):
    """Collector for social media signals (Twitter/X, Reddit, etc.)"""
    
    def collect_signals(self, days_back: int = 7) -> List[Dict[str, Any]]:
        """Collect social media signals"""
        signals = []
        
        # For now, we'll collect from RSS feeds and public APIs
        # In a production version, you'd integrate with Twitter API v2
        
        try:
            # Collect from Solana Labs blog/news
            rss_feeds = [
                "https://solana.com/news/rss.xml",
                "https://medium.com/feed/solana-labs"
            ]
            
            for feed_url in rss_feeds:
                try:
                    feed = feedparser.parse(feed_url)
                    
                    for entry in feed.entries[:10]:  # Recent entries
                        pub_date = datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') else datetime.now()
                        
                        if (datetime.now() - pub_date).days <= days_back:
                            signals.append({
                                'source': 'social_rss',
                                'type': 'news_article',
                                'title': entry.title,
                                'summary': entry.get('summary', '')[:500],
                                'link': entry.link,
                                'published': pub_date.isoformat(),
                                'timestamp': datetime.now().isoformat(),
                                'signal_strength': 'medium'
                            })
                    
                except Exception as e:
                    print(f"Error parsing RSS feed {feed_url}: {e}")
            
            # Mock social signals for demonstration
            # In reality, you'd use Twitter API, Reddit API, etc.
            mock_social_signals = [
                {
                    'source': 'social_mock',
                    'type': 'trending_topic',
                    'topic': 'Solana Mobile',
                    'mentions': 1250,
                    'sentiment': 'positive',
                    'description': 'Increased discussions about Solana mobile applications',
                    'timestamp': datetime.now().isoformat(),
                    'signal_strength': 'high'
                },
                {
                    'source': 'social_mock', 
                    'type': 'influencer_mention',
                    'influencer': '@solana',
                    'topic': 'DePIN',
                    'engagement': 5000,
                    'description': 'Official Solana account highlighting DePIN projects',
                    'timestamp': datetime.now().isoformat(),
                    'signal_strength': 'high'
                }
            ]
            
            signals.extend(mock_social_signals)
            
        except Exception as e:
            print(f"Error collecting social data: {e}")
        
        return signals

class DuneCollector(BaseCollector):
    """Collector for on-chain data via Dune Analytics"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.base_url = "https://api.dune.com/api/v1"
        
    def collect_signals(self, days_back: int = 7) -> List[Dict[str, Any]]:
        """Collect on-chain signals from Dune"""
        signals = []
        
        if not self.api_key:
            # Return mock data when no API key
            mock_signals = [
                {
                    'source': 'dune_mock',
                    'type': 'transaction_volume',
                    'metric': 'daily_transactions',
                    'value': 25000000,
                    'change_7d': 15.3,
                    'description': 'Solana daily transaction volume trending up',
                    'timestamp': datetime.now().isoformat(),
                    'signal_strength': 'high'
                },
                {
                    'source': 'dune_mock',
                    'type': 'new_tokens',
                    'metric': 'tokens_created_24h', 
                    'value': 1200,
                    'description': 'High token creation activity on Solana',
                    'timestamp': datetime.now().isoformat(),
                    'signal_strength': 'medium'
                },
                {
                    'source': 'dune_mock',
                    'type': 'dex_volume',
                    'metric': 'total_dex_volume_24h',
                    'value': 850000000,
                    'change_7d': 22.1,
                    'description': 'DEX trading volume surge on Solana',
                    'timestamp': datetime.now().isoformat(),
                    'signal_strength': 'high'
                }
            ]
            signals.extend(mock_signals)
            return signals
        
        # If API key is available, make actual Dune queries
        headers = {'X-Dune-API-Key': self.api_key}
        
        try:
            # Example queries - you'd customize these for specific Solana metrics
            queries = [
                {"query_id": "12345", "name": "solana_daily_txns"},
                {"query_id": "67890", "name": "solana_dex_volume"}
            ]
            
            for query in queries:
                try:
                    url = f"{self.base_url}/query/{query['query_id']}/results"
                    response = requests.get(url, headers=headers, timeout=30)
                    
                    if response.status_code == 200:
                        data = response.json()
                        results = data.get('result', {}).get('rows', [])
                        
                        if results:
                            latest = results[-1]
                            signals.append({
                                'source': 'dune',
                                'type': 'onchain_metric',
                                'query_name': query['name'],
                                'data': latest,
                                'timestamp': datetime.now().isoformat(),
                                'signal_strength': 'high'
                            })
                    
                    time.sleep(1)  # Rate limiting
                    
                except Exception as e:
                    print(f"Error querying Dune {query['name']}: {e}")
                    
        except Exception as e:
            print(f"Error collecting Dune data: {e}")
        
        return signals