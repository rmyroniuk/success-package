"""
create_package.py
-----------------
Generates a new SAP Success Package .pptx from template.pptx + package_data.py.

Usage:
    python create_package.py <output.pptx>
"""

import sys
import copy
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from pptx import Presentation
from pptx.util import Pt
from lxml import etree

from package_data import PACKAGE

TEMPLATE = r'C:\Users\rober\OneDrive\Documents\000_Claude\success_package\template.pptx'
A_NS = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P_NS = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


# ─────────────────────────────────────────────────────────────────────────────
# Low-level helpers
# ─────────────────────────────────────────────────────────────────────────────

def a(tag):
    return f'{{{A_NS}}}{tag}'


def first_run_template(shape):
    """Return a deep copy of the first non-empty run in a shape, or None."""
    if not hasattr(shape, 'text_frame'):
        return None
    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            if run.text.strip():
                return copy.deepcopy(run._r)
    return None


def make_run(text, run_template, bold=None):
    """Build an <a:r> element from a template run, overriding text and optionally bold."""
    r = copy.deepcopy(run_template)
    t = r.find(a('t'))
    if t is None:
        t = etree.SubElement(r, a('t'))
    t.text = text
    if bold is not None:
        rPr = r.find(a('rPr'))
        if rPr is not None:
            rPr.set('b', '1' if bold else '0')
    return r


def make_para(run_template, texts_and_styles, para_template=None):
    """
    Build an <a:p> element.
    texts_and_styles: list of (text, bold) tuples
    """
    if para_template is not None:
        p = copy.deepcopy(para_template)
        # Remove all runs and brs
        for child in list(p):
            if child.tag in (a('r'), a('br')):
                p.remove(child)
    else:
        p = etree.Element(a('p'))

    for text, bold in texts_and_styles:
        r = make_run(text, run_template, bold=bold)
        p.append(r)
    return p


def set_simple_text(shape, text):
    """Replace all text in shape with a single run, preserving first run format."""
    if not hasattr(shape, 'text_frame'):
        return
    run_tmpl = first_run_template(shape)
    if run_tmpl is None:
        return
    tf = shape.text_frame
    txBody = tf._txBody

    # Get para template (first para with content)
    para_tmpl = None
    for para in tf.paragraphs:
        if para.runs:
            para_tmpl = copy.deepcopy(para._p)
            break

    # Clear
    for p in txBody.findall(a('p')):
        txBody.remove(p)

    # Build single paragraph
    new_p = make_para(run_tmpl, [(text, None)], para_tmpl)
    txBody.append(new_p)


def set_bold_normal_text(shape, bold_text, normal_text):
    """
    Replace all text in shape with two runs: bold prefix + normal body.
    Preserves first run's font formatting (size, color) for both runs.
    """
    if not hasattr(shape, 'text_frame'):
        return
    run_tmpl = first_run_template(shape)
    if run_tmpl is None:
        return
    tf = shape.text_frame
    txBody = tf._txBody

    # Get para template
    para_tmpl = None
    for para in tf.paragraphs:
        if para.runs:
            para_tmpl = copy.deepcopy(para._p)
            break

    # Clear
    for p in txBody.findall(a('p')):
        txBody.remove(p)

    # Build paragraph with bold run + normal run
    # endParaRPr must always be the last child of a:p — save it, strip it, re-add it last.
    new_p = copy.deepcopy(para_tmpl) if para_tmpl is not None else etree.Element(a('p'))
    end_rpr = new_p.find(a('endParaRPr'))
    if end_rpr is not None:
        new_p.remove(end_rpr)
    for child in list(new_p):
        if child.tag in (a('r'), a('br')):
            new_p.remove(child)

    bold_r = make_run(bold_text, run_tmpl, bold=True)
    norm_r = make_run(normal_text, run_tmpl, bold=False)
    new_p.append(bold_r)
    new_p.append(norm_r)
    if end_rpr is not None:
        new_p.append(end_rpr)
    txBody.append(new_p)


