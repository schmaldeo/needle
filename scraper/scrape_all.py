import yaml
import subprocess
import json
import concurrent.futures

# Wczytanie listy skryptów z pliku YAML
with open('config.yaml', 'r') as file:
    config = yaml.safe_load(file)

scripts = config['scripts']
merged_data = []

def run_scraper(script_name):
    process = subprocess.run(['python', f'pages/{script_name}'], capture_output=True, text=True)
    return json.loads(process.stdout)

with concurrent.futures.ThreadPoolExecutor() as executor:
    results = executor.map(run_scraper, scripts)
    
    for data in results:
        merged_data.extend(data)

print(json.dumps(merged_data))