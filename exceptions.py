class FermentasiError(Exception):
    pass

class InputTidakValidError(FermentasiError, ValueError):
    pass

class CuacaGagalError(FermentasiError):
    pass

class EksporGagalError(FermentasiError):
    def __init__(self, pesan: str, file_tersimpan: dict | None = None):
        super().__init__(pesan)
        self.file_tersimpan: dict = file_tersimpan or {}