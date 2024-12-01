import time
from datetime import datetime
import os

def conversation_log(log_entry: str, start_time: float, log_entries: list[str]) -> list[str]:
    """
    Logs the recognized sign only if it is different from the last logged sign.
    
    :param sentence: The recognized last sentence.
    :param start_time: The start time of the app to calculate elapsed time.
    :param log_entries: The list of log entries where new entries are appended.
    :return: Updated last_logged_sign for the caller to track changes.
    """
    # Calculate elapsed time and format it as HH:MM:SS
    elapsed_time = time.time() - start_time
    formatted_time = time.strftime('%H:%M:%S', time.gmtime(elapsed_time))
    
    # Append the formatted log entry to log_entries
    log_entries.append(f"{formatted_time} - {log_entry}")

    return log_entries


def save_log(log_entries: list[str]) -> None:
    """
    Saves the log entries to a file when the app is closed. Creates the file and directory if they don't exist.
    
    :param log_entries: List of log entries to write to the file.
    """
    # Define directory and file paths
    log_directory = "./log/history_log"
    date_str_file = datetime.now().strftime('%m%d%Y_%H%M')
    date_str_title = datetime.now().strftime('%m_%d_%Y')
    log_file_path = f"{log_directory}/log_{date_str_file}.txt"

    # Create the directory if it doesn't exist
    os.makedirs(log_directory, exist_ok=True)

    # Write the log entries to the file
    with open(log_file_path, 'w') as file:
        file.write(f"History Log - {date_str_title}\n")
        for entry in log_entries:
            file.write(entry + '\n')
