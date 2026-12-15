import csv
import re
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

# P2P Platform & ERP Validation Rules (Modeled on Coupa + BILL/NetSuite)
MAX_INV_LEN = 40
UOM_PRECISION = {"EA": 0, "BOX": 0, "UNIT": 0, "HR": 2, "KG": 2, "LB": 2}
CLOSED_PERIOD_CUTOFF = date(2026, 10, 31)  # Locked prior fiscal month
FORBIDDEN_CHARS = re.compile(r"[<>]")
PRIOR_POSTED_INVOICES = {("SUP-104", "INV-2026-0988")}
DUPLICATE_VENDORS = {"SUP-999-DUP"}  # Known BDC_4000 collision risk
REQUIRED_COLUMNS = {
    "Invoice Number",
    "Supplier Number",
    "Line Num",
    "Header Currency",
    "Line Currency",
    "UOM",
    "Quantity",
    "Invoice Date",
}

def count_decimals(val_str: str) -> int:
    exp = Decimal(val_str.strip()).normalize().as_tuple().exponent
    return max(0, -exp) if isinstance(exp, int) else 0


def validate_csv(filepath: str) -> None:
    seen_in_batch: dict[tuple[str, str], set[str]] = {}
    passed = 0
    failed = 0
    
    with open(filepath, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError(f"CSV file '{filepath}' is empty or missing a header row.")

        missing = REQUIRED_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError(
                f"Missing required CSV columns: {', '.join(sorted(missing))}"
            )

        for row_num, row in enumerate(reader, start=1):
            errors: list[str] = []
            missing = [f for f in REQUIRED_COLUMNS if not (row.get(f) or "").strip()]
            if missing:
                errors.append(f"MISSING_REQUIRED: {', '.join(missing)}")
            inv_num = row["Invoice Number"].strip()
            sup_num = row["Supplier Number"].strip()
            line_num = row["Line Num"].strip()
            hdr_ccy = row["Header Currency"].strip().upper()
            line_ccy = row["Line Currency"].strip().upper()
            uom = row["UOM"].strip().upper()
            qty_str = row["Quantity"].strip()

            # 1. Coupa 40-char invoice number cap
            if len(inv_num) > MAX_INV_LEN:
                errors.append(f"INV_LEN_40: {len(inv_num)} chars (max 40)")

            # 2. Duplicate check (prior ERP ledger OR same batch line)
            if sup_num and inv_num and line_num:
                key = (sup_num, inv_num)
                if key in PRIOR_POSTED_INVOICES:
                    errors.append("DUP_LEDGER: Already posted for supplier (cXML 417)")
                elif key in seen_in_batch and line_num in seen_in_batch[key]:
                    errors.append("DUP_BATCH: Duplicate supplier + invoice + line")
                seen_in_batch.setdefault(key, set()).add(line_num)

            # 3. UOM decimal precision check
            if uom not in UOM_PRECISION:
                errors.append(f"UOM_UNKNOWN: '{uom}' not configured")
            else:
                try:
                    if count_decimals(qty_str) > UOM_PRECISION[uom]:
                        errors.append(
                            f"UOM_PRECISION: '{qty_str}' exceeds {uom} "
                            f"({UOM_PRECISION[uom]})"
                        )
                except InvalidOperation:
                    errors.append(f"QTY_INVALID: Non-numeric '{qty_str}'")

            # 4. Header-to-line currency match
            if hdr_ccy != line_ccy:
                errors.append(f"CCY_MISMATCH: Line '{line_ccy}' != Header '{hdr_ccy}'")

            # 5. Prohibited < or > characters
            bad = [k for k, v in row.items() if FORBIDDEN_CHARS.search(v or "")]
            if bad:
                errors.append(f"BAD_CHARS: Forbidden '<'/'>' in {', '.join(bad)}")

            # 6. Closed fiscal period check
            try:
                inv_dt = datetime.strptime(
                    row["Invoice Date"].strip(), "%Y-%m-%d"
                ).date()
                if inv_dt <= CLOSED_PERIOD_CUTOFF:
                    errors.append(
                        f"CLOSED_PERIOD: {inv_dt} <= locked cutoff "
                        f"{CLOSED_PERIOD_CUTOFF}"
                    )
            except ValueError:
                errors.append(f"DATE_INVALID: '{row['Invoice Date']}'")

            # 7. Duplicate vendor master check (BDC_4000)
            if sup_num in DUPLICATE_VENDORS:
                errors.append(f"VENDOR_DUP_BDC4000: Duplicate ERP vendor '{sup_num}'")

            status = "PASS" if not errors else "FAIL"
            passed += status == "PASS"
            failed += status == "FAIL"
            print(
                f"Row {row_num:02d} | {status} | {inv_num[:22]:<22} | "
                f"{'; '.join(errors) or 'Ready for upload'}"
            )

    print(f"\nSUMMARY: {passed} PASS / {failed} FAIL out of {passed + failed} rows.")


if __name__ == "__main__":
    validate_csv(sys.argv[1] if len(sys.argv) > 1 else "sample_invoices_15rows.csv")
