"""
This is a file to test logging before adding it to the program
"""

import logging
from datetime import datetime

log_date_str = datetime.now().strftime('%B%Y')
log_file_path = f"log_{log_date_str}.log"

logging.basicConfig(filename=log_file_path, level=logging.DEBUG)

logging.info(f"Program started")

logging.info(f"Program ended")