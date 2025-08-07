class StockCalculatorException(Exception):
    message: str
    
    def __init__(self, message: str):
        self.message = message


class ClientException(StockCalculatorException):
    """클라이언트 측 오류"""

class ServerException(StockCalculatorException):
    """서버 측 오류"""


class DatabaseException(ServerException):
    """데이터 베이스에서 발생한 Exception"""


class AlreadyExistsException(DatabaseException):
    """이미 존재한 경우"""


class NotFoundException(DatabaseException):
    """데이터를 찾지 못했을 때"""


class DBIntegrityException(DatabaseException):
    """데이터베이스 무결성 오류"""
