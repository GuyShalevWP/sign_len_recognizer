import time

def log_sign(sign_text, last_logged_sign, start_time, log_entries):
    """
    Logs the recognized sign only if it is different from the last logged sign.
    
    :param sign_text: The recognized sign text to log.
    :param last_logged_sign: The last logged sign, used to prevent duplicate entries.
    :param start_time: The start time of the app to calculate elapsed time.
    :param log_entries: The list of log entries where new entries are appended.
    :return: Updated last_logged_sign for the caller to track changes.
    """
    # Check if the new sign is different from the last logged sign
    if sign_text != last_logged_sign:
        # Calculate elapsed time since the app started
        elapsed_time = time.time() - start_time  
        # Format elapsed time as HH:MM:SS
        formatted_time = time.strftime('%H:%M:%S', time.gmtime(elapsed_time))  
        # Append the formatted log entry to log_entries
        log_entries.append(f"{formatted_time} - {sign_text}")
        # Update last_logged_sign to the current sign
        return sign_text  # Return the new last_logged_sign
    return last_logged_sign  # Return unchanged if sign has not changed

def save_log(log_entries, log_file_path, date_str):
    """
    Saves the log entries to a file when the app is closed.
    
    :param log_entries: List of log entries to write to the file.
    :param log_file_path: The path to the log file.
    :param date_str: The date to include in the log header.
    """
    # Open the log file and write each entry with a timestamp and recognized sign
    with open(log_file_path, 'w') as file:
        file.write(f"History Log - {date_str}\n")
        for entry in log_entries:
            file.write(entry + '\n')
    print(f"Log saved to {log_file_path}")
