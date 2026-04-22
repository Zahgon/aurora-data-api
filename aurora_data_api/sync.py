"""
aurora-data-api - A Python DB-API 2.0 client for the AWS Aurora Serverless Data API
"""

import time
import random
import string
import reprlib
import threading
from .base import BaseAuroraDataAPIClient, BaseAuroraDataAPICursor, logger
from .base import (
    apilevel,  # noqa: F401
    threadsafety,  # noqa: F401
    paramstyle,  # noqa: F401
    Date,  # noqa: F401
    Time,  # noqa: F401
    Timestamp,  # noqa: F401
    DateFromTicks,  # noqa: F401
    TimeFromTicks,  # noqa: F401
    TimestampFromTicks,  # noqa: F401
    Binary,  # noqa: F401
    STRING,  # noqa: F401
    BINARY,  # noqa: F401
    NUMBER,  # noqa: F401
    DATETIME,  # noqa: F401
    ROWID,  # noqa: F401
    DECIMAL,  # noqa: F401
)
from .exceptions import (
    Warning,  # noqa: F401
    Error,  # noqa: F401
    InterfaceError,  # noqa: F401
    DatabaseError,  # noqa: F401
    DataError,  # noqa: F401
    OperationalError,  # noqa: F401
    IntegrityError,  # noqa: F401
    InternalError,  # noqa: F401
    ProgrammingError,  # noqa: F401
    NotSupportedError,  # noqa: F401
)
import botocore.session


class SyncAuroraDataAPIClient(BaseAuroraDataAPIClient):
    _client_init_lock = threading.Lock()

    def __init__(
        self,
        dbname=None,
        aurora_cluster_arn=None,
        secret_arn=None,
        rds_data_client=None,
        charset=None,
        continue_after_timeout=None,
    ):
        super().__init__(dbname, aurora_cluster_arn, secret_arn, rds_data_client, charset, continue_after_timeout)
        if rds_data_client is None:
            with self._client_init_lock:
                session = botocore.session.get_session()
                self._client = session.create_client("rds-data")

    def commit(self):
        pass

    def rollback(self):
        pass

    def cursor(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, err_type, value, traceback):
        if err_type is not None:
            self.rollback()
        else:
            self.commit()


class SyncAuroraDataAPICursor(BaseAuroraDataAPICursor):
    def __init__(
        self,
        client=None,
        dbname=None,
        aurora_cluster_arn=None,
        secret_arn=None,
        transaction_id=None,
        continue_after_timeout=None,
    ):
        super().__init__(client, dbname, aurora_cluster_arn, secret_arn, transaction_id, continue_after_timeout)

    def _start_paginated_query(self, execute_statement_args, records_per_page=None):
        # MySQL cursors are non-scrollable (https://dev.mysql.com/doc/refman/8.0/en/cursors.html)
        # - may not support page autosizing
        # - FETCH requires INTO - may need to write all results into a server side var and iterate on it
        pass

    def execute(self, operation, parameters=None):
        pass

    def executemany(self, operation, seq_of_parameters):
        pass

    def scroll(self, value, mode="relative"):
        pass

    def __iter__(self):
        if self._paging_state:
            next_page_args = self._paging_state["execute_statement_args"]
            while True:
                logger.debug(
                    "Fetching page of %d records for auto-paginated query", self._paging_state["records_per_page"]
                )
                next_page_args["sql"] = "FETCH {records_per_page} FROM {pg_cursor_name}".format(**self._paging_state)
                try:
                    page = self._client.execute_statement(**next_page_args)
                except self._client.exceptions.BadRequestException as e:
                    cur_rpp = self._paging_state["records_per_page"]
                    if "Database returned more than the allowed response size limit" in str(e) and cur_rpp > 1:
                        self.scroll(-self._paging_state["records_per_page"])  # Rewind the cursor to read the page again
                        logger.debug("Halving records per page")
                        self._paging_state["records_per_page"] //= 2
                        continue
                    else:
                        raise self._get_database_error(e) from e

                if "columnMetadata" in page and not self.description:
                    self._set_description(page["columnMetadata"])
                if len(page["records"]) == 0:
                    break
                page = self._render_response(page)
                for record in page["records"]:
                    yield record
        else:
            for record in self._current_response.get("records", []):
                yield record

    def fetchone(self):
        pass

    def fetchmany(self, size=None):
        pass

    def fetchall(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, err_type, value, traceback):
        self._iterator = None
        self._current_response = None


def connect(
    aurora_cluster_arn=None,
    secret_arn=None,
    rds_data_client=None,
    database=None,
    host=None,
    port=None,
    username=None,
    password=None,
    charset=None,
    continue_after_timeout=None,
):
    return SyncAuroraDataAPIClient(
        dbname=database,
        aurora_cluster_arn=aurora_cluster_arn,
        secret_arn=secret_arn,
        rds_data_client=rds_data_client,
        charset=charset,
        continue_after_timeout=continue_after_timeout,
    )