def replace_runs_text(shape, old, new):
    """Simple run-by-run text replacement."""
    if not hasattr(shape, 'text_frame'):
        return
    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            if old in run.text:
                run.text = run.text.replace(old, new)


# ─────────────────────────────────────────────────────────────────────────────
# Slide finders
# ─────────────────────────────────────────────────────────────────────────────

def find_shape(slide, name_contains=None, text_contains=None, left_gt=None, left_lt=None):
    """Find first shape matching criteria."""
    for shape in slide.shapes:
        if name_contains and name_contains not in shape.name:
            continue
        if text_contains:
            t = shape.text if hasattr(shape, 'text') else ''
            if text_contains not in t:
                continue
        if left_gt and shape.left <= left_gt:
            continue
        if left_lt and shape.left >= left_lt:
            continue
        return shape
    return None


def find_shapes(slide, name_contains=None, left_gt=None, left_lt=None):
    results = []
    for shape in slide.shapes:
        if name_contains and name_contains not in shape.name:
            continue
        if left_gt and shape.left <= left_gt:
            continue
        if left_lt and shape.left >= left_lt:
            continue
        results.append(shape)
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Slide builders
# ─────────────────────────────────────────────────────────────────────────────

def update_cover(slide, pkg):
    for shape in slide.shapes:
        if not hasattr(shape, 'text_frame') or not shape.text.strip():
            continue
        t = shape.text.strip()

        if 'Creating Agentic AI Solutions' in t or 'Success Package' in t:
            # Title + subtitle in same shape — keep structure, replace text
            tf = shape.text_frame
            paras = tf.paragraphs
            if paras:
                # Para 0: main title
                for run in paras[0].runs:
                    if run.text.strip():
                        run.text = pkg['cover_title']
                        break
            if len(paras) > 1:
                for run in paras[1].runs:
                    if run.text.strip():
                        run.text = pkg['cover_subtitle']
                        break

        elif 'Product Management' in t:
            replace_runs_text(shape, 'Product Management', pkg['cover_team'])
            replace_runs_text(shape, 'May 2026', pkg['cover_date'])
            replace_runs_text(shape, 'April 2026', pkg['cover_date'])


def update_closing(slide, pkg):
    for shape in slide.shapes:
        if not hasattr(shape, 'text') or not shape.text.strip():
            continue
        t = shape.text.strip()
        if 'Robert' in t or 'Myroniuk' in t or 'Senior Product' in t:
            # Replace name/title runs
            replace_runs_text(shape, 'Robert Myroniuk Jr.', pkg['closing_name'])
            replace_runs_text(shape, 'Robert Myroniuk', pkg['closing_name'])
            replace_runs_text(shape, 'Senior Product Manager, BTP & BDC', pkg['closing_title'].split('\n')[0])
            replace_runs_text(shape, 'Senior Product Management – Artificial Intelligence', pkg['closing_title'].split('\n')[0])
            if len(pkg['closing_title'].split('\n')) > 1:
                replace_runs_text(shape, 'SAP BTP Advanced Layer', pkg['closing_title'].split('\n')[1])


def build_content_box(shape, module):
    """
    Rebuild the large left-side content rectangle with:
    Overview (bold heading) → overview body → topic bullets →
    [empty] → Core Capabilities (bold heading) → core caps body → bullets
    """
    if not hasattr(shape, 'text_frame'):
        return

    tf = shape.text_frame
    txBody = tf._txBody
    paras = tf.paragraphs

    # ── Capture paragraph templates ──────────────────────────────────────────
    # Para 0: has bold "Overview" run (large) and normal body run
    # Para 1-4: normal bullet paras
    # Para 5: empty
    # Para 6: has bold "Core Capabilities" run and normal body run
    # Para 7-10: normal bullet paras

    # We need:
    # - heading_para_tmpl: from para 0 (bold heading + br + body)
    # - bullet_para_tmpl:  from para 1 (normal body)
    # - empty_para_tmpl:   from para 5 (empty)
    # - core_para_tmpl:    from para 6

    heading_para_tmpl = copy.deepcopy(paras[0]._p) if len(paras) > 0 else None
    bullet_para_tmpl  = copy.deepcopy(paras[1]._p) if len(paras) > 1 else None
    empty_para_tmpl   = copy.deepcopy(paras[5]._p) if len(paras) > 5 else None
    core_para_tmpl    = copy.deepcopy(paras[6]._p) if len(paras) > 6 else None

    # Get run templates for different styles
    bold_run_tmpl   = None
    normal_run_tmpl = None
    for para in paras:
        for run in para.runs:
            if run.font.bold and bold_run_tmpl is None:
                bold_run_tmpl = copy.deepcopy(run._r)
            if not run.font.bold and run.text.strip() and normal_run_tmpl is None:
                normal_run_tmpl = copy.deepcopy(run._r)
        if bold_run_tmpl and normal_run_tmpl:
            break

    if not bold_run_tmpl or not normal_run_tmpl:
        return

    # ── Clear existing paragraphs ─────────────────────────────────────────────
    for p in txBody.findall(a('p')):
        txBody.remove(p)

    # ── Helper: build heading paragraph (bold label + br + body text) ─────────
    def heading_para(heading_text, body_text, tmpl):
        p = copy.deepcopy(tmpl)
        # Clear runs and brs
        for child in list(p):
            if child.tag in (a('r'), a('br')):
                p.remove(child)
        # Add bold heading run
        h_r = copy.deepcopy(bold_run_tmpl)
        t = h_r.find(a('t'))
        if t is None:
            t = etree.SubElement(h_r, a('t'))
        t.text = heading_text
        rPr = h_r.find(a('rPr'))
        if rPr is not None:
            rPr.set('b', '1')
        p.append(h_r)
        # Add line break
        br = etree.SubElement(p, a('br'))
        # Add normal body run
        b_r = copy.deepcopy(normal_run_tmpl)
        t2 = b_r.find(a('t'))
        if t2 is None:
            t2 = etree.SubElement(b_r, a('t'))
        t2.text = body_text
        rPr2 = b_r.find(a('rPr'))
        if rPr2 is not None:
            rPr2.set('b', '0')
        p.append(b_r)
        return p

    def bullet_para(text, tmpl):
        p = copy.deepcopy(tmpl)
        for child in list(p):
            if child.tag == a('r'):
                p.remove(child)
        b_r = copy.deepcopy(normal_run_tmpl)
        t = b_r.find(a('t'))
        if t is None:
            t = etree.SubElement(b_r, a('t'))
        t.text = text
        rPr = b_r.find(a('rPr'))
        if rPr is not None:
            rPr.set('b', '0')
        p.append(b_r)
        return p

    # ── Build Overview section ────────────────────────────────────────────────
    txBody.append(heading_para('Overview', module['overview'], heading_para_tmpl))
    for topic in module['topics']:
        txBody.append(bullet_para(topic, bullet_para_tmpl))

    # ── Empty spacer ─────────────────────────────────────────────────────────
    if empty_para_tmpl is not None:
        txBody.append(copy.deepcopy(empty_para_tmpl))

    # ── Core Capabilities section ─────────────────────────────────────────────
    txBody.append(heading_para('Core Capabilities & Development Tools',
                               module['core_capabilities'], core_para_tmpl or heading_para_tmpl))
    for bullet in module['core_capability_bullets']:
        txBody.append(bullet_para(bullet, bullet_para_tmpl))


