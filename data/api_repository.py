from typing import List
import requests
from domain.entities import Mahasiswa
from domain.repositories import MahasiswaRepository


class ApiException(Exception):
    """Custom exception untuk error komunikasi REST API."""
    pass


class ApiMahasiswaRepository(MahasiswaRepository):
    def __init__(self, base_url: str, timeout: int = 10):
        self.base_url = base_url
        self.timeout = timeout
        self.headers = {"Content-Type": "application/json", "Accept": "application/json"}

    def _handle_response(self, response: requests.Response) -> dict:
        try:
            payload = response.json()
        except ValueError:
            raise ApiException(f"Respon server tidak valid (HTTP {response.status_code}).")

        if not response.ok or not payload.get("status", False):
            msg = payload.get("message", f"Terjadi kesalahan HTTP {response.status_code}")
            raise ApiException(msg)

        return payload

    def get_all(self, keyword: str = "") -> List[Mahasiswa]:
        try:
            params = {"q": keyword} if keyword.strip() else {}
            res = requests.get(self.base_url, params=params, headers=self.headers, timeout=self.timeout)
            payload = self._handle_response(res)
            items = payload.get("data", [])
            return [
                Mahasiswa(
                    id=int(item["id"]),
                    nim=str(item["nim"]),
                    nama=str(item["nama"]),
                    jurusan=str(item["jurusan"]),
                    angkatan=int(item["angkatan"]),
                    email=str(item.get("email") or ""),
                )
                for item in items
            ]
        except requests.RequestException as e:
            raise ApiException(f"Gagal terhubung ke server API:\n{e}")

    def create(self, mahasiswa: Mahasiswa) -> None:
        try:
            body = {
                "nim": mahasiswa.nim,
                "nama": mahasiswa.nama,
                "jurusan": mahasiswa.jurusan,
                "angkatan": mahasiswa.angkatan,
                "email": mahasiswa.email,
            }
            res = requests.post(self.base_url, json=body, headers=self.headers, timeout=self.timeout)
            self._handle_response(res)
        except requests.RequestException as e:
            raise ApiException(f"Gagal mengirim data ke server:\n{e}")

    def update(self, mahasiswa: Mahasiswa) -> None:
        try:
            body = {
                "id": mahasiswa.id,
                "nim": mahasiswa.nim,
                "nama": mahasiswa.nama,
                "jurusan": mahasiswa.jurusan,
                "angkatan": mahasiswa.angkatan,
                "email": mahasiswa.email,
            }
            res = requests.put(self.base_url, json=body, headers=self.headers, timeout=self.timeout)
            self._handle_response(res)
        except requests.RequestException as e:
            raise ApiException(f"Gagal memperbarui data ke server:\n{e}")

    def delete(self, mahasiswa_id: int) -> None:
        try:
            res = requests.delete(
                self.base_url,
                params={"id": mahasiswa_id},
                headers=self.headers,
                timeout=self.timeout,
            )
            self._handle_response(res)
        except requests.RequestException as e:
            raise ApiException(f"Gagal menghapus data di server:\n{e}")