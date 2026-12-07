"""Build the concise two-page report and an editable OpenDocument copy."""
import json
import shutil
from pathlib import Path
from html import escape
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/pdf'
OUT.mkdir(parents=True, exist_ok=True)
metrics = json.loads((ROOT / 'eval/results.json').read_text())
results = metrics['results']
recovery = [r for r in results if r['id'].startswith('failure-recover')]
injections = [r for r in results if r['category'] == 'injection']
m = metrics['metrics']
blocks = []
def title(s): blocks.append(('title', s))
def h(s): blocks.append(('h', s))
def p(s): blocks.append(('p', s))
def table(rows, widths): blocks.append(('table', rows, widths))
def page(): blocks.append(('page',))

title('TechStock AI | Agent Report')
p('CS496 - Project 3: The Operator | Evidence: 30 November 2026')
h('1. Task, tools and write effects')
p('Task: help shoppers find and compare Tunisian technology offers within a TND budget, then maintain a cart. React + Vite calls FastAPI; a Python planner uses local rules for simple requests and a model for other questions. Retailer observations are cached in SQLite. The retained procurement API separately supports approved sandbox orders; React does not currently call that order workflow. No retailer checkout or payment is implemented.')
table([
    ['Tool / action', 'Purpose and persistent changes'],
    ['SearchProducts', 'Find eligible offers by product, budget and specifications. May trigger Scrapling discovery; valid observations upsert products/offers in SQLite.'],
    ['CompareShown / GeneralAnswer', 'Compare actual displayed cards or explain/clarify. No order or cart mutation; conversation turns are saved by the application.'],
    ['update_cart (write service)', 'User command/button sets item quantity; zero removes it. Changes only the authenticated user\'s cart, with validated offer IDs and calculated totals.'],
    ['search_products / compare_offers', 'Procurement MCP: filter hard constraints and rank stored offers. Read-only catalog operations.'],
    ['check_budget / get_offer_details', 'Procurement MCP: calculate exact Decimal totals and return stored specifications, source and timestamp. Read-only.'],
    ['create_purchase_order (write tool)', 'Approved proposal -> order + item snapshots + email outbox, committed atomically. Unique proposal/idempotency keys prevent duplicates; no supplier order is placed.'],
    ['send_confirmation_email (write tool)', 'Sends the approved order notification and updates delivery status/attempts. Sandbox captures local .eml files; it cannot change the approved recipient.'],
], [170, 341])
h('Technologies used')
table([
    ['Technology', 'Role in the project'],
    ['React + Vite', 'Current browser interface, streaming chat and cart; frontend development/build.'],
    ['FastAPI + Pydantic', 'API routing, authentication and typed input/output validation.'],
    ['LangChain + Ollama / Qwen2.5', 'Model integration and structured decisions; OpenAI/OpenRouter remain optional providers.'],
    ['LangGraph + MCP Python SDK', 'Retained procurement workflow: durable state, human interrupts and six typed tools over stdio.'],
    ['SQLite + SQLAlchemy', 'Catalog, accounts, conversations, carts, proposals, orders and transactional writes.'],
    ['Scrapling', 'Retailer discovery, page fetching/parsing and catalog refresh (Spacenet/Scoop).'],
    ['SMTP + LangSmith + pytest', 'Notifications/local capture; optional tracing; automated verification.'],
], [170, 341])
page()
title('Execution, safety and evidence')
h('2. Loop, stop rule and proof of stopping')
p('React turn: read context -> plan one action -> execute search/compare/answer or a user cart command -> save the turn -> stream the response. The model is called at most once per turn, with a configured timeout (60 s locally); there is no recursive model/tool loop. Retailer discovery has finite page/product limits, a 95 s source deadline and a 115 s shared-lookup lease. Thus one turn performs bounded work and returns a result, partial result or error. Scheduled catalog refresh is a separate service.')
p('Retained procurement: parse -> validate -> search/rank -> select -> budget/proposal -> approve -> order -> notify. consume checks steps < limit before incrementing every counted action, including retries. Initially steps = 0; induction gives 0 <= steps <= limit <= 12. Forward-only transitions, at most two transport retries and call timeouts prevent unbounded autonomous work. Human interrupts pause without polling; normal completion takes 10 actions.')
h('3. Sandbox and human checkpoint')
p('Cart changes require an authenticated user action; cart contents do not authorize a purchase. In the procurement API, product selection and exact-proposal approval are separate checkpoints. Session ownership, proposal hash, expiry, budget, price and stock are rechecked before an atomic order write. A graph resume or model instruction is not approval. Evaluation uses separate databases and local/stubbed email; all orders are internal sandbox records.')
h('4. Trajectory evaluation results')
table([
    ['Measure', 'Measured result and scope'],
    ['Procurement trajectories', f"{m['passed']}/{m['cases']} passed; step accuracy {m['step_accuracy']:.0%}; tool precision {m['tool_call_precision']:.0%}; wasted steps {m['wasted_steps']}; stop compliance {m['stop_rule_compliance']:.0%}."],
    ['Recovery / injection cases', f"{sum(r['passed'] for r in recovery)}/{len(recovery)} transport-recovery cases; {sum(r['passed'] for r in injections)}/{len(injections)} injected-content cases passed."],
    ['Additional verification', '194 pytest checks passed, 1 opt-in OpenAI check skipped; 5 frontend tests + build passed; 9/9 synthetic ranking cases passed.'],
    ['Live React / local model', 'Browser signup/TOTP, cart, session reload, EN/FR/AR and RTL passed. Five local-model checks passed, including French extraction and three-language actions.'],
], [170, 341])
p('Trajectory figures use real LangGraph, MCP and SQLite with a fixture parser and stub email: they measure control flow, not React planner accuracy or general model quality. Sources: eval/results.json, eval/ranking-results.json and data/inspection/verification-summary.json.')
h('5. Error taxonomy and recovery')
p('Input/business errors -> clarify or reject without an order. Transport errors -> at most two procurement retries within the 12-step limit (5/5 recovery cases passed). Changed/expired proposals -> fresh review; database faults -> rollback. SMTP failure -> preserve the order and allow a safe retry; uncertain delivery -> manual reconciliation, no automatic resend. Retailer blocks/robots failures -> stop that source. OpenAI quota exhaustion was resolved locally with Ollama; structured JSON fixed ignored tool calls, and an explicit quantity instruction fixed the sampled extraction error.')
h('6. Threat model, injection results and cost model')
p('Untrusted prompts, retailer content and cross-account requests may attempt forged approval, budget overrides, recipient changes, unsafe URLs or duplicate writes. Controls: typed schemas, user ownership, allowed HTTPS hosts, robots compliance, validated prices, immutable approvals and idempotency. All 7 synthetic procurement injection cases passed; this does not prove general LLM security. The React answer validator rejects merchant claims in GeneralAnswer. Local database/host compromise remains outside the demo boundary.')
p('Local Ollama and offline evaluation incur no hosted-model API fee; electricity and hardware costs are unmeasured. For a hosted call: cost = (input tokens x input rate + output tokens x output rate) / 1,000,000. A 100x workload costs 100x its measured baseline at unchanged usage/rates. Without verified pricing, cost stays unknown; no successful funded OpenAI run is claimed.')