def build_services_box(shape, module):
    """Rebuild the BTP Services Covered box."""
    if not hasattr(shape, 'text_frame'):
        return

    tf = shape.text_frame
    txBody = tf._txBody
    paras = tf.paragraphs

    # Capture templates
    header_run_tmpl = None
    service_run_tmpl = None
    optional_run_tmpl = None

    header_para_tmpl  = copy.deepcopy(paras[0]._p) if len(paras) > 0 else None
    empty_para_tmpl   = copy.deepcopy(paras[1]._p) if len(paras) > 1 else None
    service_para_tmpl = copy.deepcopy(paras[2]._p) if len(paras) > 2 else None
    optional_para_tmpl = copy.deepcopy(paras[6]._p) if len(paras) > 6 else None

    for para in paras:
        for run in para.runs:
            if run.font.bold and header_run_tmpl is None:
                header_run_tmpl = copy.deepcopy(run._r)
            if not run.font.bold and run.text.strip() and service_run_tmpl is None:
                service_run_tmpl = copy.deepcopy(run._r)

    if not service_run_tmpl:
        return

    def svc_para(text, tmpl):
        p = copy.deepcopy(tmpl)
        for child in list(p):
            if child.tag == a('r'):
                p.remove(child)
        r = copy.deepcopy(service_run_tmpl)
        t = r.find(a('t'))
        if t is None:
            t = etree.SubElement(r, a('t'))
        t.text = text
        p.append(r)
        return p

    # Clear
    for p in txBody.findall(a('p')):
        txBody.remove(p)

    # Header (keep as-is from template para 0)
    txBody.append(copy.deepcopy(header_para_tmpl))
    # Empty
    if empty_para_tmpl is not None:
        txBody.append(copy.deepcopy(empty_para_tmpl))
    # Services
    for svc in module['services']:
        txBody.append(svc_para(svc, service_para_tmpl))

    # Optional services
    if module.get('services_optional'):
        if empty_para_tmpl is not None:
            txBody.append(copy.deepcopy(empty_para_tmpl))
        # Optional: header run (bold) + ': ' + first service (normal)
        if optional_para_tmpl is not None:
            opt_p = copy.deepcopy(optional_para_tmpl)
            for child in list(opt_p):
                if child.tag in (a('r'), a('br')):
                    opt_p.remove(child)
            # "Optional: " bold run
            if header_run_tmpl:
                opt_r = copy.deepcopy(header_run_tmpl)
                t = opt_r.find(a('t'))
                if t is None:
                    t = etree.SubElement(opt_r, a('t'))
                t.text = 'Optional: '
                opt_p.append(opt_r)
            # first optional service normal run
            svc0_r = copy.deepcopy(service_run_tmpl)
            t0 = svc0_r.find(a('t'))
            if t0 is None:
                t0 = etree.SubElement(svc0_r, a('t'))
            t0.text = module['services_optional'][0]
            opt_p.append(svc0_r)
            txBody.append(opt_p)
            # remaining optional services as separate paras
            for svc in module['services_optional'][1:]:
                txBody.append(svc_para(svc, service_para_tmpl))


def build_engagement_box(shape, module):
    """Update time allocation in engagement box."""
    replace_runs_text(shape, '~ 8 Hours', module['time_allocation'])
    replace_runs_text(shape, '~ 4 Hours', module['time_allocation'])
    replace_runs_text(shape, '~ 2 Hours', module['time_allocation'])
    replace_runs_text(shape, '1-2 Hours', module['session_duration'])
    replace_runs_text(shape, '2-4 Hours', module['session_duration'])


def update_summary_slide(slide, pkg):
    """
    Update the summary slide (slide 2) with new package content.

    Shape mapping (from 2605 template):
      Title 13           → package summary title (run-level replace, preserves formatting)
      TextBox 15364      → 'Description' label (keep)
      TextBox 15365      → package description body
      TextBox 47         → 'Business Value & Outcomes' label (keep)
      TextBox 15368      → business value bullets
      TextBox 15363      → Adoption Planning Checkpoint (keep)

    Module buttons (Rounded Corners):
      3 → module 1,  1 → module 2,  2 → module 3
      8 → module 4, 36 → module 5, 22 → module 6

    Module description text boxes:
      TextBox 4     → module 1 description
      TextBox 30    → module 2 description
      TextBox 29    → module 3 description
      TextBox 15381 → module 4 description
      TextBox 19    → module 5 description
      TextBox 35    → module 6 description
    """
    modules = pkg['modules']

    BUTTON_MAP = {
        'Rectangle: Rounded Corners 3':  0,
        'Rectangle: Rounded Corners 1':  1,
        'Rectangle: Rounded Corners 2':  2,
        'Rectangle: Rounded Corners 8':  3,
        'Rectangle: Rounded Corners 36': 4,
        'Rectangle: Rounded Corners 22': 5,
    }

    TEXTBOX_MAP = {
        'TextBox 4':     0,
        'TextBox 30':    1,
        'TextBox 29':    2,
        'TextBox 15381': 3,
        'TextBox 19':    4,
        'TextBox 35':    5,
    }

    for shape in slide.shapes:
        if not hasattr(shape, 'text_frame'):
            continue
        name = shape.name

        # ── Summary title: replace run text directly, never rebuild paragraph ──
        if name == 'Title 13':
            for para in shape.text_frame.paragraphs:
                runs = [r for r in para.runs if r.text.strip()]
                if runs:
                    runs[0].text = pkg.get('summary_title_display', pkg['summary_title'])
                    # Clear any extra runs beyond the first
                    p_elem = para._p
                    all_r = p_elem.findall(a('r'))
                    for r_elem in all_r[1:]:
                        p_elem.remove(r_elem)
                    break

        # ── Package description ────────────────────────────────────────────────
        elif name == 'TextBox 15365':
            set_simple_text(shape, pkg['description'])

        # ── Business value bullets ─────────────────────────────────────────────
        elif name == 'TextBox 15368':
            tf = shape.text_frame
            txBody = tf._txBody
            bullet_tmpl = None
            run_tmpl = None
            for para in tf.paragraphs:
                if para.runs:
                    bullet_tmpl = copy.deepcopy(para._p)
                    run_tmpl = copy.deepcopy(para.runs[0]._r)
                    break
            if bullet_tmpl is None or run_tmpl is None:
                continue
            for p in txBody.findall(a('p')):
                txBody.remove(p)
            for bullet in pkg['business_value']:
                new_p = copy.deepcopy(bullet_tmpl)
                for child in list(new_p):
                    if child.tag == a('r'):
                        new_p.remove(child)
                r = copy.deepcopy(run_tmpl)
                t = r.find(a('t'))
                if t is None:
                    t = etree.SubElement(r, a('t'))
                t.text = bullet
                new_p.append(r)
                txBody.append(new_p)

        # ── Module buttons ─────────────────────────────────────────────────────
        elif name in BUTTON_MAP:
            mod = modules[BUTTON_MAP[name]]
            for para in shape.text_frame.paragraphs:
                runs = para.runs
                if not runs:
                    continue
                # Capture bold run template from first run
                bold_tmpl = copy.deepcopy(runs[0]._r)
                # Clear ALL runs from paragraph; save endParaRPr so we can restore it last
                p_elem = para._p
                end_rpr = p_elem.find(a('endParaRPr'))
                if end_rpr is not None:
                    p_elem.remove(end_rpr)
                for r_elem in p_elem.findall(a('r')):
                    p_elem.remove(r_elem)
                # Write single run: "N. Name" (bold)
                new_r = copy.deepcopy(bold_tmpl)
                t = new_r.find(a('t'))
                if t is None:
                    t = etree.SubElement(new_r, a('t'))
                t.text = f"{mod['number']}. {mod.get('button_name', mod['name'])}"
                rPr = new_r.find(a('rPr'))
                if rPr is not None:
                    rPr.set('b', '1')
                p_elem.append(new_r)
                # endParaRPr must be the last child of <a:p>
                if end_rpr is not None:
                    p_elem.append(end_rpr)
                break

        # ── Module description text boxes ──────────────────────────────────────
        elif name in TEXTBOX_MAP:
            mod = modules[TEXTBOX_MAP[name]]
            full_text = mod['summary_description']
            colon_pos = full_text.find(':')
            bold_text   = full_text[:colon_pos + 1] if colon_pos > 0 else full_text
            normal_text = full_text[colon_pos + 1:]  if colon_pos > 0 else ''

            for para in shape.text_frame.paragraphs:
                runs = para.runs
                if not runs:
                    continue

                # Capture run templates before clearing
                bold_tmpl   = copy.deepcopy(runs[0]._r)
                normal_tmpl = copy.deepcopy(runs[-1]._r)  # last run for normal style

                # Clear ALL runs from paragraph; save endParaRPr so we can restore it last
                p_elem = para._p
                end_rpr = p_elem.find(a('endParaRPr'))
                if end_rpr is not None:
                    p_elem.remove(end_rpr)
                for r_elem in p_elem.findall(a('r')):
                    p_elem.remove(r_elem)

                # Bold run: module name + colon
                bold_r = copy.deepcopy(bold_tmpl)
                t = bold_r.find(a('t'))
                if t is None:
                    t = etree.SubElement(bold_r, a('t'))
                t.text = bold_text
                rPr = bold_r.find(a('rPr'))
                if rPr is not None:
                    rPr.set('b', '1')
                p_elem.append(bold_r)

                # Normal run: description text
                if normal_text:
                    norm_r = copy.deepcopy(normal_tmpl)
                    t2 = norm_r.find(a('t'))
                    if t2 is None:
                        t2 = etree.SubElement(norm_r, a('t'))
                    t2.text = normal_text
                    rPr2 = norm_r.find(a('rPr'))
                    if rPr2 is not None:
                        rPr2.set('b', '0')
                    p_elem.append(norm_r)

                # endParaRPr must be the last child of <a:p>
                if end_rpr is not None:
                    p_elem.append(end_rpr)
                break


def populate_module_slide(slide, module, idx):
    """Fill in all content for a single module slide."""
    module_label = f"{module['number']}. {module['name']}"
    slide_title   = f"{module['slide_prefix']}{module['name']}"

    for shape in slide.shapes:
        if not hasattr(shape, 'text_frame') or not shape.text.strip():
            continue
        t = shape.text.strip()
        left = shape.left

        # ── Title ─────────────────────────────────────────────────────────────
        if shape.name == 'Title':
            paras = shape.text_frame.paragraphs
            if paras and paras[0].runs:
                runs = paras[0].runs
                # Run 0: prefix "SAP BTP Artificial Intelligence – "
                runs[0].text = module['slide_prefix']
                # Run 1: module name
                if len(runs) > 1:
                    runs[1].text = module['name']
                else:
                    runs[0].text = slide_title

        # ── Module number button ──────────────────────────────────────────────
        elif 'Rounded Corners 2' in shape.name and left < 2_000_000:
            set_simple_text(shape, module_label)

        # ── Subtitle description bar ──────────────────────────────────────────
        elif 'Rounded Corners 35' in shape.name:
            # Use the full summary_description with bold prefix + normal body,
            # matching the header style used in slide 2's module description boxes.
            full = module['summary_description']
            colon_pos = full.find(':')
            bold_prefix  = full[:colon_pos + 1] if colon_pos > 0 else module['name'] + ':'
            normal_body  = full[colon_pos + 1:]  if colon_pos > 0 else full
            set_bold_normal_text(shape, bold_prefix, normal_body)

        # ── Large content rectangle (Overview + Core Capabilities) ────────────
        elif 'Rectangle 2' in shape.name and left < 9_000_000 and 'Overview' in t:
            build_content_box(shape, module)

        # ── BTP Services box ──────────────────────────────────────────────────
        elif 'Rectangle 2' in shape.name and left > 9_000_000 and 'BTP Services' in t:
            build_services_box(shape, module)

        # ── Engagement box ────────────────────────────────────────────────────
        elif 'Rectangle 2' in shape.name and left > 9_000_000 and 'Engagement' in t:
            build_engagement_box(shape, module)

        # ── Target Audience — leave unchanged ─────────────────────────────────
        # (no action needed)



# ─────────────────────────────────────────────────────────────────────────────
# Slide cloning
# ─────────────────────────────────────────────────────────────────────────────

def clone_slide(prs, source_index):
    """Clone slide at source_index by copying its shape tree, append at end."""
    src = prs.slides[source_index]
    new_slide = prs.slides.add_slide(src.slide_layout)

    # Copy shape tree from source onto new slide
    src_spTree = src.shapes._spTree
    new_spTree = new_slide.shapes._spTree
    new_spTree.clear()
    for elem in src_spTree:
        new_spTree.append(copy.deepcopy(elem))

    return new_slide


