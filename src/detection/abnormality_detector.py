import re

class AbnormalityDetector:

    def __init__(self):
        pass

    def parse_range(self, range_str):
        """Extract lower and upper bounds from range"""
        if not range_str:
            return None, None

        range_str = range_str.replace(" ", "")

        # Case: 10-20
        if "-" in range_str:
            parts = range_str.split("-")
            try:
                return float(parts[0]), float(parts[1])
            except:
                return None, None

        # Case: <50
        if range_str.startswith("<"):
            try:
                return None, float(range_str[1:])
            except:
                return None, None

        # Case: >40
        if range_str.startswith(">"):
            try:
                return float(range_str[1:]), None
            except:
                return None, None

        return None, None

    def detect(self, data):
        results = []

        for item in data:
            test = item["test"]
            value = item["value"]
            range_str = item["range"]

            # 🔧 FIX 1: Remove MPV error
            if "mean platelet volume" in test.lower() and value > 50:
                continue

            # 🔧 FIX 2: Ignore unreliable CBC tests
            cbc_skip = ["mchc", "rdw", "dlc", "absolute"]
            if any(x in test.lower() for x in cbc_skip):
                continue

            # 🔧 FIX 3: Remove ratio-based unreliable entries
            if "ratio" in test.lower():
                continue

            # Existing logic
            low, high = self.parse_range(range_str)

            status = "UNKNOWN"

            if low is not None and value < low:
                status = "LOW ❌"
            elif high is not None and value > high:
                status = "HIGH ❌"
            elif low is not None and high is not None:
                if low <= value <= high:
                    status = "NORMAL ✅"
            elif high is not None:
                if value <= high:
                    status = "NORMAL ✅"
            elif low is not None:
                if value >= low:
                    status = "NORMAL ✅"

            results.append({
                "test": test,
                "value": value,
                "range": range_str,
                "status": status
            })

        return results