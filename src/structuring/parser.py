import re

class MedicalReportParser:

    def __init__(self):
        self.units_list = [
            "mg/dL", "g/dL", "U/L", "%", "mEq/L",
            "pg/mL", "nmol/L", "thou/mm3", "µIU/mL",
            "ng/mL", "µg/dL", "fL", "pg"
        ]

    def is_value(self, line):
        return re.match(r"^\d+(\.\d+)?$", line)

    def is_range(self, line):
        return bool(re.match(r"^\s*(<|>)?\s*\d+(\.\d+)?\s*-\s*\d+(\.\d+)?", line)) \
            or bool(re.match(r"^\s*(<|>)\s*\d+(\.\d+)?$", line))

    def is_unit(self, line):
        return line.strip() in self.units_list

    def clean_test_name(self, name):
        return re.sub(r"[^\w\s()]", "", name).strip()

    def is_valid_test_name(self, name):
        invalid_keywords = [
            "note", "page", "sample", "report", "status",
            "male", "female", "age", "name", "lab",
            "interpretation", "level", "reference",
            "range", "comments"
        ]

        name_lower = name.lower()

        if re.match(r"^[\d\s]+$", name):
            return False

        if any(word in name_lower for word in invalid_keywords):
            return False

        if len(name) < 3:
            return False

        return True

    def post_process(self, results):
        cleaned = []

        for item in results:
            test = item["test"]
            value = item["value"]

            # Skip unrealistic values
            if value <= 0:
                continue

            # Platelet sanity
            if "platelet" in test.lower() and value < 50:
                continue

            # CBC sanity checks
            if "pcv" in test.lower() and value < 20:
                continue

            if "mcv" in test.lower() and value < 50:
                continue

            if "mch" in test.lower() and value > 50:
                continue

            if "mchc" in test.lower() and value > 50:
                continue

            cleaned.append(item)

        return cleaned

    def parse(self, text):
        lines = [l.strip() for l in text.split("\n") if l.strip() != ""]
        results = []

        skip_blocks = ["note", "interpretation", "page", "sample report"]

        i = 0
        while i < len(lines):

            line = lines[i]

            # Skip unwanted sections
            if any(k in line.lower() for k in skip_blocks):
                i += 1
                continue

            # STEP 1: detect value
            if self.is_value(line):
                value = float(line)

                if value > 1000:  # sanity check
                    i += 1
                    continue

                # STEP 2: next line → test name
                if i + 1 < len(lines):
                    test_name = self.clean_test_name(lines[i + 1])

                    # reject invalid test names
                    if not self.is_valid_test_name(test_name):
                        i += 1
                        continue

                    if re.search(r"\d{2,}", test_name):
                        i += 1
                        continue

                    unit = None
                    range_val = None

                    # STEP 3: search next few lines
                    for j in range(i + 2, min(i + 8, len(lines))):
                        l = lines[j]

                        if any(k in l.lower() for k in skip_blocks):
                            continue

                        if unit is None and self.is_unit(l):
                            unit = l

                        if range_val is None and self.is_range(l):
                            range_val = l

                    # FINAL VALIDATION
                    if unit is None:
                        i += 1
                        continue

                    results.append({
                        "test": test_name,
                        "value": value,
                        "unit": unit,
                        "range": range_val
                    })

                    i += 3
                    continue

            i += 1

        return self.post_process(results)