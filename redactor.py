import re
from docx import Document
import spacy
from faker import Faker

# -------------------------------
# Load Models
# -------------------------------
nlp = spacy.load("en_core_web_sm")
fake = Faker()

# -------------------------------
# Dictionaries for consistent replacement
# -------------------------------
person_map = {}
company_map = {}
address_map = {}
email_map = {}
phone_map = {}
ip_map = {}
dob_map = {}
ssn_map = {}
card_map = {}

# -------------------------------
# Fake generators
# -------------------------------

def fake_person(name):
    if name not in person_map:
        person_map[name] = fake.name()
    return person_map[name]


def fake_company(name):
    if name not in company_map:
        company_map[name] = fake.company()
    return company_map[name]


def fake_address(addr):
    if addr not in address_map:
        address_map[addr] = fake.address().replace("\n", ", ")
    return address_map[addr]


def fake_email(email):
    if email not in email_map:
        email_map[email] = fake.email()
    return email_map[email]


def fake_phone(phone):
    if phone not in phone_map:
        phone_map[phone] = "+91 " + str(fake.random_number(digits=10, fix_len=True))
    return phone_map[phone]


def fake_ip(ip):
    if ip not in ip_map:
        ip_map[ip] = fake.ipv4()
    return ip_map[ip]


def fake_dob(dob):
    if dob not in dob_map:
        dob_map[dob] = str(fake.date())
    return dob_map[dob]


def fake_ssn(ssn):
    if ssn not in ssn_map:
        ssn_map[ssn] = fake.ssn()
    return ssn_map[ssn]


def fake_card(card):
    if card not in card_map:
        card_map[card] = fake.credit_card_number()
    return card_map[card]

# -------------------------------
# Regex Patterns
# -------------------------------

EMAIL_REGEX = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'

PHONE_REGEX = r'(\+91[\s\-]?\d{10}|\d{10})'

IP_REGEX = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'

DOB_REGEX = r'\b(?:\d{1,2}[/-]){2}\d{2,4}\b'

SSN_REGEX = r'\b\d{3}-\d{2}-\d{4}\b'

CARD_REGEX = r'\b(?:\d[ -]*?){13,16}\b'

# -------------------------------
# Redaction Function
# -------------------------------

def redact_text(text):

    # ---------- REGEX ----------
    print("Processing:", text[:80])

    for email in re.findall(EMAIL_REGEX, text):
        text = text.replace(email, fake_email(email))

    for phone in re.findall(PHONE_REGEX, text):
        text = text.replace(phone, fake_phone(phone))

    for ip in re.findall(IP_REGEX, text):
        text = text.replace(ip, fake_ip(ip))

    for dob in re.findall(DOB_REGEX, text):
        text = text.replace(dob, fake_dob(dob))

    for ssn in re.findall(SSN_REGEX, text):
        text = text.replace(ssn, fake_ssn(ssn))

    for card in re.findall(CARD_REGEX, text):
        text = text.replace(card, fake_card(card))

    # ---------- NER ----------

    doc = nlp(text)

    for ent in doc.ents:

        IGNORE_ORG = {
            "RED HERRING PROSPECTUS",
            "Prospectus",
            "Book Running Lead Managers",
            "Bid/Offer",
            "Offer",
            "Day",
        }
        if ent.label_ == "PERSON" and len(ent.text.split()) >= 2:
            text = text.replace(ent.text, fake_person(ent.text))


        elif ent.label_ == "ORG" and len(ent.text) > 4:
            if ent.text.strip() not in IGNORE_ORG:
                text = text.replace(ent.text, fake_company(ent.text))

        elif ent.label_ in ["GPE", "LOC", "FAC"]:
            text = text.replace(ent.text, fake_address(ent.text))

    return text

# -------------------------------
# Read DOCX
# -------------------------------

document = Document("Red Herring Prospectus.docx")


def process_paragraph(paragraph):

    if not paragraph.text.strip():
        return

    new_text = redact_text(paragraph.text)

    # keep first run
    if paragraph.runs:
        paragraph.runs[0].text = new_text

        # clear remaining runs
        for r in paragraph.runs[1:]:
            r.text = ""
    else:
        paragraph.add_run(new_text)


# paragraphs
for para in document.paragraphs:
    process_paragraph(para)


# tables
for table in document.tables:
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                process_paragraph(para)


for section in document.sections:

    for para in section.header.paragraphs:
        process_paragraph(para)

    for para in section.footer.paragraphs:
        process_paragraph(para)

document.save("redacted_output.docx")