"""Build a vector A4 cutting guide at 100% scale."""
from pathlib import Path
import sys

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from paperproof.frame import MARKERS, MARKER_MM, WINDOW_MM, marker  # noqa: E402

INK = '#151A38'
PURPLE = '#6741B9'
DIM = '#414965'
TEAL = '#06675E'


def build(path: Path):
    for key, fonts in (
        ('Text', ('Arial.ttf', 'DejaVuSans.ttf', 'Vera.ttf')),
        ('Bold', ('Arial Bold.ttf', 'DejaVuSans-Bold.ttf', 'VeraBd.ttf')),
    ):
        for directory, font in zip(('/System/Library/Fonts/Supplemental',
                                    '/usr/share/fonts/truetype/dejavu',
                                    Path(pdfmetrics.__file__).parents[1] / 'fonts'), fonts):
            if (Path(directory) / font).exists():
                pdfmetrics.registerFont(TTFont(key, str(Path(directory) / font)))
                break
    c = Canvas(str(path), pagesize=A4, invariant=True)
    c.setTitle("PaperProof | A4 çekim şablonu")
    c.setAuthor("PaperProof")

    def text(x, y, value, size=10, color=INK, bold=False, center=False):
        c.setFont('Bold' if bold else 'Text', size)
        c.setFillColor(HexColor(color))
        draw = c.drawCentredString if center else c.drawString
        draw(x * mm, (297 - y) * mm, value)

    def line(x, y, x2, y2, color='#BDC1D3', width=0.5):
        c.setLineWidth(width)
        c.setStrokeColor(HexColor(color))
        c.line(x * mm, (297 - y) * mm, x2 * mm, (297 - y2) * mm)

    text(17, 21, "PaperProof", 18, PURPLE, True)
    text(139, 20, "A4   /   210 × 297 mm   /   v1", 10, DIM, True)
    line(17, 26, 193, 26)
    text(17, 39, "Kâğıt dokusu için çekim şablonu", 22, bold=True)
    text(17, 48, "Şablonu ayrı bir A4’e basın. İncelenecek belgeyi kesmeyin ve üzerine baskı yapmayın.", 10, DIM)
    for number, title, desc, y in [
        ('01', 'Ölçeği kontrol edin', 'Yazdırırken gerçek boyutu (%100) seçin. Alt çizgi 50 mm olmalı.', 61),
        ('02', 'Pencereyi kesin', 'Sadece merkezdeki kesikli kareyi çıkarın. Dört siyah kodu koruyun.', 70),
        ('03', 'Üst üste yerleştirin', 'İki A4’ün üst ve sol kenarlarını hizalayın. Aynı yüz ve yönü kullanın.', 79),
    ]:
        text(17, y, number, 10, PURPLE, True)
        text(26, y, title, 10, bold=True)
        text(68, y, desc, 9.5, DIM)
    line(17, 87, 193, 87)
    text(105, 99, "ÜST KENAR", 8, TEAL, True, True)
    line(105, 101, 105, 106, TEAL, 1)
    line(103, 103, 105, 101, TEAL, 1)
    line(107, 103, 105, 101, TEAL, 1)

    # Each marker is a 4x4 data region plus one black cell border.
    # Draw white cells on a continuous black tile to avoid raster seams.
    for i, (cx, cy) in MARKERS.items():
        side = MARKER_MM * mm
        x = (105 + cx) * mm - side / 2
        y = (148.5 - cy) * mm - side / 2
        c.setFillColorRGB(0, 0, 0)
        c.rect(x, y, side, side, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1)
        cell = side / 6
        for iy, row in enumerate(marker(i, 6)):
            for ix, val in enumerate(row):
                if val:
                    c.rect(x + ix * cell, y + (5 - iy) * cell, cell, cell, fill=1, stroke=0)

    c.setLineWidth(0.6)
    c.setStrokeColor(HexColor(PURPLE))
    c.setDash([3, 2])
    c.rect((105 - WINDOW_MM / 2) * mm, (148.5 - WINDOW_MM / 2) * mm,
           WINDOW_MM * mm, WINDOW_MM * mm, stroke=1)
    c.setDash()
    text(105, 146, "KESİP ÇIKARIN", 10, PURPLE, True, True)
    text(105, 153, "44 × 44 mm", 9, DIM, False, True)
    text(105, 195, "Kod merkezleri arası 60 mm   /   Her kod 8 × 8 mm", 9, DIM, False, True)
    line(17, 206, 193, 206)
    text(17, 219, "Çekimden önce", 15, bold=True)
    text(17, 229, "Pencerede yalnızca boş kâğıt görünsün. Arka planı, yazıları, tutucuları ve elinizi dışarıda tutun.", 10, DIM)
    text(17, 237, "Arka kamerayı yüzeye paralel tutun. Dört kodun tamamını kadraja alıp merkeze odaklanın.", 10, DIM)
    text(17, 245, "Flaşı kapatın. Homojen arka ışık veya dağınık ön ışık kullanın. Işık türünü kayda ekleyin.", 10, DIM)
    line(17, 258, 193, 258)
    text(17, 271, "Ölçek denetimi", 10, TEAL, True)
    text(17, 278, "İki uç arasını cetvelle ölçün.", 9, DIM)
    line(143, 275, 193, 275, INK, 1)
    for i in range(51):
        tick = 4 if i in (0, 50) else (2.5 if i % 5 == 0 else 1)
        line(143 + i, 275 - tick, 143 + i, 275, INK, 0.65)
    text(168, 281, "50 mm", 9, bold=True, center=True)
    c.showPage()
    c.save()


if __name__ == "__main__":
    build(ROOT / "docs" / "kalibrasyon.pdf")
