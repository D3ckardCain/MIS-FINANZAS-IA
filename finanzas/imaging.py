"""OCR local de imágenes: evidencia revisable, sin contabilización automática."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO, StringIO
import csv
import re
import shutil
import subprocess
import time
import warnings


class ImageReadError(ValueError):
    pass


@dataclass(frozen=True)
class OcrLine:
    id: str
    text: str
    confidence: Decimal
    box: tuple[int, int, int, int]
    words: tuple = ()
    page_number: int = 1


@dataclass(frozen=True)
class ImageEvidence:
    document_id: str
    original_size: tuple[int, int]
    working_size: tuple[int, int]
    orientation_applied: bool
    image_format: str
    languages: str
    lines: tuple[OcrLine, ...]
    issues: tuple[str, ...]
    page_count: int = 1


@dataclass(frozen=True)
class StatementImagePreview:
    institution: str
    lane: str
    evidence: ImageEvidence
    identity_detected: bool
    document_preview: object | None
    issues: tuple[str, ...]

    @property
    def ready_to_import(self):
        return False


def parse_tsv(text, document, *, threshold=Decimal("85"), page_number=1):
    groups = {}
    required = {"level", "page_num", "block_num", "par_num", "line_num",
                "left", "top", "width", "height", "conf", "text"}
    reader = csv.DictReader(StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE)
    if not reader.fieldnames or not required.issubset(reader.fieldnames):
        raise ImageReadError("Salida OCR inválida")
    for row in reader:
        if row["level"] != "5" or not (row["text"] or "").strip():
            continue
        try:
            confidence = Decimal(row["conf"])
            box = tuple(int(row[k]) for k in ("left", "top", "width", "height"))
            if not confidence.is_finite() or not 0 <= confidence <= 100 or min(box) < 0:
                raise ValueError
        except (ValueError, TypeError, InvalidOperation):
            raise ImageReadError("Confianza o coordenadas OCR inválidas")
        key = tuple(row[k] for k in ("page_num", "block_num", "par_num", "line_num"))
        groups.setdefault(key, []).append((row["text"], confidence, box))
    lines, issues = [], []
    for key, words in groups.items():
        left = min(w[2][0] for w in words)
        top = min(w[2][1] for w in words)
        right = max(w[2][0] + w[2][2] for w in words)
        bottom = max(w[2][1] + w[2][3] for w in words)
        page_document = document if page_number == 1 else f"{document}:page:{page_number}"
        identifier = sha256((page_document + ":" + ":".join(key)).encode()).hexdigest()
        confidence = min(word[1] for word in words)
        positioned_words=tuple(dict(text=word[0],confidence=word[1],box=word[2]) for word in words)
        lines.append(OcrLine(identifier, " ".join(w[0] for w in words), confidence,
                             (left, top, right - left, bottom - top),positioned_words,page_number))
        if confidence < threshold:
            issues.append("Baja confianza OCR: " + identifier)
    if not lines:
        issues.append("No se reconoció texto; no equivale a un documento vacío")
    return tuple(lines), tuple(issues)


class LocalOcr:
    def __init__(self, *, languages=None, threshold=Decimal("85"), psm=6, timeout=45):
        threshold = Decimal(str(threshold))
        if not threshold.is_finite() or not 0 <= threshold <= 100:
            raise ValueError("Umbral OCR no admitido")
        if psm not in (3, 6, 11) or not 1 <= timeout <= 45:
            raise ValueError("Configuración OCR no admitida")
        self.languages, self.threshold, self.psm, self.timeout = languages, threshold, psm, timeout

    def _languages(self):
        if not shutil.which("tesseract"):
            raise ImageReadError("Falta Tesseract local; consultar docs/IMAGENES.md")
        try:
            result = subprocess.run(["tesseract", "--list-langs"], capture_output=True,
                                    text=True, timeout=self.timeout, check=False)
        except (subprocess.TimeoutExpired, OSError) as error:
            raise ImageReadError("No fue posible consultar idiomas OCR") from error
        if result.returncode != 0:
            raise ImageReadError("No fue posible consultar idiomas OCR")
        available = {line.strip() for line in result.stdout.splitlines()}
        requested = self.languages or ("spa+eng" if {"spa", "eng"} <= available else "eng")
        if not requested or any(language not in available for language in requested.split("+")):
            raise ImageReadError("Idioma OCR solicitado no instalado")
        return requested, (() if "spa" in requested.split("+") else
                           ("OCR sin modelo español: revisar acentos y etiquetas en español",))

    def read(self, content: bytes):
        if not isinstance(content, bytes) or not content:
            raise ImageReadError("Se requieren los bytes de una imagen")
        try:
            from PIL import Image, ImageOps, UnidentifiedImageError
        except ImportError as error:
            raise ImageReadError("Falta Pillow: instalar requirements-image.txt") from error
        identifier = sha256(content).hexdigest()
        languages, setup_issues = self._languages()
        lines, quality_issues = [], []
        original_size = working_size = None
        ocr_deadline = time.monotonic() + self.timeout
        oriented_any = False
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(BytesIO(content)) as source:
                    image_format = source.format
                    if image_format not in ("PNG", "JPEG", "WEBP", "TIFF", "BMP"):
                        raise ImageReadError("Formato de imagen no admitido")
                    page_count = getattr(source, "n_frames", 1)
                    if page_count > 1 and image_format != "TIFF":
                        raise ImageReadError("Solo TIFF multipágina está admitido; separar las demás páginas")
                    if page_count > 20:
                        raise ImageReadError("TIFF con más de 20 páginas; dividir antes de procesarlo")
                    total_pixels = 0
                    for page_index in range(page_count):
                        source.seek(page_index)
                        if source.width * source.height > 30_000_000:
                            raise ImageReadError("Página demasiado grande para este lector local")
                        total_pixels += source.width * source.height
                        if total_pixels > 60_000_000:
                            raise ImageReadError("TIFF demasiado grande para este lector local")
                        page_original = source.size
                        page_oriented = source.getexif().get(274, 1) not in (None, 1)
                        working = ImageOps.exif_transpose(source).convert("RGBA")
                        white = Image.new("RGBA", working.size, "white")
                        white.alpha_composite(working)
                        buffer = BytesIO()
                        white.convert("RGB").save(buffer, format="PNG")
                        if original_size is None:
                            original_size, working_size = page_original, working.size
                        oriented_any = oriented_any or page_oriented
                        remaining = ocr_deadline - time.monotonic()
                        if remaining <= 0:
                            raise ImageReadError("OCR multipágina excedió el límite total de tiempo local")
                        try:
                            result = subprocess.run(
                                ["tesseract", "stdin", "stdout", "-l", languages,
                                 "--psm", str(self.psm), "tsv"],
                                input=buffer.getvalue(), capture_output=True,
                                timeout=remaining, check=False)
                        except (subprocess.TimeoutExpired, OSError) as error:
                            raise ImageReadError("OCR no disponible o agotó el tiempo; sin movimientos") from error
                        if result.returncode != 0:
                            raise ImageReadError("Tesseract no pudo leer la imagen")
                        try:
                            tsv = result.stdout.decode("utf-8")
                        except UnicodeDecodeError as error:
                            raise ImageReadError("Salida OCR no legible") from error
                        page_lines, page_issues = parse_tsv(
                            tsv, identifier, threshold=self.threshold, page_number=page_index + 1)
                        if not page_lines:
                            quality_issues.append(f"No se reconoció texto en página {page_index + 1}; no equivale a una página vacía")
                        lines.extend(page_lines)
                        quality_issues.extend(page_issues)
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError,
                Image.DecompressionBombWarning) as error:
            raise ImageReadError("Imagen no legible") from error
        if original_size is None or working_size is None:
            raise ImageReadError("Imagen sin páginas legibles")
        issues = list(setup_issues) + quality_issues
        if not lines:
            issues.append("No se reconoció texto; no equivale a un documento vacío")
        return ImageEvidence(identifier, original_size, working_size, oriented_any, image_format,
                             languages, tuple(lines), tuple(issues), page_count)


def read_statement_image(content, institution, lane, *, engine=None):
    from .readers import reader_for, _BY_KEY, fold
    if institution=="mifel":
        from .mifel import MifelReader
        reader=MifelReader(lane)
    elif institution=="openbank":
        from .openbank import OpenbankDebitReader,OpenbankInvestmentReader
        reader=(OpenbankDebitReader if lane=="debit" else OpenbankInvestmentReader)()
    elif institution=="didi":
        from .didi import DidiReader
        reader=DidiReader(lane)
    elif institution=="hey":
        from .hey import HeyReader
        reader=HeyReader(lane)
    elif institution=="bancoppel" and lane=="debit":
        from .bancoppel import BanCoppelDebitReader
        reader=BanCoppelDebitReader()
    else:reader = reader_for(institution, lane)
    evidence = (engine or LocalOcr()).read(content)
    text = "\n".join(line.text for line in evidence.lines)
    detected = bool(re.search(_BY_KEY[institution].identity, fold(text)))
    issues, preview = list(evidence.issues), None
    if not detected:
        issues.append("Identidad institucional no visible o no reconocida; confirmar selección")
    elif institution == "openbank":
        try:
            preview=reader.read_ocr_lines(evidence.lines,evidence.document_id)
            issues.extend(preview.issues)
        except ValueError as error:
            issues.append("Texto OCR Openbank incompatible con el estado: "+str(error))
    elif institution == "mifel":
        try:
            from .mifel import split_image_ocr_pages
            pages,_=split_image_ocr_pages([line.text for line in evidence.lines])
            preview=reader.read_pages(pages,evidence.document_id,ocr=True)
            issues.extend(preview.issues)
            issues.extend(preview.detail_issues)
        except ValueError as error:
            issues.append("Texto OCR incompatible con el estado Mifel completo: "+str(error))
    elif institution == "didi":
        try:
            preview=reader.read_ocr_lines(evidence.lines,evidence.document_id)
            issues.extend(preview.issues)
            issues.extend(preview.detail_issues)
        except ValueError as error:
            issues.append("Texto OCR incompatible con el estado DiDi completo: "+str(error))
    elif institution == "hey":
        try:
            preview=reader.read_ocr_lines(evidence.lines,evidence.document_id)
            issues.extend(preview.issues)
            issues.extend(preview.detail_issues)
        except ValueError as error:
            issues.append("Texto OCR incompatible con el estado Hey completo: "+str(error))
    elif institution == "bancoppel" and lane == "debit":
        try:
            preview=reader.read_ocr_lines(evidence.lines,evidence.document_id)
            issues.extend(preview.issues)
            issues.extend(preview.detail_issues)
        except ValueError as error:
            issues.append("Texto OCR incompatible con el estado BanCoppel completo: "+str(error))
    elif institution == "plata":
        try:
            from .plata import PlataReader
            preview=PlataReader(lane).read_pages([text],evidence.document_id,ocr=True)
            issues.extend(preview.issues)
            issues.extend(preview.detail_issues)
        except ValueError as error:
            issues.append("Texto OCR incompatible con el estado Plata completo: "+str(error))
    else:
        try:
            preview = reader.read_pages([text], evidence.document_id)
        except ValueError:
            issues.append("Texto OCR incompatible con el perfil; revisar contra la imagen")
    issues.append("Revisar importes, signos, fechas y campos faltantes; OCR no autoriza importación")
    return StatementImagePreview(institution, lane, evidence, detected, preview, tuple(issues))

