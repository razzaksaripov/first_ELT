import subprocess
import time

def wait_for_postgres(host, max_retries=5, delay_seconds=5):
    retries = 0
    while retries < max_retries:
        try:
            result = subprocess.run(
                ["pg_isready", "-h", host], check=True, capture_output=True, text=True
            )
            if "accepting connections" in result.stdout:
                print(f"PostgreSQL at {host} is ready.")
                return True
        except subprocess.CalledProcessError as e:
            print(f"PostgreSQL is not ready yet: {e}")
            retries += 1
            print(f"Retrying in {delay_seconds} seconds... (Attempt {retries}/{max_retries})")
            time.sleep(delay_seconds)

    print("Max retries reached. Could not connect to PostgreSQL.")
    return False


# WAIT FOR CONTAINERS
if not wait_for_postgres("source_postgres"):
    exit(1)

if not wait_for_postgres("destination_postgres"):
    exit(1)

print("Starting ELT process...")

source_config = {
    "dbname": "source_db",
    "user": "postgres",
    "password": "secret",
    "host": "source_postgres",
}

destination_config = {
    "dbname": "destination_db",
    "user": "postgres",
    "password": "secret",
    "host": "destination_postgres",
}

# DUMP COMMAND (EXPORT)
dump_command = [
    "pg_dump",
    "-h", source_config["host"],
    "-U", source_config["user"],
    "-d", source_config["dbname"],
    "-f", "data_dump.sql"
]

subprocess.run(dump_command, env={"PGPASSWORD": source_config["password"]}, check=True)


# LOAD COMMAND (IMPORT)
load_command = [
    "psql",
    "-h", destination_config["host"],
    "-U", destination_config["user"],
    "-d", destination_config["dbname"],
    "-f", "data_dump.sql"
]

subprocess.run(load_command, env={"PGPASSWORD": destination_config["password"]}, check=True)

print("ELT process completed successfully!")
