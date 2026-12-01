from dataclasses import dataclass
from typing import Optional


@dataclass
class Mahasiswa:
    nim: str
    nama: str
    jurusan: str
    angkatan: int
    email: str = ""
    id: Optional[int] = None