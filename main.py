from config import API_BASE_URL, REQUEST_TIMEOUT
from data.api_repository import ApiMahasiswaRepository
from use_cases.mahasiswa_usecases import MahasiswaUseCases
from presentation.main_window import MainWindow


def main() -> None:
    # 1. Data Layer
    mahasiswa_repo = ApiMahasiswaRepository(base_url=API_BASE_URL, timeout=REQUEST_TIMEOUT)

    # 2. Use Case Layer
    mahasiswa_usecases = MahasiswaUseCases(repository=mahasiswa_repo)

    # 3. Presentation Layer
    app = MainWindow(use_cases=mahasiswa_usecases)
    app.mainloop()


if __name__ == "__main__":
    main()