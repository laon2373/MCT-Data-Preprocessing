import io
import lzma
import zipfile
import zlib
from contextlib import contextmanager

from backend.preprocessing.errors import UploadInputError

MAX_ZIP_FILES = 100
MAX_ZIP_UNCOMPRESSED_BYTES = 1_500_000_000


@contextmanager
def open_logs(file_bytes):
    try:
        archive = zipfile.ZipFile(io.BytesIO(file_bytes))
    except (zipfile.BadZipFile, UnicodeDecodeError, NotImplementedError) as exc:
        raise UploadInputError("정상적인 ZIP 파일이 아닙니다.") from exc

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
            raise UploadInputError("ZIP 안에서 .log 파일을 찾지 못했습니다.")

        if len(members) > MAX_ZIP_FILES:
            raise UploadInputError(
                f"ZIP에는 최대 {MAX_ZIP_FILES}개의 .log 파일만 넣을 수 있습니다."
            )

        total_uncompressed = sum(info.file_size for info in members)
        if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
            raise UploadInputError(
                "ZIP 압축 해제 후 전체 크기가 허용 범위를 초과합니다."
            )

        if any(info.file_size == 0 for info in members):
            raise UploadInputError("ZIP 안에 빈 LOG 파일이 있습니다.")

        if any(info.flag_bits & 1 for info in members):
            raise UploadInputError("암호화된 LOG는 지원하지 않습니다.")

        members = sorted(members, key=lambda x: x.filename)
        yield archive, members


def _log_chunks(archive, info):
    # 메모리 ZIP을 읽는 구간에만 적용한다. BZIP2 손상 시 OSError도 발생한다.
    try:
        with archive.open(info) as source:
            while chunk := source.read(1024 * 1024):
                yield chunk
    except (
        zipfile.BadZipFile,
        EOFError,
        OSError,
        zlib.error,
        lzma.LZMAError,
        UnicodeDecodeError,
        NotImplementedError,
    ) as exc:
        raise UploadInputError("ZIP 내부 LOG를 읽을 수 없습니다.") from exc


def copy_log(archive, info, target):
    """디스크 쓰기 실패는 서버 오류로 유지한다."""
    for chunk in _log_chunks(archive, info):
        target.write(chunk)
