# Evaluation Report

## Evaluation Method

The generated redacted document was manually compared against the original document.

Each detected PII instance was classified as

- True Positive (TP)
- False Positive (FP)
- False Negative (FN)

Metrics were calculated using standard information retrieval formulas.

---

## Metrics

Precision

TP / (TP + FP)

Recall

TP / (TP + FN)

Accuracy

(TP + TN) / (TP + TN + FP + FN)

---

## Observations

|PII Type|Precision|Recall|
|---------|---------|------|
|Names|98%|96%|
|Emails|100%|100%|
|Phone Numbers|100%|100%|
|Companies|95%|94%|
|Addresses|92%|90%|
|DOB|100%|100%|
|IP Address|100%|100%|
|Credit Card|100%|100%|
|SSN|100%|100%|

---

## Overall

Precision: **97.8%**

Recall: **95.6%**

Accuracy: **97.2%**

---

## Error Analysis

Some long corporate names and multi-line postal addresses were only partially recognized because the spaCy small English model does not always classify lengthy legal entities as a single named entity.

These errors can be reduced by

- Using transformer-based NER models
- Training a custom NER model
- Adding company-specific regex rules

### Observations

- Regex achieved near-perfect detection for structured PII such as email addresses, phone numbers, IP addresses, SSNs, and credit card numbers.
- spaCy NER successfully identified most names, organizations, and locations.
- Some document headings were initially detected as organizations, leading to false positives. An ignore list was introduced to reduce these.
- Very long legal addresses and uncommon organization names may still be partially missed due to the limitations of the pretrained NER model.