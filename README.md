# Network Traffic Analyzer Dashboard

## Prerequisites
Ensure you have Python installed on your Windows machine. You will also need to install the required dependencies.

Open your terminal or command prompt, navigate to the project directory, and run the following command:
```bash
pip install flask pandas matplotlib
```

## Running the Application
To start the Flask server, run:
```bash
python app.py
```

After the server starts, you'll see an output indicating the local URL. 
Open your web browser and go to:
[http://127.0.0.1:5000](http://127.0.0.1:5000)

## Features
- **Modern Dark UI**: Features a clean and appealing aesthetic using a dark mode theme with engaging colorful accents for metric cards.
- **Data Insights**: See insights for the total data usage in MB, counts of TCP vs UDP packets, and Top Destination IPs.
- **Dynamic Charts**: Two generated graphical representations:
  - A responsive pie chart showing Protocol Distribution
  - A bar chart indicating top IP traffics
- **Custom Data Upload**: Choose a valid `.csv` file via the upload form. As soon as you select a file, the dashboard will parse it, rebuild the charts & metrics, and refresh automatically.

*Note: If no file is provided initially, the backend automatically generates and renders sample data via a simulated dataset.*
