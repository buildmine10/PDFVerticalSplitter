import sys
from PyPDF2 import PdfReader, PdfWriter
from PyPDF2.generic import RectangleObject
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import io
import fitz
import os

LETTER_HEIGHT = 792.0  # 11 inches in points
LETTER_WIDTH = 612.0   # 8.5 inches in points


A4_HEIGHT = 842.0
A4_WIDTH = 595.0

PAGE_WIDTH = LETTER_WIDTH
PAGE_HEIGHT = LETTER_HEIGHT

def split_pdf(input_path, output_path, cut_points=None):
    """
    Split a PDF into multiple pages of fixed height, starting at given cut points.

    Parameters:
        input_path (str): Path to the input PDF.
        output_path (str): Path to save the output PDF.
        page_height (float): Desired output page height (in PDF points).
        cut_points (list of float): List of vertical start positions (y-offsets).
                                    Each will become the top of a new page.
    """
    
    aspect_ratio = PAGE_HEIGHT / PAGE_WIDTH

    if cut_points is None:
        cut_points = [0]  # default: start at bottom

    reader = PdfReader(input_path)
    writer = PdfWriter()

    # Assume we only split the first page (extend if multiple later)
    page = reader.pages[0]
    media_box = page.mediabox
    page_width = float(media_box.width)

    page_width_total = float(reader.pages[0].mediabox.width)

    page_height = page_width_total * aspect_ratio

    page_height_total = float(reader.pages[0].mediabox.height)

    # invert cuts so they're from the top down
    cuts_inverted = [page_height_total - c * page_height - page_height for c in cut_points]

    for start in cuts_inverted:
        # Define a crop box: keep full width, limit vertical span
        crop_box = RectangleObject([
            0,                        # x0 (left)
            start,                    # y0 (bottom)
            page_width,               # x1 (right)
            start + page_height       # y1 (top)
        ])

        # Add the page to writer (makes a copy)
        new_page = page#page.clone(writer)#writer.add_page(page)

        new_page.mediabox = crop_box
        new_page.cropbox = crop_box
        writer.add_page(new_page)

    with open(output_path, "wb") as f:
        writer.write(f)

def clone_pages(input_path, output_path):
    doc = fitz.open(input_path)
    new_doc = fitz.open()  # empty PDF

    for page in doc:
        # Insert a copy of the page into new_doc
        new_doc.insert_pdf(doc, from_page=page.number, to_page=page.number)

    new_doc.save(output_path)
    new_doc.close()
    doc.close()

def clean_pdf(input_path, output_path, cut_points=None):
    if cut_points is None:
        cut_points = [0]  # default: start at bottom

    pdf = fitz.open(input_path)

    for page_index, page in enumerate(pdf):
        if page_index == len(pdf) - 1:
            break

        page_width = page.rect.width
        page_height_total = page.rect.height

        # Invert cuts from top down
        start = cut_points[page_index] * page_height_total
        end = cut_points[page_index + 1] * page_height_total

        rectHeight = page_height_total - (end - start)

        # White out everything below the slice (0 = bottom)
        #rect = fitz.Rect(0, 0, page_width, end - start)
        rect = fitz.Rect(0, page_height_total - rectHeight, page_width, page_height_total)
        page.draw_rect(rect, fill=(1, 1, 1), color=None)  # color=None avoids border

        # Optionally, you could white out above the slice instead:
        # rect_top = fitz.Rect(0, start + page_height, page_width, page_height_total)
        # page.draw_rect(rect_top, fill=(1,1,1), color=None)

    pdf.save(output_path)

