import streamlit as st
import fitz  # PyMuPDF
import io
import os
from docx2pdf import convert # For Word support (requires LibreOffice/Word on server)

# --- PATHS TO YOUR PERMANENT IMAGES ---
HEADER_PATH = "header.jpg"
FOOTER_PATH = "footer.jpg"
CENTER_PATH = "logo.png"

def get_aspect_ratio(path):
    try:
        pix = fitz.Pixmap(path)
        ar = pix.width / pix.height
        pix = None
        return ar
    except:
        temp_doc = fitz.open(path)
        ar = temp_doc[0].rect.width / temp_doc[0].rect.height
        temp_doc.close()
        return ar

def process_document(input_file, h_height, f_height, c_height):
    # Check if file is Word and needs conversion
    if input_file.name.endswith('.docx'):
        # For a live cloud server, specialized conversion tools are needed. 
        # This logic assumes the file is already a PDF-compatible stream.
        st.warning("Note: Cloud conversion for .docx requires additional server-side setup.")
    
    doc = fitz.open(stream=input_file.read(), filetype="pdf")
    
    h_ar = get_aspect_ratio(HEADER_PATH)
    f_ar = get_aspect_ratio(FOOTER_PATH)
    c_ar = get_aspect_ratio(CENTER_PATH)
    margin = 20

    for page in doc:
        page_rect = page.rect
        available_width = page_rect.width - 2 * margin

        # 1. Center Image (Numeric Input Height)
        c_w = c_height * c_ar
        if c_w > page_rect.width:
            c_w = page_rect.width * 0.8
            c_h = c_w / c_ar
        else:
            c_h = c_height
        c_x0 = (page_rect.width - c_w) / 2
        c_y0 = (page_rect.height - c_h) / 2
        page.insert_image(fitz.Rect(c_x0, c_y0, c_x0 + c_w, c_y0 + c_h), filename=CENTER_PATH)

        # 2. Header (Numeric Input Height)
        h_w = h_height * h_ar
        h_x0 = margin + (available_width - h_w) / 2
        page.insert_image(fitz.Rect(h_x0, 0, h_x0 + h_w, h_height), filename=HEADER_PATH)

        # 3. Footer (Numeric Input Height)
        h_y_bottom = page_rect.height - f_height
        f_w = f_height * f_ar
        f_x0 = margin + (available_width - f_w) / 2
        page.insert_image(fitz.Rect(f_x0, h_y_bottom, f_x0 + f_w, page_rect.height), filename=FOOTER_PATH)

    output_stream = io.BytesIO()
    doc.save(output_stream)
    doc.close()
    return output_stream.getvalue()

# --- Streamlit UI ---
st.set_page_config(page_title="Universal Brander", layout="wide")
st.title("📂 Universal Document Brander")

# Sidebar for numeric inputs
with st.sidebar:
    st.header("🔢 Precise Height Settings")
    h_size = st.number_input("Header Height (px)", min_value=10, max_value=300, value=51, step=1)
    f_size = st.number_input("Footer Height (px)", min_value=10, max_value=300, value=50, step=1)
    c_size = st.number_input("Center Logo Height (px)", min_value=50, max_value=1000, value=500, step=10)

# Main Area - Expanded to accept PDF and Word
uploaded_file = st.file_uploader("Upload Document", type=["pdf", "docx"])

if uploaded_file and st.button("✨ Apply Branding"):
    with st.spinner("Processing..."):
        try:
            final_pdf = process_document(uploaded_file, h_size, f_size, c_size)
            st.success("Branding complete!")
            st.download_button("📥 Download Branded PDF", data=final_pdf, file_name=f"Branded_{uploaded_file.name}.pdf")
        except Exception as e:
            st.error(f"Error: {e}")