def move_slide(prs, from_index, to_index):
    sldIdLst = prs.slides._sldIdLst
    el = sldIdLst[from_index]
    sldIdLst.remove(el)
    sldIdLst.insert(to_index, el)


def delete_slide(prs, index):
    xml_slides = prs.slides._sldIdLst
    rId = xml_slides[index].get(f'{{{R_NS}}}id')
    prs.part.drop_rel(rId)
    del xml_slides[index]


# ─────────────────────────────────────────────────────────────────────────────
# Main build
# ─────────────────────────────────────────────────────────────────────────────

def build(output_path):
    prs = Presentation(TEMPLATE)

    # Template structure: [0]=cover, [1]=summary, [2..N-2]=modules, [N-1]=closing
    n = len(prs.slides)
    template_module_index = 2  # first module slide to clone from
    closing_index = n - 1
    module_count = n - 3  # cover + summary + closing

    print(f'Template: {n} slides ({module_count} module slides)')

    # ── 1. Update cover ───────────────────────────────────────────────────────
    update_cover(prs.slides[0], PACKAGE)
    print('  Updated cover slide')

    # ── 2. Clone the first module slide for each new module ───────────────────
    #       (we'll delete the original module slides afterward)
    num_modules = len(PACKAGE['modules'])
    new_module_indices = []

    for i in range(num_modules):
        clone_slide(prs, template_module_index)
        new_module_indices.append(len(prs.slides) - 1)
        print(f'  Cloned module template → slide {len(prs.slides)}')

    # ── 3. Delete original module slides (indices 2 to n-2, now shifted) ─────
    # After cloning, original module slides are still at indices 2..(n-2)
    # We must delete them from the END to avoid index shifting
    orig_module_indices = list(range(2, n - 1))  # e.g. [2,3,4,5,6,7,8]
    for idx in reversed(orig_module_indices):
        delete_slide(prs, idx)
        print(f'  Deleted original module slide at index {idx}')

    # ── 4. Move closing slide to end ─────────────────────────────────────────
    # After deletions: [0]=cover, [1]=summary, [2..7]=new modules, [8]=closing
    # closing is currently at index 2 (after deletes), we want it last
    # Actually: after deleting originals, order is: cover(0) summary(1) new_modules(2..7) closing(8)
    # Wait — we added new modules at the END, then deleted originals which were BEFORE them
    # Let's verify: original order: cover(0) summary(1) mod1(2)..mod7(8) closing(9)
    # After cloning 6 modules: ..mod7(8) closing(9) new1(10)..new6(15)
    # After deleting indices 2..8 (7 slides): cover(0) summary(1) closing(2) new1(3)..new6(8)
    # So closing is at index 2, new modules at 3-8
    # Move closing from index 2 to end (index 8)
    current_total = len(prs.slides)
    closing_current = 2
    move_slide(prs, closing_current, current_total - 1)
    print(f'  Moved closing slide to end (index {current_total - 1})')

    # ── 5. Populate new module slides ─────────────────────────────────────────
    # Now order: cover(0) summary(1) mod1(2)..mod6(7) closing(8)
    for i, module in enumerate(PACKAGE['modules']):
        slide_idx = 2 + i
        populate_module_slide(prs.slides[slide_idx], module, i)
        print(f'  Populated module {i+1}: {module["name"]}')

    # ── 6. Update summary slide ───────────────────────────────────────────────
    update_summary_slide(prs.slides[1], PACKAGE)
    print('  Updated summary slide')

    # ── 7. Update closing slide ───────────────────────────────────────────────
    update_closing(prs.slides[-1], PACKAGE)
    print('  Updated closing slide')

    # ── 7. Save ──────────────────────────────────────────────────────────────
    prs.save(output_path)
    print(f'\nSaved: {output_path}')
    print(f'Total slides: {len(prs.slides)} (cover + summary + {num_modules} modules + closing)')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else \
          r'C:\Users\rober\Downloads\2609 - Training AI Models with SAP AI Core & AI Launchpad.pptx'
    build(out)
