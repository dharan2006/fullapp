import logging
import sys
from pathlib import Path
from config.settings import settings

class ColorFormatter(logging.Formatter):
    COLORS = {
        'DEBUG': '[36m',
        'INFO': '[32m',
        'WARNING': '[33m',
        'ERROR': '[31m',
        'CRITICAL': '[41m',
        'RESET': '[0m'
    }
    
    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']
        record.levelname = f"{log_color}{record.levelname:8}{reset}"
        record.name = f"[34m{record.name}{reset}"
        return super().format(record)

def setup_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))
    if logger.handlers:
        return logger
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_formatter = ColorFormatter('%(levelname)s %(name)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    log_dir = Path('./logs')
    log_dir.mkdir(exist_ok=True)
    file_handler = logging.FileHandler(log_dir / 'app.log', encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger
