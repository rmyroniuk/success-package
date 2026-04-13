"""
SAP Success Package Builder
----------------------------
Reads/writes .pptx Success Package decks.
All content generation is handled externally (by Claude Code).
This script handles structure and text replacement only.

Operations:
    python builder.py inspect <file>              # Print slide structure
    python builder.py apply <file> <json> <out>   # Apply changes from JSON
"""

import sys
import json
import copy
import re
from pptx import Presentation
from pptx.util import Pt, Emu
from lxml import etree

NSMAP = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}

# ─────────────────────────────────────────────
# Slide classification
# ─────────────────────────────────────────────

def classify_slides(prs):
    """Return a list of dicts describing each slide's role."""
    slides = []
    for i, slide in enumerate(prs.slides):
        texts = [s.text.strip() for s in slide.shapes if hasattr(s, 'text') and s.text.strip()]
        full = ' '.join(texts)

        if i == 0:
            role = 'cover'
        elif 'Thank you' in full or 'thank you' in full.lower() and i == len(prs.slides) - 1:
            role = 'closing'
        elif 'What is included' in full or 'Business Value' in full:
            role = 'summary'
        else:
            role = 'module'

        # Try to extract module number from title
        module_num = None
        module_name = None
        for t in texts:
            m = re.match(r'^(\d+[a-z]?)\.\s+(.+)', t)
            if m:
                module_num = m.group(1)
                module_name = m.group(2).strip()
                break

        slides.append({
            'index': i,
            'role': role,
            'module_num': module_num,
            'module_name': module_name,
            'title': texts[0] if texts else '',
        })
    return slides


# ─────────────────────────────────────────────
# Inspection
# ─────────────────────────────────────────────

def inspect(path):
    prs = Presentation(path)
    slides = classify_slides(prs)
    print(f"\nFile: {path}")
    print(f"Slides: {len(prs.slides)}\n")
    for s in slides:
        label = f"[{s['role'].upper()}]"
        mod = f"  Module {s['module_num']}: {s['module_name']}" if s['module_num'] else ''
        print(f"  Slide {s['index'] + 1:>2}  {label:<12}  {s['title'][:60]}{mod}")
    print()


# ─────────────────────────────────────────────
# XML helpers
# ─────────────────────────────────────────────

def clone_slide(prs, source_index):
    """Deep-copy a slide and append it at the end. Returns new slide."""
    src = prs.slides[source_index]
    xml = copy.deepcopy(src._element)

    # Add slide to presentation
    slide_layout = src.slide_layout
    new_slide = prs.slides.add_slide(slide_layout)

    # Replace the new slide's spTree with the cloned one
    new_sp_tree = xml.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cSld'
                           '/{http://schemas.openxmlformats.org/drawingml/2006/main}spTree'
                           if False else './/')

    # Simpler: replace entire element tree
    sp = new_slide._element
    sp.getparent().replace(sp, xml)

    # Patch the relationship ID so it points to the new slide
    # (pptx handles this internally when add_slide is called, but we replaced the element)
    # Re-register the slide
    prs.slides._sldIdLst[-1].set('id', str(max(
        int(e.get('id')) for e in prs.slides._sldIdLst
    )))

    return prs.slides[-1]


def delete_slide(prs, index):
    """Remove a slide by index (0-based)."""
    xml_slides = prs.slides._sldIdLst
    slide = prs.slides[index]

    # Remove from rId list
    rId = prs.slides._sldIdLst[index].get(
        '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    )
    prs.part.drop_rel(rId)

    del xml_slides[index]


def move_slide(prs, from_index, to_index):
    """Move slide at from_index to to_index."""
    sldIdLst = prs.slides._sldIdLst
    el = sldIdLst[from_index]
    sldIdLst.remove(el)
    sldIdLst.insert(to_index, el)


# ─────────────────────────────────────────────
# Text replacement
# ─────────────────────────────────────────────

def set_text_preserving_format(shape, new_text):
    """
    Replace all text in a shape's text frame with new_text,
    preserving the formatting of the first run in the first paragraph.
    Use \\n for line breaks within paragraphs, \\n\\n for new paragraphs.
    """
    if not hasattr(shape, 'text_frame'):
        return

    tf = shape.text_frame
    if not tf.paragraphs:
        return

    # Capture format from first real run
    first_run_xml = None
    for para in tf.paragraphs:
        for run in para.runs:
            if run.text.strip():
                first_run_xml = copy.deepcopy(run._r)
                break
        if first_run_xml is not None:
            break

    # Capture paragraph format from first para
    first_para_xml = copy.deepcopy(tf.paragraphs[0]._p)

    # Clear all existing paragraphs from the text frame XML
    txBody = tf._txBody
    for p in txBody.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}p'):
        txBody.remove(p)

    # Split into paragraphs
    paragraphs = new_text.split('\n\n') if '\n\n' in new_text else [new_text]

    for para_text in paragraphs:
        new_p = copy.deepcopy(first_para_xml)
        # Remove existing runs from the copied para
        for r in new_p.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}r'):
            new_p.remove(r)

        # Split by \n for line breaks within a paragraph
        lines = para_text.split('\n')
        for li, line in enumerate(lines):
            new_r = copy.deepcopy(first_run_xml) if first_run_xml is not None else \
                etree.SubElement(new_p, '{http://schemas.openxmlformats.org/drawingml/2006/main}r')
            t = new_r.find('{http://schemas.openxmlformats.org/drawingml/2006/main}t')
            if t is None:
                t = etree.SubElement(new_r, '{http://schemas.openxmlformats.org/drawingml/2006/main}t')
            t.text = line
            new_p.append(new_r)

            if li < len(lines) - 1:
                # Add line break
                br = etree.SubElement(new_p, '{http://schemas.openxmlformats.org/drawingml/2006/main}br')

        txBody.append(new_p)


