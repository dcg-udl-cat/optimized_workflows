from datetime import datetime
from typing import Any, Dict, List, Optional

import pandas as pd
from pymongo.cursor import Cursor

from domain.debug.logger import Logger
from domain.exposition.cancer_repository import CancerRepository
from domain.exposition.year import Year
from domain.person.cip import Cip
from domain.person.invalid_cip_exception import InvalidCipException
from infra.common.mongo_connection import MongoConnection


class MongoCancerRepository(CancerRepository):
    def __init__(self, logger: Logger, cancers: List[str]):
        self.logger = logger
        self.logger.debug("Caching data from the cancer repository...")
        self.users_cancer: Dict[Cip, List[Year]] = self._get_users_from_cancers(cancers)
        self.logger.debug(f"Cached cancer info. Users with cancer: {len(self.users_cancer)}")

    def get_cancer_year_from(self, cip: Cip) -> Optional[List[Year]]:
        return self.users_cancer.get(cip)

    def _get_users_from_cancers(self, cancers: List[str]) -> Dict[Cip, List[Year]]:
        user_with_id_and_year = self._fetch_users_with_cancers(cancers)
        user_with_id_and_cip = self._fetch_cips_with_ids(list(user_with_id_and_year["id"]))
        user_with_id_cip_and_year = pd.merge(
            user_with_id_and_cip, user_with_id_and_year, on="id", how="left"
        )
        result: Dict[Cip, List[Year]] = {}
        for id_user, year, cip in zip(
            user_with_id_cip_and_year["id"],
            user_with_id_cip_and_year["year"],
            user_with_id_cip_and_year["cip"],
        ):
            try:
                current_value: Optional[List[Year]] = result.setdefault(Cip(cip), [Year(year)])
                if current_value is not None:
                    current_value.append(Year(year))
            except InvalidCipException as e:
                self.logger.debug(
                    f"Invalid CIP on user with id: {id_user}, year: {year}, cip: {cip}"
                    f"more info about it: {e}"
                )
        return result

    def _fetch_cips_with_ids(self, user_ids):
        with MongoConnection(self.logger) as mongo:
            collection = mongo["patients_cancer"]
            patients_with_cip = collection.find(
                {"id_pacient": {"$in": user_ids}},
                {"id_pacient": 1, "cip": 1},
            )
            cips = []
            ids = []
            for patient in patients_with_cip:
                cip: str = patient["cip"]
                id_user: int = patient["id_pacient"]
                cips.append(cip)
                ids.append(id_user)
            return pd.DataFrame({"id": ids, "cip": cips})

    def _fetch_users_with_cancers(self, cancers: List[str]):
        with MongoConnection(self.logger) as mongo:
            collection = mongo["tumours_cancer"]
            result: Cursor[Dict[str, Any]] = collection.find(
                {"loc3": {"$in": cancers}}, {"id_pacient": 1, "data_inc_pobl": 1}
            )
            ids = []
            years = []
            for user_analysis in result:
                id_user: int = user_analysis["id_pacient"]
                time: datetime = user_analysis["data_inc_pobl"]
                ids.append(id_user)
                years.append(time.year)
            return pd.DataFrame({"id": ids, "year": years})
