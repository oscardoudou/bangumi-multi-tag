import os
import psycopg2


class PostgresClient(object):

    def __init__(self):
        self.host = os.getenv('POSTGRES_HOST')
        self.port = os.getenv('POSTGRES_PORT')
        self.user = os.getenv('POSTGRES_USER')
        self.password = os.getenv('POSTGRES_PASSWORD')
        self.database = os.getenv('POSTGRES_DATABASE')
        self._conn = None

    @property
    def connection(self):
        if not self._conn:
            self._conn = psycopg2.connect(database=self.database,
                                          password=self.password,
                                          host=self.host,
                                          port=self.port,
                                          user=self.user)
        return self._conn

    def execute(self, sql):
        cursor = self.connection.cursor()
        # psycopg2.extensions.register_type(psycopg2.extensions.UNICODE, cursor)
        cursor.execute(sql)
        return cursor

    def close(self, cursor=None):
        if cursor: cursor.close()
        if self.connection: self.connection.close()
        self._conn = None