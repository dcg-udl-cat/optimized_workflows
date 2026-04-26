from bisect import bisect_right
from typing import Dict, List

from pymongo.cursor import Cursor

from domain.debug.logger import Logger
from domain.person.cip import Cip, Scip
from domain.person.user_location_repository import UserLocationRepository
from infra.common.mongo_connection import MongoConnection


class MongoUserLocationRepository(UserLocationRepository):
    def __init__(self, logger: Logger):
        self.logger = logger
        self.logger.debug("Caching all the users from Lleida...")
        self.users: List[Scip] = self._get_all_users_from_lleida()
        self.users.sort()
        self.logger.debug(f"Users from lleida cached! Total: {len(self.users)}")

    def _get_all_users_from_lleida(self) -> List[Scip]:
        with MongoConnection(self.logger) as mongo:
            lleida_city_code: str = "25"
            collection = mongo["patients_information"]
            result: Cursor[Dict[str, str]] = collection.find(
                {"USUA_PROVINCIA": lleida_city_code}, {"USUA_CIP": 1}
            )
            return [Scip(value["USUA_CIP"]) for value in result]

    def is_from_lleida(self, cip: Cip) -> bool:
        scip: Scip = cip.get_scip()
        index: int = bisect_right(self.users, scip)
        return index != 0 and self.users[index - 1] == scip
