"""
aurora-data-api - A Python DB-API 2.0 client for the AWS Aurora Serverless Data API (Async version)
"""

import time
import random
import string
import reprlib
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
import aiobotocore.session


class AsyncAuroraDataAPIClient(BaseAuroraDataAPIClient):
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
        self._session = None
        if rds_data_client is None:
            self._session = aiobotocore.session.get_session()
            self._client = None  # Will be created when needed
        self._client_context = None

    async def _ensure_client(self):
        pass

    async def close(self):
        pass

    async def commit(self):
        pass

    async def rollback(self):
        pass

    async def cursor(self):
        pass

    async def __aenter__(self):
        await self._ensure_client()
        return self

    async def __aexit__(self, err_type, value, traceback):
        if err_type is not None:
            await self.rollback()
        else:
            await self.commit()
        await self.close()


class AsyncAuroraDataAPICursor(BaseAuroraDataAPICursor):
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

    async def _start_paginated_query(self, execute_statement_args, records_per_page=None):
        # MySQL cursors are non-scrollable (https://dev.mysql.com/doc/refman/8.0/en/cursors.html)
        # - may not support page autosizing
        # - FETCH requires INTO - may need to write all results into a server side var and iterate on it
        pass

    async def execute(self, operation, parameters=None):
        pass

    async def executemany(self, operation, seq_of_parameters):
        pass

    async def scroll(self, value, mode="relative"):
        pass

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self._paging_state:
            if not hasattr(self, "_page_iterator"):
                self._page_iterator = self._fetch_paginated_records()
            try:
                return await self._page_iterator.__anext__()
            except StopAsyncIteration:
                raise StopAsyncIteration
        else:
            if not hasattr(self, "_record_index"):
                self._record_index = 0
            records = self._current_response.get("records", [])
            if self._record_index >= len(records):
                raise StopAsyncIteration
            record = records[self._record_index]
            self._record_index += 1
            return record

    async def _fetch_paginated_records(self):
        pass

    async def fetchone(self):
        pass

    async def fetchmany(self, size=None):
        pass

    async def fetchall(self):
        pass

    async def close(self):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, err_type, value, traceback):
        self._iterator = None
        self._current_response = None


async def connect(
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
    return AsyncAuroraDataAPIClient(
        dbname=database,
        aurora_cluster_arn=aurora_cluster_arn,
        secret_arn=secret_arn,
        rds_data_client=rds_data_client,
        charset=charset,
        continue_after_timeout=continue_after_timeout,
    )
