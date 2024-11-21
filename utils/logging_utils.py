import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path



def setup_logger(name: str = None, level: int = logging.INFO) -> logging.Logger:
    """
    Sets up a logger with the specified name and logging level.

    Parameters
    ----------
    name (str) : The name of the logger (typically __name__).
    level (int) : Logging level (e.g., logging.DEBUG, logging.INFO).

    Returns
    ----------
    logging.Logger: Configured logger.
    """

    log_path = "./log/app_log"

    # Ensure log directory exists
    log_dir = Path(log_path)
    log_dir.mkdir(parents=True, exist_ok=True)

    # Ensure log file exists
    log_file = Path(f"{log_path}/app.log")
    if not log_file.exists():
        log_file.touch()

    logger = logging.getLogger(name) if name else logging.getLogger()
    logger.setLevel(level)

    # Create formatter with date, time, level, and message
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S - %d/%m/%Y"
    )

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # File handler with rotation
    file_handler = RotatingFileHandler(log_file, maxBytes=5_000_000, backupCount=3)
    file_handler.setFormatter(formatter)

    # Add handlers to the logger (avoid duplicate handlers)
    if not logger.handlers:
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    return logger
