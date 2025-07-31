import logging
import os
from typing import Optional

def get_logger(
    filename: str = "test.log", disable_level: Optional[int] = None, verbose: bool = False
):
    # Get the directory of the module where the logger is invoked
    base_dir = os.path.dirname(__file__)

    # Create log files folder if not exists
    log_file_dir = os.path.join(base_dir, "logs")
    os.makedirs(log_file_dir, exist_ok=True)

    # Join the directory with the filename for the log file
    log_file_path = os.path.join(log_file_dir, filename)

    # Create a custom logger
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)

    # Create stdout handler for logging to the console (logs all five levels)
    file_handler = logging.FileHandler(
        filename=log_file_path, mode="w"
    )  # then change to 'a'
    if verbose:
        stdout_handler = logging.StreamHandler()

    # Define format for logs
    fmt = "%(asctime)s,%(msecs)03d %(levelname)-8s [%(filename)s:%(lineno)d - %(funcName)8s()] %(message)s"
    formatter = logging.Formatter(fmt, datefmt="%d-%m-%Y %H:%M:%S")

    file_handler.setFormatter(formatter)
    if verbose:
        stdout_handler.setFormatter(formatter)

    # Add handlers to the logger
    logger.addHandler(file_handler)
    if verbose:
        logger.addHandler(stdout_handler)

    levels = {
        1: logging.DEBUG,
        2: logging.INFO,
        3: logging.WARNING,
        4: logging.CRITICAL,
        5: logging.ERROR,
    }
    if disable_level in levels:
        logging.disable(levels[disable_level])

    return logger