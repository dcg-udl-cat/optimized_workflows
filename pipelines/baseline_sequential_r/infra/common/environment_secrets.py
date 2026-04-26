import os
from typing import Optional


class EnvironmentConfigurationException(Exception):
    pass


class EnvironmentSecrets:
    @staticmethod
    def get_database_url() -> Optional[str]:
        user: Optional[str] = EnvironmentSecrets.get_user()
        password: Optional[str] = EnvironmentSecrets.get_password()
        ip: Optional[str] = EnvironmentSecrets.get_ip()
        port: Optional[str] = EnvironmentSecrets.get_port()
        if not all((user, password, ip, port)):
            return None
        return f"mongodb://{user}:{password}@{ip}:{port}/"

    @staticmethod
    def get_user() -> Optional[str]:
        return os.environ.get("USER_DATABASE_CANCER_MONGO")

    @staticmethod
    def get_password() -> Optional[str]:
        return os.environ.get("PASSWORD_DATABASE_CANCER_MONGO")

    @staticmethod
    def get_ip() -> Optional[str]:
        return os.environ.get("IP_DATABASE_CANCER_MONGO")

    @staticmethod
    def get_port() -> Optional[str]:
        return os.environ.get("PORT_DATABASE_CANCER_MONGO")
