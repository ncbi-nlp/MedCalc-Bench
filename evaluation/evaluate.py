import re
import os
import argparse
from datetime import datetime
from decimal import Decimal, InvalidOperation


categories = ['lab test', 'physical', 'date', 'dosage', 'risk', 'severity', 'diagnosis']


def _parse_decimal(value):
    """Parse a finite numeric value safely without calling eval()."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        parsed = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    if not parsed.is_finite():
        return None
    return parsed


def check_correctness(answer: str, ground_truth, calid, upper_limit, lower_limit):

    calid = int(calid)

    if calid in [13, 68]:
        # Output Type: date

        if datetime.strptime(answer, "%m/%d/%Y").strftime("%-m/%-d/%Y") == datetime.strptime(ground_truth, "%m/%d/%Y").strftime("%-m/%-d/%Y"):
            correctness = 1
        else:
            correctness = 0
    elif calid in [69]:
        # Output Type: integer (A, B)
        gt_match = re.search(r"\(?[\"\']?(\d+)\s*(weeks?)?[\"\']?,?\s*[\"\']?(\d+)\s*(days?)?[\"\']?\s*\)?", str(ground_truth))
        ans_match = re.search(r"\(?[\"\']?(\d+)\s*(weeks?)?[\"\']?,?\s*[\"\']?(\d+)\s*(days?)?[\"\']?\s*\)?", str(answer))
        if gt_match and ans_match:
            gt_tuple = (int(gt_match.group(1)), int(gt_match.group(3)))
            ans_tuple = (int(ans_match.group(1)), int(ans_match.group(3)))
            correctness = 1 if ans_tuple == gt_tuple else 0
        else:
            correctness = 0
    elif calid in [4, 15, 16, 17, 18, 20, 21, 25, 27, 28, 29, 32, 33, 36, 43, 45, 48, 51, 69]:
        # Output Type: integer A
        parsed_answer = _parse_decimal(answer)
        parsed_gt = _parse_decimal(ground_truth)
        if parsed_answer is not None and parsed_gt is not None and round(parsed_answer) == parsed_gt:
            correctness = 1
        else:
            correctness = 0
    elif calid in [2,  3,  5,  6,  7,  8,  9, 10, 11, 19, 22, 23, 24, 26, 30, 31, 38, 39, 40, 44, 46, 49, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67]:
        # Output Type: decimal
        parsed_answer = _parse_decimal(answer)
        parsed_lower = _parse_decimal(lower_limit)
        parsed_upper = _parse_decimal(upper_limit)
        if (
            parsed_answer is not None
            and parsed_lower is not None
            and parsed_upper is not None
            and parsed_lower <= parsed_answer <= parsed_upper
        ):
            correctness = 1
        else:
            correctness = 0
    else:
        raise ValueError(f"Unknown calculator ID: {calid}")
    return correctness
