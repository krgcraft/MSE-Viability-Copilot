"""Real extraction from the RM case-notes deck (.pptx) using python-pptx."""
from pptx import Presentation


def extract_notes(pptx_path: str) -> str:
    prs = Presentation(pptx_path)
    text_chunks = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    text = "".join(run.text for run in para.runs)
                    if text.strip():
                        text_chunks.append(text.strip())
    # The last chunk is the actual free-text case note (title/header come first)
    return text_chunks[-1] if text_chunks else ""


if __name__ == "__main__":
    import sys
    print(extract_notes(sys.argv[1]))
