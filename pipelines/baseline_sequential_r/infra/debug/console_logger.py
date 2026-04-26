import logging

from domain.debug.logger import Logger


class ConsoleLogger(Logger):
    def __init__(self):
        level = logging.DEBUG
        message_format = "[%(levelname)s]: %(message)s"
        logging.basicConfig(level=level, format=message_format)

    def info(self, text: str) -> None:
        logging.info(text)

    def debug(self, text: str) -> None:
        logging.debug(text)

    def error(self, text: str) -> None:
        logging.error(text)
