"""
Parse Google Takeout watch-history.html — zero API, zero yt-dlp.
"""
import re
from datetime import datetime
from bs4 import BeautifulSoup
from collections import defaultdict

# French month mapping
MOIS_FR = {
    'janv.': 1, 'jan.': 1, 'janvier': 1,
    'févr.': 2, 'fév.': 2, 'février': 2,
    'mars': 3,
    'avr.': 4, 'avril': 4,
    'mai': 5,
    'juin': 6,
    'juil.': 7, 'juillet': 7,
    'août': 8,
    'sept.': 9, 'septembre': 9,
    'oct.': 10, 'octobre': 10,
    'nov.': 11, 'novembre': 11,
    'déc.': 12, 'décembre': 12,
}

# English month mapping
MOIS_EN = {
    'jan': 1, 'jan.': 1, 'january': 1,
    'feb': 2, 'feb.': 2, 'february': 2,
    'mar': 3, 'mar.': 3, 'march': 3,
    'apr': 4, 'apr.': 4, 'april': 4,
    'may': 5,
    'jun': 6, 'jun.': 6, 'june': 6,
    'jul': 7, 'jul.': 7, 'july': 7,
    'aug': 8, 'aug.': 8, 'august': 8,
    'sep': 9, 'sep.': 9, 'sept': 9, 'sept.': 9, 'september': 9,
    'oct': 10, 'oct.': 10, 'october': 10,
    'nov': 11, 'nov.': 11, 'november': 11,
    'dec': 12, 'dec.': 12, 'december': 12,
}

ALL_MONTHS = {**MOIS_FR, **MOIS_EN}


def parse_french_date(raw):
    """Parse '17 déc. 2025, 13:31:57' or similar into datetime."""
    if not raw:
        return None
    raw = raw.strip()

    # Pattern: DD month YYYY, HH:MM:SS
    match = re.match(r'(\d{1,2})\s+([a-zA-Zéûô.]+)\s+(\d{4}),?\s+(\d{2}):(\d{2}):(\d{2})', raw)
    if not match:
        return None

    day = int(match.group(1))
    month_str = match.group(2).lower().rstrip('.')
    year = int(match.group(3))
    hour = int(match.group(4))
    minute = int(match.group(5))
    second = int(match.group(6))

    # Try with and without dot
    month = ALL_MONTHS.get(month_str) or ALL_MONTHS.get(month_str + '.')
    if not month:
        return None

    if day > 31 or day < 1:
        return None

    try:
        return datetime(year, month, day, hour, minute, second)
    except ValueError:
        return None


def parse_html(html_content):
    """
    Parse watch-history.html content.
    Returns list of dicts: {channel_name, video_title, watched_at, video_url}
    """
    soup = BeautifulSoup(html_content, 'lxml')
    divs = soup.find_all('div', {
        'class': 'content-cell mdl-cell mdl-cell--6-col mdl-typography--body-1'
    })

    entries = []
    for div in divs:
        links = div.find_all('a')
        if not links:
            continue

        video_link = None
        channel_link = None
        for link in links:
            href = link.get('href', '')
            if 'youtube.com/watch' in href:
                video_link = link
            elif 'youtube.com/channel' in href:
                channel_link = link

        if not video_link:
            continue

        video_title = video_link.text.strip()
        channel_name = channel_link.text.strip() if channel_link else None
        video_url = video_link.get('href', '')

        # Extract date
        full_text = div.text.strip()
        date_match = re.search(
            r'(\d{1,2}\s+[a-zA-Zéûô.]+\s+\d{4},?\s+\d{2}:\d{2}:\d{2})',
            full_text
        )
        date_raw = date_match.group(1) if date_match else ''
        watched_at = parse_french_date(date_raw)

        # Skip entries without channel (likely ads)
        if not channel_name:
            continue

        entries.append({
            'channel_name': channel_name,
            'video_title': video_title,
            'watched_at': watched_at,
            'video_url': video_url,
        })

    return entries


def build_analytics(entries, classifications):
    """
    From parsed entries + channel classifications, build all analytics data.
    Returns dict with all dashboard data.
    """
    # Filter out ads and entries without dates
    valid = [
        e for e in entries
        if e['watched_at'] and classifications.get(e['channel_name']) != 'Pub/Marque'
    ]

    if not valid:
        return None

    # Basic stats
    years = sorted(set(e['watched_at'].year for e in valid))
    total_videos = len(valid)
    total_channels = len(set(e['channel_name'] for e in valid))
    year_range = f"{min(years)}–{max(years)}"

    # Quarterly data
    quarterly = defaultdict(lambda: defaultdict(int))
    for e in valid:
        yr = e['watched_at'].year
        qtr = (e['watched_at'].month - 1) // 3 + 1
        cat = classifications.get(e['channel_name'], 'Divertissement')
        quarterly[(yr, qtr)][cat] += 1

    quarterly_data = []
    for (yr, qtr), cats in sorted(quarterly.items()):
        for cat, count in cats.items():
            quarterly_data.append({
                'yr': yr, 'qtr': qtr, 'category': cat, 'videos': count
            })

    # Yearly summary
    yearly = defaultdict(lambda: defaultdict(int))
    for e in valid:
        yr = e['watched_at'].year
        cat = classifications.get(e['channel_name'], 'Divertissement')
        yearly[yr][cat] += 1

    yearly_data = []
    for yr in sorted(yearly.keys()):
        for cat, count in sorted(yearly[yr].items(), key=lambda x: -x[1]):
            yearly_data.append({'yr': yr, 'category': cat, 'videos': count})

    # Top channels per year
    channel_yearly = defaultdict(lambda: defaultdict(int))
    for e in valid:
        yr = e['watched_at'].year
        ch = e['channel_name']
        channel_yearly[yr][ch] += 1

    top_channels = []
    for yr in sorted(channel_yearly.keys()):
        sorted_ch = sorted(channel_yearly[yr].items(), key=lambda x: -x[1])[:10]
        for ch, count in sorted_ch:
            cat = classifications.get(ch, 'Divertissement')
            top_channels.append({
                'yr': yr, 'channel_name': ch, 'category': cat, 'videos': count
            })

    # Hourly heatmap
    hourly = defaultdict(lambda: defaultdict(int))
    for e in valid:
        dow = e['watched_at'].weekday()  # 0=Mon
        hour = e['watched_at'].hour
        hourly[dow][hour] += 1

    hourly_data = []
    for dow in range(7):
        for hour in range(24):
            hourly_data.append({
                'day': dow, 'hour': hour, 'count': hourly[dow][hour]
            })

    # Category evolution (% per year)
    cat_evolution = {}
    for yr in sorted(yearly.keys()):
        total_yr = sum(yearly[yr].values())
        cat_evolution[yr] = {
            cat: round(100 * count / total_yr, 1)
            for cat, count in yearly[yr].items()
        }

    # Top channels global
    global_channels = defaultdict(int)
    for e in valid:
        global_channels[e['channel_name']] += 1
    top_global = sorted(global_channels.items(), key=lambda x: -x[1])[:20]

    return {
        'total_videos': total_videos,
        'total_channels': total_channels,
        'year_range': year_range,
        'years': years,
        'quarterly_data': quarterly_data,
        'yearly_data': yearly_data,
        'top_channels': top_channels,
        'hourly_data': hourly_data,
        'cat_evolution': cat_evolution,
        'top_global': [(ch, count, classifications.get(ch, 'Divertissement'))
                       for ch, count in top_global],
    }
