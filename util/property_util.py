import os

from exception.exceptions import DatabaseConnectionError


class PropertyUtil:

    DEFAULT_CONFIG_PATH = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "config",
            "db.properties"
        )
    )

    # Read Database Properties
    @staticmethod
    def load_properties(file_path=None):

        if file_path is None:
            file_path = PropertyUtil.DEFAULT_CONFIG_PATH

        if not os.path.exists(file_path):

            raise DatabaseConnectionError(
                f"Properties file not found: {file_path}"
            )

        properties = {}

        try:

            with open(file_path, "r", encoding="utf-8") as file:

                for line in file:

                    line = line.strip()

                    if not line or line.startswith("#"):
                        continue

                    if "=" in line:

                        key, value = line.split("=", 1)

                        properties[key.strip()] = value.strip()

        except OSError as error:

            raise DatabaseConnectionError(
                f"Unable to read properties file: {error}"
            )

        # Required Database Properties
        required_keys = [
            "host",
            "port",
            "driver",
            "database",
            "username",
            "password",
            "trust_server_certificate"
        ]

        for key in required_keys:

            if key not in properties or not properties[key]:

                raise DatabaseConnectionError(
                    f"Missing database property: {key}"
                )

        return properties

    # Generate SQL Server Connection String
    @staticmethod
    def get_property_string(file_path=None):

        properties = PropertyUtil.load_properties(file_path)

        host = properties["host"]
        port = properties["port"]
        driver = properties["driver"]
        database = properties["database"]
        username = properties["username"]
        password = properties["password"]
        trust = properties["trust_server_certificate"]

        password = password.replace("}", "}}")

        connection_string = (
            f"DRIVER={{{driver}}};"
            f"SERVER={host},{port};"
            f"DATABASE={database};"
            f"UID={username};"
            f"PWD={{{password}}};"
            f"TrustServerCertificate={trust};"
        )

        return connection_string