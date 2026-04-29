import os
import time
import random
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Use non-interactive backend, safe for servers
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import glob

app = Flask(__name__)

# Ensure upload directory and static charts directories exist
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join('static', 'charts'), exist_ok=True)

def generate_sample_data():
    """Generates sample network traffic data if no CSV is uploaded."""
    data = []
    protocols = ['TCP', 'TCP', 'UDP', 'ICMP', 'HTTP']
    ips = [f"192.168.1.{i}" for i in range(1, 15)]
    
    # Generate 500 random packet rows
    for _ in range(500):
        data.append({
            'timestamp': int(time.time()),
            'source_ip': f"10.0.0.{random.randint(1, 50)}",
            'destination_ip': random.choice(ips),
            'protocol': random.choice(protocols),
            'packet_size': random.randint(100, 1500)
        })
    return pd.DataFrame(data)

def generate_charts(df):
    """Processes DataFrame and creates matplotlib charts to save as images."""
    # 1. Total traffic in MB
    total_bytes = df['packet_size'].sum()
    total_mb = total_bytes / (1024 * 1024)
    
    # Set dark background style to match the modern dashboard UI
    plt.style.use('dark_background')
    
    # 2. Protocol Distribution Pie Chart
    # Count occurrences of each protocol (TCP vs UDP, etc)
    proto_counts = df['protocol'].value_counts()
    plt.figure(figsize=(8, 6), dpi=120, facecolor='#1e1e2d')
    colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
    
    plt.pie(proto_counts, labels=proto_counts.index, autopct='%1.1f%%', 
            startangle=140, colors=colors[:len(proto_counts)],
            textprops={'color': '#e2e8f0', 'fontsize': 12, 'fontweight': '500'})
    plt.title('Protocol Distribution', color='#f8fafc', pad=20, fontsize=16, fontweight='bold')
    plt.savefig(os.path.join('static', 'charts', 'protocol_chart.png'), transparent=True, bbox_inches='tight', dpi=120)
    plt.close() # Free memory

    # 3. Top 5 Destination IPs Bar Chart
    top_ips = df['destination_ip'].value_counts().head(5)
    plt.figure(figsize=(8, 6), dpi=120, facecolor='#1e1e2d')
    
    # Use better colors for bar chart
    bar_colors = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444']
    ax = top_ips.plot(kind='bar', color=bar_colors)
    
    plt.title('Top 5 Destination IPs', color='#f8fafc', pad=20, fontsize=16, fontweight='bold')
    plt.ylabel('Packet Count', color='#94a3b8', fontsize=12)
    plt.xlabel('IP Address', color='#94a3b8', fontsize=12)
    
    # Improve readability of labels
    plt.xticks(rotation=30, ha='right', color='#e2e8f0', fontsize=11)
    plt.yticks(color='#e2e8f0', fontsize=11)
    
    # Add horizontal gridlines behind bars
    ax.yaxis.grid(True, linestyle='--', color='#334155', alpha=0.7)
    ax.set_axisbelow(True)
    
    # Hide outer borders for a cleaner, modern look
    for spine in ax.spines.values():
        spine.set_visible(False)
    
    plt.tight_layout()
    plt.savefig(os.path.join('static', 'charts', 'top_ips_chart.png'), transparent=True, bbox_inches='tight', dpi=120)
    plt.close()

    # Calculate exact counts of TCP and UDP
    tcp_count = len(df[df['protocol'] == 'TCP']) if 'protocol' in df.columns else 0
    udp_count = len(df[df['protocol'] == 'UDP']) if 'protocol' in df.columns else 0

    return {
        'total_mb': round(total_mb, 2),
        'tcp_count': tcp_count,
        'udp_count': udp_count,
        'top_ip': top_ips.index[0] if not top_ips.empty else "N/A"
    }

@app.route('/', methods=['GET'])
def dashboard():
    """Default dashboard route that loads sample data initially."""
    df = generate_sample_data()
    stats = generate_charts(df)
    return render_template('index.html', stats=stats)

@app.route('/upload', methods=['POST'])
def upload_csv():
    """Route handling CSV file uploads and processing new data."""
    df = None
    if 'file' in request.files:
        file = request.files['file']
        if file.filename != '':
            # Secure the filename and save to our uploads folder
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(file.filename))
            file.save(filepath)
            try:
                # Load up the CSV using pandas
                df = pd.read_csv(filepath)
            except Exception as e:
                print("Error reading CSV:", e)
    
    # Fallback to sample data if upload fails or is empty
    if df is None:
        df = generate_sample_data()
        
    stats = generate_charts(df)
    return render_template('index.html', stats=stats)

@app.route('/reset', methods=['GET'])
def reset_dashboard():
    """Clears uploaded files and resets the dashboard to default state."""
    files = glob.glob(os.path.join(app.config['UPLOAD_FOLDER'], '*'))
    for f in files:
        try:
            os.remove(f)
        except Exception as e:
            print("Error deleting file:", e)
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Start the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
