"""Start the local MySQL-backed application using .env or MYSQL_* variables."""
from studio_v4.app import serve

if __name__ == '__main__':
    serve()
