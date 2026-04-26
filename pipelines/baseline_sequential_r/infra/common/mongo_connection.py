from threading import Lock
from typing import Any, Dict, Mapping, Optional

from pymongo import MongoClient

from domain.debug.logger import Logger
from infra.common.environment_secrets import EnvironmentConfigurationException, EnvironmentSecrets


class Singleton(type):

    _instances: Dict["Singleton", "MongoConnection"] = {}

    def __call__(cls, *args, **kwargs):
        with MongoConnection._lock:
            if cls not in cls._instances:
                try:
                    cls._instances[cls] = super(Singleton, cls).__call__(*args, **kwargs)
                except EnvironmentConfigurationException as ex:
                    MongoConnection._lock.release()
                    raise ex
            MongoConnection._counter += 1
            return cls._instances[cls]


class MongoConnection(metaclass=Singleton):
    """
    Static class that serves as a Mongo Client cache.
    Based on the Rc<> type of rust
    """

    _lock: Lock = Lock()
    _counter: int = 0

    def __init__(self, logger: Logger):
        self.logger = logger
        self.url: Optional[str] = EnvironmentSecrets.get_database_url()
        if self.url is None:
            raise EnvironmentConfigurationException(
                "Didn't set correctly the mongo credentials in your environment"
            )
        self.logger.debug("First client is opening mongo")
        self.client: Optional[MongoClient[Mapping[str, Any]]] = MongoClient(self.url)

    def __enter__(self):
        with MongoConnection._lock:
            if self.client is None:
                self.client = MongoClient(self.url)
                MongoConnection._counter += 1
            connection = self.client["pharmacy_cancer_logical"]
            return connection

    def __exit__(self, *args, **kwargs):
        with MongoConnection._lock:
            if MongoConnection._counter == 1:
                self.logger.debug("Last client is closing mongo...")
                self.client.close()
                self.client = None
            MongoConnection._counter -= 1