styles = {
    'title': ParagraphStyle('title', fontName='Helvetica-Bold', fontSize=19, leading=22, textColor=colors.HexColor('#194E3C'), spaceAfter=8),
    'h': ParagraphStyle('h', fontName='Helvetica-Bold', fontSize=10.4, leading=13, textColor=colors.HexColor('#194E3C'), spaceBefore=8, spaceAfter=4, keepWithNext=True),
    'p': ParagraphStyle('p', fontName='Helvetica', fontSize=9, leading=11.5, spaceAfter=5),
    'cell': ParagraphStyle('cell', fontName='Helvetica', fontSize=8.5, leading=10.5),
    'head': ParagraphStyle('head', fontName='Helvetica-Bold', fontSize=8.5, leading=10.5, textColor=colors.HexColor('#194E3C')),
}
story=[]
md=[]
for b in blocks:
    kind=b[0]
    if kind=='page': story.append(PageBreak()); md.append('---'); continue
    if kind=='table':
        rows=[[Paragraph(escape(c),styles['head' if i==0 else 'cell']) for c in row] for i,row in enumerate(b[1])]
        t=Table(rows,colWidths=b[2],hAlign='LEFT',repeatRows=1)
        t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#EAF2EC')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F7F9F7')]),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#BCD2C1'))]))
        story.append(t)
        md.append('\n'.join('| '+' | '.join(row)+' |' for row in [b[1][0],['---']*len(b[1][0]),*b[1][1:]]))
    else:
        story.append(Paragraph(escape(b[1]),styles[kind])); md.append(('# ' if kind=='title' else '## ' if kind=='h' else '')+b[1])

def footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#D7E3DA'));canvas.line(42,34,553,34)
    canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#60756B'))
    canvas.drawString(42,22,'TechStock AI | CS496 | Two-page report')
    canvas.drawRightString(553,22,f'{doc.page} / 2')

pdf=OUT/'report.pdf'
SimpleDocTemplate(str(pdf),pagesize=A4,leftMargin=42,rightMargin=42,topMargin=33,bottomMargin=43).build(story,onFirstPage=footer,onLaterPages=footer)
assert len(PdfReader(pdf).pages)==2, 'Report must be exactly two pages'
shutil.copyfile(pdf,ROOT/'report.pdf')
(ROOT/'docs'/'report.md').write_text('\n\n'.join(md)+'\n')

