import io
import zipfile
from contextlib import contextmanager

MAX_ZIP_FILES = 100
MAX_ZIP_UNCOMPRESSED_BYTES = 1_500_000_000


@contextmanager
def open_logs(file_bytes):
    try:
        archive = zipfile.ZipFile(io.BytesIO(file_bytes))
    except zipfile.BadZipFile as exc:
        raise ValueError("정상적인 ZIP 파일이 아닙니다.") from exc

    with archive:
        members = [
            info
            for info in archive.infolist()
            if (
                not info.is_dir()
                and info.filename.lower().endswith(".log")
                and "__macosx/" not in info.filename.lower()
            )
        ]

        if not members:
            raise ValueError("ZIP 안에서 .log 파일을 찾지 못했습니다.")

        if len(members) > MAX_ZIP_FILES:
            raise ValueError(
                f"ZIP에는 최대 {MAX_ZIP_FILES}개의 .log 파일만 넣을 수 있습니다."
            )

        total_uncompressed = sum(info.file_size for info in members)
        if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
            raise ValueError("ZIP 압축 해제 후 전체 크기가 허용 범위를 초과합니다.")

        members = sorted(members, key=lambda x: x.filename)
        yield archive, members
