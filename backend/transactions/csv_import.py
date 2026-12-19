import csv
from io import StringIO

from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import Category
from .serializers import TransactionSerializer

REQUIRED = {"description", "amount", "transaction_type", "category", "transaction_date"}
OPTIONAL = {"payment_method", "notes"}


def read_rows(upload):
    try:
        stream = StringIO(upload.read().decode("utf-8-sig"), newline="")
        reader = csv.reader(stream, strict=True)
        header = [name.strip() for name in next(reader, [])]
        columns = set(header)
        if (len(columns) != len(header) or not REQUIRED <= columns
                or columns - REQUIRED - OPTIONAL):
            raise ValidationError({"file": "Use unique columns. Required: "
                                   + ", ".join(sorted(REQUIRED)) + ". Optional: notes, payment_method."})
        count = 0
        for row in reader:
            if not row:
                continue
            count += 1
            if count > 500:
                raise ValidationError({"file": "Maximum 500 data rows."})
            yield reader.line_num, dict(zip(header, row)) if len(row) == len(header) else None
        if not count:
            raise ValidationError({"file": "No data rows."})
    except (UnicodeDecodeError, csv.Error):
        raise ValidationError({"file": "Expected a valid UTF-8 CSV file."})


def import_transactions(upload, user):
    categories = {}
    for category in Category.objects.all():
        for label in (category.name, category.slug):
            categories[(category.kind, label.casefold())] = category.pk

    errors = []
    valid = []
    # Finish parsing before writing so a malformed file never leaves a partial import.
    for line, row in read_rows(upload):
        if row is None:
            errors.append({"row": line, "errors": {"file": ["Incorrect number of columns."]}})
            continue
        kind = row["transaction_type"].strip().lower()
        row["transaction_type"] = kind
        row["category"] = categories.get((kind, row["category"].strip().casefold()))
        method = row.pop("payment_method", "").strip().lower()
        if method:
            row["payment_method"] = method
        entry = TransactionSerializer(data=row)
        if entry.is_valid():
            valid.append(entry)
        else:
            issues = entry.errors
            if row["category"] is None:
                issues["category"] = ["Unknown category for this transaction type."]
            errors.append({"row": line, "errors": issues})

    with transaction.atomic():
        for entry in valid:
            entry.save(user=user)
    return {"imported": len(valid), "rejected": len(errors), "errors": errors}
