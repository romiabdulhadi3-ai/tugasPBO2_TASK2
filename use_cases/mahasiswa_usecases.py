from typing import List
from domain.entities import Mahasiswa
from domain.repositories import MahasiswaRepository


class ValidationException(Exception):
    """Exception untuk validasi aturan bisnis sebelum menyentuh API."""
    pass


class MahasiswaUseCases:
    def __init__(self, repository: MahasiswaRepository):
        self.repository = repository

    def _validate(self, nim: str, nama: str, jurusan: str, angkatan_str: str, email: str) -> int:
        if not nim.strip():
            raise ValidationException("NIM tidak boleh kosong.")
        if not nama.strip():
            raise ValidationException("Nama lengkap tidak boleh kosong.")
        if not jurusan.strip():
            raise ValidationException("Jurusan harus dipilih.")
        if not angkatan_str.strip().isdigit() or len(angkatan_str.strip()) != 4:
            raise ValidationException("Angkatan harus berupa 4 digit angka (contoh: 2024).")
        if email.strip() and "@" not in email:
            raise ValidationException("Format email tidak valid.")
        return int(angkatan_str.strip())

    def fetch_mahasiswa(self, keyword: str = "") -> List[Mahasiswa]:
        return self.repository.get_all(keyword=keyword)

    def tambah_mahasiswa(self, nim: str, nama: str, jurusan: str, angkatan_str: str, email: str) -> None:
        angkatan = self._validate(nim, nama, jurusan, angkatan_str, email)
        mhs = Mahasiswa(
            nim=nim.strip(),
            nama=nama.strip(),
            jurusan=jurusan.strip(),
            angkatan=angkatan,
            email=email.strip(),
        )
        self.repository.create(mhs)

    def ubah_mahasiswa(
        self, mahasiswa_id: int, nim: str, nama: str, jurusan: str, angkatan_str: str, email: str
    ) -> None:
        if not mahasiswa_id:
            raise ValidationException("Pilih data mahasiswa pada tabel terlebih dahulu.")
        angkatan = self._validate(nim, nama, jurusan, angkatan_str, email)
        mhs = Mahasiswa(
            id=mahasiswa_id,
            nim=nim.strip(),
            nama=nama.strip(),
            jurusan=jurusan.strip(),
            angkatan=angkatan,
            email=email.strip(),
        )
        self.repository.update(mhs)

    def hapus_mahasiswa(self, mahasiswa_id: int) -> None:
        if not mahasiswa_id:
            raise ValidationException("Pilih data mahasiswa yang akan dihapus.")
        self.repository.delete(mahasiswa_id)