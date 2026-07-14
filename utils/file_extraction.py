"""
Extracción de texto desde distintos formatos de archivo:
- PDF (texto nativo con pdfplumber; si una página no tiene texto, se intenta OCR)
- Imágenes (OCR con pytesseract)
- TXT / MD

Requiere Tesseract instalado en el sistema para el OCR de imágenes
y de PDFs escaneados. Ver README para instrucciones de instalación
en Windows.
"""
import io
import pdfplumber
from PIL import Image

try:
    import pytesseract

    OCR_DISPONIBLE = True
except ImportError:
    OCR_DISPONIBLE = False


def extraer_texto_pdf(archivo_bytes: bytes) -> str:
    """Extrae texto de un PDF. Si una página no tiene texto (probablemente
    escaneada) y hay OCR disponible, la procesa como imagen."""
    texto_total = []
    with pdfplumber.open(io.BytesIO(archivo_bytes)) as pdf:
        for i, pagina in enumerate(pdf.pages):
            texto = pagina.extract_text()
            if texto and texto.strip():
                texto_total.append(texto)
            elif OCR_DISPONIBLE:
                try:
                    imagen = pagina.to_image(resolution=200).original
                    texto_ocr = pytesseract.image_to_string(imagen, lang="spa+eng")
                    if texto_ocr.strip():
                        texto_total.append(texto_ocr)
                except Exception:
                    pass
    return "\n\n".join(texto_total).strip()


def extraer_texto_imagen(archivo_bytes: bytes) -> str:
    """Extrae texto de una imagen usando OCR (Tesseract)."""
    if not OCR_DISPONIBLE:
        return (
            "[OCR no disponible: instala pytesseract y el binario de Tesseract. "
            "Ver instrucciones en el README.]"
        )
    imagen = Image.open(io.BytesIO(archivo_bytes))
    return pytesseract.image_to_string(imagen, lang="spa+eng").strip()


def extraer_texto_txt(archivo_bytes: bytes) -> str:
    for encoding in ("utf-8", "latin-1"):
        try:
            return archivo_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    return archivo_bytes.decode("utf-8", errors="ignore")


def extraer_texto(nombre_archivo: str, archivo_bytes: bytes) -> str:
    """Router principal: detecta el tipo por extensión y extrae el texto."""
    extension = nombre_archivo.lower().rsplit(".", 1)[-1] if "." in nombre_archivo else ""

    if extension == "pdf":
        return extraer_texto_pdf(archivo_bytes)
    elif extension in ("png", "jpg", "jpeg", "webp", "bmp"):
        return extraer_texto_imagen(archivo_bytes)
    elif extension in ("txt", "md"):
        return extraer_texto_txt(archivo_bytes)
    else:
        return f"[Formato .{extension} no soportado todavía para extracción automática]"
