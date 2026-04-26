"""Tests for the document parser service."""

import csv
import json
import os
import tempfile
import pytest

from backend.app.services.parser import parse_document


class TestParseDocument:
    """Tests for the parse_document function."""

    def test_parse_nonexistent_file_raises_file_not_found(self):
        """Should raise FileNotFoundError for missing file."""
        with pytest.raises(FileNotFoundError, match="File not found"):
            parse_document("/nonexistent/path/file.txt")

    def test_parse_unsupported_file_type_raises_value_error(self):
        """Should raise ValueError for unsupported file extensions."""
        with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
            f.write(b"some content")
            f.flush()
            try:
                with pytest.raises(ValueError, match="Unsupported file type"):
                    parse_document(f.name)
            finally:
                os.unlink(f.name)

    def test_parse_txt_file(self):
        """Should read plain text files."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("Hello world\nThis is a test.")
            f.flush()
            try:
                result = parse_document(f.name)
                assert "Hello world" in result
                assert "This is a test" in result
            finally:
                os.unlink(f.name)

    def test_parse_md_file(self):
        """Should read Markdown files."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write("# Title\n\nParagraph content here.")
            f.flush()
            try:
                result = parse_document(f.name)
                assert "# Title" in result
                assert "Paragraph content here." in result
            finally:
                os.unlink(f.name)

    def test_parse_csv_file(self):
        """Should parse CSV files using pandas."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["input", "actual_output"])
            writer.writerow(["What is AI?", "AI is artificial intelligence"])
            writer.writerow(["What is ML?", "ML is machine learning"])
            f.flush()
            try:
                result = parse_document(f.name)
                assert "What is AI?" in result
                assert "AI is artificial intelligence" in result
            finally:
                os.unlink(f.name)

    def test_parse_empty_txt_file_raises_runtime_error(self):
        """Should raise RuntimeError for empty text files."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("")
            f.flush()
            try:
                with pytest.raises(RuntimeError, match="empty"):
                    parse_document(f.name)
            finally:
                os.unlink(f.name)

    def test_parse_pdf_with_pymupdf(self):
        """Should parse PDF files using PyMuPDF."""
        try:
            import fitz
        except ImportError:
            pytest.skip("PyMuPDF not installed")

        # Create a simple PDF using PyMuPDF
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            doc = fitz.open()
            page = doc.new_page()
            text_point = fitz.Point(72, 72)
            page.insert_text(text_point, "This is test PDF content.", fontsize=12)
            doc.save(tmp_path)
            doc.close()

            result = parse_document(tmp_path)
            assert "This is test PDF content" in result
        finally:
            os.unlink(tmp_path)

    def test_parse_unicode_txt_file(self):
        """Should handle UTF-8 and fallback to latin-1."""
        # UTF-8 content
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("Hello café — Unicode test: 日本語")
            f.flush()
            try:
                result = parse_document(f.name)
                assert "café" in result
                assert "日本語" in result
            finally:
                os.unlink(f.name)

    def test_parse_csv_file_with_context(self):
        """Should parse CSV with context-like content."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["input", "actual_output", "context"])
            writer.writerow(["What is AI?", "Artificial intelligence", "AI is a field of CS"])
            f.flush()
            try:
                result = parse_document(f.name)
                assert "What is AI?" in result
            finally:
                os.unlink(f.name)