def pad_pdf(input_path, output_path, padding=None):
    doc = fitz.open(input_path)
    new_doc = fitz.open()  # empty PDF

    if padding == None:
        padding = PAGE_HEIGHT*0.025

    for page in doc:
        # Get original page size
        w, h = page.rect.width, page.rect.height

        # Create a new blank letter-sized page
        new_page = new_doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)

        # Calculate position to center the original page
        x_offset = (PAGE_WIDTH - w) / 2
        y_offset = (PAGE_HEIGHT - h) / 2

        target_rect = fitz.Rect(padding, padding, PAGE_WIDTH - padding, PAGE_HEIGHT - padding)


        # Insert the original page onto the new page
        new_page.show_pdf_page(
            target_rect,      # target rectangle
            doc,                # source document
            page.number,        # source page index
            clip=page.rect      # only the original page area
        )

    new_doc.save(output_path)
    new_doc.close()
    doc.close()

def add_percentile_number(input_path, output_path, percentiles=[i*5 for i in range(21)], margin=LETTER_HEIGHT*0.025):
    doc = fitz.open(input_path)

    for page in doc:
        page_width = page.rect.width
        page_height = page.rect.height

        for p in percentiles:
            # Compute y-coordinate (0 = top, page_height = bottom)
            y = (page_height - 2 * margin) * (p / 100) + margin

            # Draw a small tick mark on the left margin
            page.draw_line(
                p1=(0, y),
                p2=(margin/1.5, y),
                color=(0,0,0),
                width=1
            )

            # Draw the percentile text
            page.insert_text(
                point=(0, y - 4),  # small offset
                text=f"{p}",
                fontsize=8,
                color=(0,0,0)
            )
        
        for index, _ in enumerate(percentiles):
            if index == len(percentiles) - 1:
                break

            p = (percentiles[index] + percentiles[index + 1]) * 0.5
            # Compute y-coordinate (0 = top, page_height = bottom)
            y = (page_height - 2 * margin) * (p / 100) + margin

            # Draw a small tick mark on the left margin
            page.draw_line(
                p1=(0, y),
                p2=(margin/4, y),
                color=(0,0,0),
                width=1
            )


    doc.save(output_path)
    doc.close()

if __name__ == "__main__":
    input_pdf = sys.argv[1]
    output_pdf = sys.argv[2]

    # Default to letter height if not specified

    if len(sys.argv) < 4:
        print("First Parameter: Input pdf path")
        print("Second Parameter: Output pdf path")
        print("Third Parameter: Output pdf path")
        print("Fourth parameter (Optional): Is Letter paper (default: true)")
        print("Fifth parameter (Optional): Print alignment lines (default: false)")
    else:

        #Input python splitter.py [input pdf path] [output pdf path] "length of page 1, length of page 2, ..." [aspect ratio]

        cuts = list(map(float, sys.argv[3].split(","))) if len(sys.argv) > 3 else [0]

        new_cuts = [0]
        for cut in cuts:
            new_cuts.append(new_cuts[-1] + cut)
        new_cuts = new_cuts[1:]

        isLetterPaper = True
        if len(sys.argv) > 4:
            arg = sys.argv[4].lower()  # make it case-insensitive
            isLetterPaper = arg in ("true", "1", "yes")  # interpret these as True


        if isLetterPaper:
            PAGE_HEIGHT = LETTER_HEIGHT
            PAGE_WIDTH = LETTER_WIDTH
        else:
            PAGE_HEIGHT = A4_HEIGHT
            PAGE_WIDTH = A4_WIDTH



        isPrintingAlignmentLines = False
        if len(sys.argv) > 5:
            arg = sys.argv[5].lower()  # make it case-insensitive
            isPrintingAlignmentLines = arg in ("true", "1", "yes")  # interpret these as True


        split_pdf(input_pdf, output_pdf, new_cuts)

        clone_pages(output_pdf, "temp.pdf")

        clean_pdf("temp.pdf", output_pdf, new_cuts)

        pad_pdf(output_pdf, "temp.pdf")

        if isPrintingAlignmentLines:
            add_percentile_number("temp.pdf", output_pdf)

            # Delete the temporary file
            if os.path.exists("temp.pdf"):
                os.remove("temp.pdf")
        else:
            os.rename("temp.pdf", output_pdf)


