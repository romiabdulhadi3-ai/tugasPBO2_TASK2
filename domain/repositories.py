from abc import ABC, abstractmethod
from typing import List
from domain.entities import Mahasiswa


class MahasiswaRepository(ABC):
    @abstractmethod
    def get_all(self, keyword: str = "") -> List[Mahasiswa]:
        pass

    @abstractmethod
    def create(self, mahasiswa: Mahasiswa) -> None:
        pass

    @abstractmethod
    def update(self, mahasiswa: Mahasiswa) -> None:
        pass

    @abstractmethod
    def delete(self, mahasiswa_id: int) -> None:
        pass