def find_shape_by_name(slide, name):
    for shape in slide.shapes:
        if shape.name == name:
            return shape
    return None


def find_shapes_containing(slide, keyword):
    """Return all shapes whose text contains keyword."""
    results = []
    for shape in slide.shapes:
        if hasattr(shape, 'text') and keyword.lower() in shape.text.lower():
            results.append(shape)
    return results


def replace_in_shape(shape, replacements: dict):
    """Apply {old: new} text replacements in a shape, run by run."""
    if not hasattr(shape, 'text_frame'):
        return
    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            for old, new in replacements.items():
                if old in run.text:
                    run.text = run.text.replace(old, new)


def replace_in_slide(slide, replacements: dict):
    """Apply replacements across all shapes in a slide."""
    for shape in slide.shapes:
        replace_in_shape(shape, replacements)


# ─────────────────────────────────────────────
# High-level operations (called from apply_changes)
# ─────────────────────────────────────────────

def op_reorder(prs, op):
    """
    Move a module slide.
    op = {"type": "reorder", "from": 1, "to": 3}
    from/to are 1-based module slide numbers (not overall slide index).
    """
    slides_info = classify_slides(prs)
    modules = [s for s in slides_info if s['role'] == 'module']

    from_mod = op['from'] - 1  # 0-based in modules list
    to_mod = op['to'] - 1

    from_idx = modules[from_mod]['index']

    # Recalculate after potential earlier moves
    move_slide(prs, from_idx, modules[to_mod]['index'])
    print(f"  Moved module {op['from']} to position {op['to']}")


def op_delete(prs, op):
    """
    Delete a module slide.
    op = {"type": "delete", "module": 3}
    """
    slides_info = classify_slides(prs)
    modules = [s for s in slides_info if s['role'] == 'module']
    idx = modules[op['module'] - 1]['index']
    delete_slide(prs, idx)
    print(f"  Deleted module {op['module']}")


def op_replace_text(prs, op):
    """
    Replace text across one or all slides.
    op = {"type": "replace_text", "slide": 3, "replacements": {"old": "new"}}
    slide is optional; if omitted, applies to all slides.
    """
    replacements = op['replacements']
    if 'slide' in op:
        replace_in_slide(prs.slides[op['slide'] - 1], replacements)
        print(f"  Replaced text on slide {op['slide']}")
    else:
        for slide in prs.slides:
            replace_in_slide(slide, replacements)
        print(f"  Replaced text across all slides")


def op_clone_module(prs, op):
    """
    Clone an existing module slide as a new module.
    op = {"type": "clone_module", "source_module": 1, "position": 4}
    Then you'd follow with replace_text to fill in new content.
    """
    slides_info = classify_slides(prs)
    modules = [s for s in slides_info if s['role'] == 'module']
    src_idx = modules[op['source_module'] - 1]['index']

    clone_slide(prs, src_idx)

    # Move to desired position if specified
    if 'position' in op:
        slides_info2 = classify_slides(prs)
        modules2 = [s for s in slides_info2 if s['role'] == 'module']
        new_idx = len(prs.slides) - 1
        target_idx = modules2[op['position'] - 2]['index'] + 1 if op['position'] > 1 else modules2[0]['index']
        move_slide(prs, new_idx, target_idx)

    print(f"  Cloned module {op['source_module']} to position {op.get('position', 'end')}")


# ─────────────────────────────────────────────
# Apply a changes JSON file
# ─────────────────────────────────────────────

def apply_changes(input_path, changes_path, output_path):
    with open(changes_path, 'r', encoding='utf-8') as f:
        changes = json.load(f)

    prs = Presentation(input_path)

    for op in changes.get('operations', []):
        t = op['type']
        print(f"  Operation: {t}")
        if t == 'reorder':
            op_reorder(prs, op)
        elif t == 'delete':
            op_delete(prs, op)
        elif t == 'replace_text':
            op_replace_text(prs, op)
        elif t == 'clone_module':
            op_clone_module(prs, op)
        else:
            print(f"  Unknown operation: {t}")

    prs.save(output_path)
    print(f"\nSaved: {output_path}")


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == 'inspect':
        inspect(sys.argv[2])

    elif cmd == 'apply':
        if len(sys.argv) < 5:
            print("Usage: python builder.py apply <input.pptx> <changes.json> <output.pptx>")
            sys.exit(1)
        apply_changes(sys.argv[2], sys.argv[3], sys.argv[4])

    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
