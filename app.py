#!/usr/bin/env python3
"""
YouTube Interest Dashboard — Local Web App
Usage: python3 app.py
Then open http://localhost:5000
"""
import os
import json
from flask import Flask, render_template, request, redirect, url_for, jsonify
from parser import parse_html, build_analytics
from classifier import classify_all, load_overrides, save_overrides, CATEGORIES, CATEGORY_COLORS

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Cache the last analysis
_cache = {}


@app.route('/')
def index():
    """Upload page with Google Takeout guide."""
    has_data = 'analytics' in _cache
    return render_template('upload.html', has_data=has_data)


@app.route('/upload', methods=['POST'])
def upload():
    """Process uploaded watch-history.html."""
    file = request.files.get('file')
    if not file or not file.filename:
        return redirect(url_for('index'))

    # Save and parse
    content = file.read().decode('utf-8', errors='ignore')

    entries = parse_html(content)
    if not entries:
        return render_template('upload.html', error="Aucune vidéo trouvée dans le fichier.", has_data=False)

    # Classify all channels
    channel_names = list(set(e['channel_name'] for e in entries))
    classifications = classify_all(channel_names)

    # Build analytics
    analytics = build_analytics(entries, classifications)
    if not analytics:
        return render_template('upload.html', error="Pas assez de données pour l'analyse.", has_data=False)

    # Cache
    _cache['entries'] = entries
    _cache['classifications'] = classifications
    _cache['analytics'] = analytics

    return redirect(url_for('dashboard'))


@app.route('/dashboard')
def dashboard():
    """Serve the dashboard."""
    if 'analytics' not in _cache:
        return redirect(url_for('index'))

    analytics = _cache['analytics']
    return render_template(
        'dashboard.html',
        data=json.dumps(analytics['quarterly_data'], ensure_ascii=False),
        yearly=json.dumps(analytics['yearly_data'], ensure_ascii=False),
        top_channels=json.dumps(analytics['top_channels'], ensure_ascii=False),
        hourly=json.dumps(analytics['hourly_data'], ensure_ascii=False),
        total_videos=analytics['total_videos'],
        total_channels=analytics['total_channels'],
        year_range=analytics['year_range'],
        years=analytics['years'],
        cat_evolution=json.dumps(analytics['cat_evolution'], ensure_ascii=False),
        top_global=analytics['top_global'],
        categories=json.dumps(CATEGORIES, ensure_ascii=False),
        colors=json.dumps(CATEGORY_COLORS, ensure_ascii=False),
    )


@app.route('/api/reclassify', methods=['POST'])
def reclassify():
    """API to reclassify a channel and refresh analytics."""
    data = request.json
    channel = data.get('channel')
    category = data.get('category')
    if not channel or not category:
        return jsonify({'error': 'missing fields'}), 400

    # Update overrides
    overrides = load_overrides()
    overrides[channel] = category
    save_overrides(overrides)

    # Re-classify and rebuild analytics
    if 'entries' in _cache:
        channel_names = list(set(e['channel_name'] for e in _cache['entries']))
        _cache['classifications'] = classify_all(channel_names)
        _cache['analytics'] = build_analytics(_cache['entries'], _cache['classifications'])

    return jsonify({'ok': True, 'channel': channel, 'category': category})


if __name__ == '__main__':
    print("=" * 50)
    print("  YouTube Interest Dashboard")
    print("  http://localhost:5000")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=False)