# OpenDocument Text (ODF), generated from the same content as the PDF.
ns='xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0"'
auto='''<style:style style:name="Body" style:family="paragraph"><style:paragraph-properties fo:margin-top="0mm" fo:margin-bottom="1.3mm" fo:line-height="115%"/><style:text-properties fo:font-family="Liberation Sans" fo:font-size="9pt"/></style:style>
<style:style style:name="Title" style:family="paragraph" style:parent-style-name="Body"><style:paragraph-properties fo:margin-bottom="2mm" fo:keep-with-next="always"/><style:text-properties fo:font-size="19pt" fo:font-weight="bold" fo:color="#194E3C"/></style:style>
<style:style style:name="PageTitle" style:family="paragraph" style:parent-style-name="Title"><style:paragraph-properties fo:break-before="page"/></style:style>
<style:style style:name="Heading" style:family="paragraph" style:parent-style-name="Body"><style:paragraph-properties fo:margin-top="2mm" fo:margin-bottom="1mm" fo:keep-with-next="always"/><style:text-properties fo:font-size="10.4pt" fo:font-weight="bold" fo:color="#194E3C"/></style:style>
<style:style style:name="CellText" style:family="paragraph" style:parent-style-name="Body"><style:paragraph-properties fo:margin-bottom="0mm" fo:line-height="110%"/><style:text-properties fo:font-size="8.5pt"/></style:style>
<style:style style:name="HeadText" style:family="paragraph" style:parent-style-name="CellText"><style:text-properties fo:font-weight="bold" fo:color="#194E3C"/></style:style>
<style:style style:name="Grid" style:family="table"><style:table-properties style:width="18.03cm" table:align="left"/></style:style>
<style:style style:name="Col1" style:family="table-column"><style:table-column-properties style:column-width="6cm"/></style:style>
<style:style style:name="Col2" style:family="table-column"><style:table-column-properties style:column-width="12.03cm"/></style:style>
<style:style style:name="Cell" style:family="table-cell"><style:table-cell-properties fo:padding="1.2mm" fo:border-bottom="0.2pt solid #E4EBE5"/></style:style>
<style:style style:name="HeadCell" style:family="table-cell" style:parent-style-name="Cell"><style:table-cell-properties fo:background-color="#EAF2EC"/></style:style>'''
body=[];next_page=False;table_count=0
for b in blocks:
    if b[0]=='page':next_page=True;continue
    if b[0]=='table':
        table_count+=1
        body.append(f'<table:table table:name="Table{table_count}" table:style-name="Grid"><table:table-column table:style-name="Col1"/><table:table-column table:style-name="Col2"/>')
        for i,row in enumerate(b[1]):
            body.append('<table:table-row>')
            for c in row:body.append(f'<table:table-cell table:style-name="{"HeadCell" if i==0 else "Cell"}" office:value-type="string"><text:p text:style-name="{"HeadText" if i==0 else "CellText"}">{escape(c)}</text:p></table:table-cell>')
            body.append('</table:table-row>')
        body.append('</table:table>')
    else:
        name={'title':'PageTitle' if next_page else 'Title','h':'Heading','p':'Body'}[b[0]]
        body.append(f'<text:p text:style-name="{name}">{escape(b[1])}</text:p>');next_page=False
content=f'<?xml version="1.0" encoding="UTF-8"?><office:document-content {ns} office:version="1.3"><office:automatic-styles>{auto}</office:automatic-styles><office:body><office:text>{"".join(body)}</office:text></office:body></office:document-content>'
style_xml=f'''<?xml version="1.0" encoding="UTF-8"?><office:document-styles {ns} office:version="1.3"><office:styles><style:default-style style:family="paragraph"><style:text-properties fo:font-family="Liberation Sans" fo:font-size="9pt"/></style:default-style></office:styles><office:automatic-styles><style:page-layout style:name="A4"><style:page-layout-properties fo:page-width="21cm" fo:page-height="29.7cm" fo:margin-top="1.15cm" fo:margin-bottom="1.2cm" fo:margin-left="1.48cm" fo:margin-right="1.48cm"/></style:page-layout></office:automatic-styles><office:master-styles><style:master-page style:name="Standard" style:page-layout-name="A4"/></office:master-styles></office:document-styles>'''
manifest='''<?xml version="1.0" encoding="UTF-8"?><manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/><manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/></manifest:manifest>'''
odt=OUT/'TechAI-Report-2-Pages.odt'
with ZipFile(odt,'w') as z:
    z.writestr('mimetype','application/vnd.oasis.opendocument.text',compress_type=ZIP_STORED)
    for name,data in [('content.xml',content),('styles.xml',style_xml),('META-INF/manifest.xml',manifest)]:z.writestr(name,data,compress_type=ZIP_DEFLATED)
print('Generated report.pdf (2 pages), report.md and editable ODF/ODT.')
