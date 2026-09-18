import yaml
import subprocess
import json
from common.logger import logger

with open('scrape_all.yaml', 'r') as file:
    config = yaml.safe_load(file)

scripts = config['pages']
logger.info(f"Read config: {scripts}")
merged_data = []

def run_scraper(script_name) -> str:
    logger.info(f"Running {script_name}")
    process = subprocess.run(['python', f'pages/{script_name}'], capture_output=True, text=True)

    stdout = process.stdout
    logger.debug(f"{script_name} returned:\n{stdout}")

    return json.loads(stdout)

# not running in parallel, it kills rpi's cpu
for script in scripts:
    data = run_scraper(script)
    merged_data.extend(data)

logger.info(f"Data returned from run: {merged_data}")
print(json.dumps(merged_data))