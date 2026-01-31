# GOG Linux Gaming Client

A proof of concept native Linux client for GOG (Good Old Games) that demonstrates advanced Linux gaming ecosystem features.

## What it does

Scans the GOG game catalog in real-time, filters for Linux-compatible games, and provides detailed analysis of the Linux gaming ecosystem on GOG. Shows pricing, genres, ratings, and statistics to demonstrate what a native Linux GOG client could offer.

## Setup

Requirements:
- Python 3.6+
- curl (for API requests)

```bash
# Clone and run
git clone https://github.com/zscole/ai-poc-2026-01-31-gog-linux-client.git
cd ai-poc-2026-01-31-gog-linux-client
python3 gog_linux_client.py --help
```

## Usage

```bash
# Basic scan (5 pages)
python3 gog_linux_client.py

# Extended scan with statistics
python3 gog_linux_client.py --stats --pages=20

# Filter by genre
python3 gog_linux_client.py --genre=Strategy

# Filter by price and sort
python3 gog_linux_client.py --max-price=10 --sort-price

# Sort by rating
python3 gog_linux_client.py --sort-rating --stats
```

Features demonstrated:
- Real-time GOG catalog scanning
- Linux compatibility detection
- Price and genre filtering
- Game library statistics
- Multiple sorting options
- Native Linux client experience

## Source

Built as a response to GOG's announcement of native Linux client development. Uses the actual GOG API to demonstrate practical Linux gaming ecosystem analysis and client features that would benefit Linux gamers.