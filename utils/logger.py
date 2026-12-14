import logging
import os

from logging.handlers import RotatingFileHandler


def configure_logger(
    name="mini_webframework",
    log_file="logs/framework.log",
    level=logging.INFO,
    max_bytes=1024 * 1024,
    backup_count=5
):
    """
    Configure un logger avec :
    - affichage dans la console ;
    - écriture dans un fichier ;
    - rotation automatique des fichiers.
    """

    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False

    # Éviter de créer plusieurs handlers si la fonction
    # est appelée plusieurs fois.
    if logger.handlers:
        return logger

    log_directory = os.path.dirname(log_file)

    if log_directory:
        os.makedirs(log_directory, exist_ok=True)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Handler console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    # Handler fichier avec rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8"
    )

    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger