import json
import subprocess

from app.logger import logger

def run_scraper(script_name: str) -> str:
    logger.info(f"Running {script_name}")
    process = subprocess.run(['python', f'pages/{script_name}'], capture_output=True, text=True)

    stdout = process.stdout
    logger.debug(f"{script_name} returned:\n{stdout}")

    return json.loads(stdout)


def run_all_scrapers(scripts: list[str]) -> str:
    merged_data: list[str] = []

    logger.info(f"Running all scrapers from {scripts}")

    # not running in parallel, it kills rpi's cpu
    for script in scripts:
        data = run_scraper(script)
        merged_data.extend(data)
    
    merged_json = json.dumps(merged_data)
    logger.debug(f"Merged JSON: {merged_json}")
    return merged_json
    