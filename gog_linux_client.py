#!/usr/bin/env python3
"""
GOG Linux Gaming Client
A proof of concept demonstrating a native Linux client for GOG games
"""

import json
import sys
import subprocess
import time
from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class Game:
    """Represents a GOG game with Linux support details"""
    title: str
    price: str
    linux_support: bool
    platforms: List[str]
    genres: List[str]
    url: str
    rating: int
    release_date: int

class GOGLinuxClient:
    """Linux-focused GOG gaming client"""
    
    BASE_URL = "https://www.gog.com"
    API_ENDPOINT = "/games/ajax/filtered"
    
    def fetch_games(self, page: int = 1, limit: int = 50) -> Optional[Dict]:
        """Fetch games from GOG API using curl"""
        try:
            url = f"{self.BASE_URL}{self.API_ENDPOINT}?limit={limit}&page={page}"
            
            result = subprocess.run([
                'curl', '-s', '-L', 
                '-H', 'User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
                '-H', 'Accept: application/json',
                url
            ], capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0 and result.stdout:
                try:
                    return json.loads(result.stdout)
                except json.JSONDecodeError as e:
                    print(f"JSON Error: {e}")
                    return None
            else:
                print(f"Curl Error: {result.stderr}")
                return None
        
        except Exception as e:
            print(f"API Error: {e}")
            return None
    
    def parse_game_data(self, raw_data: Dict) -> List[Game]:
        """Parse raw API response into Game objects"""
        games = []
        
        for product in raw_data.get('products', []):
            if not product.get('isGame', False):
                continue
                
            # Extract platform support
            works_on = product.get('worksOn', {})
            platforms = [platform for platform, supported in works_on.items() if supported]
            linux_support = works_on.get('Linux', False)
            
            # Extract pricing
            price_info = product.get('price', {})
            if price_info.get('isFree', False):
                price = "Free"
            else:
                amount = price_info.get('amount', '0.00')
                currency = price_info.get('symbol', '$')
                price = f"{currency}{amount}"
            
            # Clean up title
            title = product.get('title', 'Unknown').strip()
            if title.startswith(' '):
                title = title[1:]  # Remove leading space
            
            game = Game(
                title=title,
                price=price,
                linux_support=linux_support,
                platforms=platforms,
                genres=product.get('genres', []),
                url=f"{self.BASE_URL}{product.get('url', '')}",
                rating=product.get('rating', 0),
                release_date=product.get('releaseDate', 0)
            )
            
            games.append(game)
        
        return games
    
    def get_linux_games(self, max_pages: int = 5) -> List[Game]:
        """Get all Linux-compatible games"""
        all_games = []
        
        print(f"Scanning GOG catalog for Linux games...")
        
        for page in range(1, max_pages + 1):
            print(f"Fetching page {page}/{max_pages}...", end=' ')
            
            data = self.fetch_games(page=page, limit=20)
            if not data:
                print("Failed")
                break
                
            games = self.parse_game_data(data)
            linux_games = [game for game in games if game.linux_support]
            
            all_games.extend(linux_games)
            print(f"Found {len(linux_games)} Linux games")
            
            # Check if we've reached the end
            total_pages = data.get('totalPages', 0)
            if page >= total_pages or total_pages == 0:
                print(f"Reached end of catalog (page {page}/{total_pages})")
                break
                
            time.sleep(0.3)  # Rate limiting
        
        return all_games
    
    def display_games(self, games: List[Game], sort_by: str = 'title'):
        """Display games in a formatted table"""
        if not games:
            print("No Linux games found.")
            return
        
        # Sort games
        if sort_by == 'price':
            games.sort(key=lambda g: 0 if g.price == 'Free' else float(g.price.replace('$', '').replace(',', '')))
        elif sort_by == 'rating':
            games.sort(key=lambda g: g.rating, reverse=True)
        else:
            games.sort(key=lambda g: g.title.lower())
        
        print(f"\nLinux Games Found: {len(games)}")
        print("=" * 100)
        print(f"{'Title':<50} {'Price':<10} {'Rating':<8} {'Genres':<30}")
        print("-" * 100)
        
        for game in games:
            title = game.title[:48] + ".." if len(game.title) > 50 else game.title
            genres = ", ".join(game.genres[:3])  # Show first 3 genres
            if len(game.genres) > 3:
                genres += "..."
            genres = genres[:28] + ".." if len(genres) > 30 else genres
            
            print(f"{title:<50} {game.price:<10} {game.rating:<8} {genres:<30}")
    
    def filter_games(self, games: List[Game], genre: str = None, price_max: float = None) -> List[Game]:
        """Filter games by genre or price"""
        filtered = games
        
        if genre:
            filtered = [g for g in filtered if any(genre.lower() in g_genre.lower() for g_genre in g.genres)]
        
        if price_max is not None:
            filtered = [g for g in filtered if g.price == 'Free' or 
                       (g.price.replace('$', '').replace(',', '').replace('.', '').isdigit() and 
                        float(g.price.replace('$', '').replace(',', '')) <= price_max)]
        
        return filtered
    
    def get_game_stats(self, games: List[Game]) -> Dict:
        """Generate statistics about Linux game support"""
        total_games = len(games)
        free_games = len([g for g in games if g.price == 'Free'])
        
        # Price ranges
        paid_games = [g for g in games if g.price != 'Free']
        if paid_games:
            try:
                prices = []
                for g in paid_games:
                    price_str = g.price.replace('$', '').replace(',', '')
                    if price_str.replace('.', '').isdigit():
                        prices.append(float(price_str))
                
                if prices:
                    avg_price = sum(prices) / len(prices)
                    min_price = min(prices)
                    max_price = max(prices)
                else:
                    avg_price = min_price = max_price = 0
            except:
                avg_price = min_price = max_price = 0
        else:
            avg_price = min_price = max_price = 0
        
        # Genre distribution
        all_genres = []
        for game in games:
            all_genres.extend(game.genres)
        
        genre_counts = {}
        for genre in all_genres:
            genre_counts[genre] = genre_counts.get(genre, 0) + 1
        
        top_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_games': total_games,
            'free_games': free_games,
            'paid_games': len(paid_games),
            'avg_price': avg_price,
            'min_price': min_price,
            'max_price': max_price,
            'top_genres': top_genres
        }
    
    def display_stats(self, stats: Dict):
        """Display Linux gaming statistics"""
        print(f"\nLinux Gaming Statistics")
        print("=" * 40)
        print(f"Total Linux Games: {stats['total_games']}")
        print(f"Free Games: {stats['free_games']}")
        print(f"Paid Games: {stats['paid_games']}")
        
        if stats['paid_games'] > 0 and stats['avg_price'] > 0:
            print(f"Average Price: ${stats['avg_price']:.2f}")
            print(f"Price Range: ${stats['min_price']:.2f} - ${stats['max_price']:.2f}")
        
        if stats['top_genres']:
            print(f"\nTop Genres:")
            for genre, count in stats['top_genres']:
                print(f"  {genre}: {count} games")

def main():
    """Main application entry point"""
    client = GOGLinuxClient()
    
    # Command line argument parsing
    sort_by = 'title'
    show_stats = False
    max_pages = 5
    genre_filter = None
    price_filter = None
    
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if arg in ['--sort-price', '-p']:
                sort_by = 'price'
            elif arg in ['--sort-rating', '-r']:
                sort_by = 'rating'
            elif arg in ['--stats', '-s']:
                show_stats = True
            elif arg.startswith('--pages='):
                try:
                    max_pages = int(arg.split('=')[1])
                except:
                    pass
            elif arg.startswith('--genre='):
                genre_filter = arg.split('=')[1]
            elif arg.startswith('--max-price='):
                try:
                    price_filter = float(arg.split('=')[1])
                except:
                    pass
            elif arg in ['--help', '-h']:
                print("GOG Linux Client - Native Linux Gaming Client PoC")
                print("Usage: python gog_linux_client.py [options]")
                print("Options:")
                print("  -p, --sort-price      Sort by price")
                print("  -r, --sort-rating     Sort by rating")
                print("  -s, --stats           Show statistics")
                print("  --pages=N             Scan N pages (default: 5)")
                print("  --genre=GENRE         Filter by genre")
                print("  --max-price=PRICE     Filter by max price")
                print("  -h, --help            Show this help")
                return
    
    # Fetch and display Linux games
    games = client.get_linux_games(max_pages=max_pages)
    
    if games:
        # Apply filters
        if genre_filter or price_filter:
            original_count = len(games)
            games = client.filter_games(games, genre=genre_filter, price_max=price_filter)
            print(f"Filtered from {original_count} to {len(games)} games")
        
        client.display_games(games, sort_by=sort_by)
        
        if show_stats:
            stats = client.get_game_stats(games)
            client.display_stats(stats)
        
        print(f"\nTotal Linux-compatible games found: {len(games)}")
        print("This demonstrates GOG's Linux gaming ecosystem")
        print("Run with --pages=20 to scan more of the catalog")
        
        # Show example of what a full client would offer
        print(f"\nNative Linux Client Features Demonstrated:")
        print(f"- Real-time catalog scanning")
        print(f"- Linux compatibility filtering")
        print(f"- Price and genre filtering")  
        print(f"- Game library statistics")
        print(f"- Multiple sorting options")
        
    else:
        print("Could not retrieve game data from GOG API")
        print("Make sure you have curl installed and internet connectivity")

if __name__ == "__main__":
    main()