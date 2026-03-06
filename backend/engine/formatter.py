import re

class RuleEngine:
    def __init__(self, rules: dict):
        self.rules = rules
        self.change_log = []

    def run(self, paragraphs: list) -> list:
        formatted = []
        for para in paragraphs:
            result = self.format_paragraph(para)
            formatted.append(result)
        return formatted

    def format_paragraph(self, para: dict) -> dict:
        ptype = para.get("detected_type", "body")
        result = para.copy()

        if ptype == "title":
            result = self.format_title(result)
        elif ptype in ["heading_1", "heading_2", "heading_3", "heading_unknown"]:
            level = self.get_heading_level(ptype)
            result = self.format_heading(result, level)
        elif ptype == "abstract_label":
            result = self.format_abstract_label(result)
        elif ptype == "abstract_body":
            result = self.format_abstract_body(result)
        elif ptype == "keywords":
            result = self.format_keywords(result)
        elif ptype == "references_label":
            result = self.format_references_label(result)
        elif ptype == "reference_entry":
            result = self.format_reference_entry(result)
        elif ptype in ["body", "body_with_citation"]:
            result = self.format_body(result)

        return result

    def format_title(self, para: dict) -> dict:
        rules = self.rules.get("title_page", {})
        original = para["text"]
        para["bold"] = rules.get("title_bold", True)
        para["centered"] = rules.get("title_centered", True)
        self.log_change(original, "title", "Formatted as title page per style guide")
        return para

    def format_heading(self, para: dict, level: int) -> dict:
        headings = self.rules.get("headings", {})
        rule = headings.get(f"level{level}", headings.get("level1", {}))
        original = para["text"]

        # Apply case
        para["text"] = self.apply_case(para["text"], rule.get("case", "title"))
        para["bold"] = rule.get("bold", False)
        para["italic"] = rule.get("italic", False)
        para["centered"] = rule.get("centered", False)
        para["indent"] = rule.get("indent", False)

        if para["text"] != original or para["bold"]:
            self.log_change(
                original,
                para["text"],
                f"Heading Level {level} formatted per {self.rules['name']} rules"
            )
        return para

    def format_abstract_label(self, para: dict) -> dict:
        rules = self.rules.get("abstract", {})
        original = para["text"]
        para["text"] = rules.get("label", "Abstract")
        para["bold"] = rules.get("label_bold", True)
        para["centered"] = rules.get("label_centered", True)
        self.log_change(original, para["text"], "Abstract label formatted")
        return para

    def format_abstract_body(self, para: dict) -> dict:
        rules = self.rules.get("abstract", {})
        para["indent"] = not rules.get("no_indent", True)
        para["bold"] = False
        para["italic"] = False
        # Check word count
        word_count = len(para["text"].split())
        max_words = rules.get("max_words", 250)
        if word_count > max_words:
            self.log_change(
                para["text"][:50],
                para["text"][:50],
                f"WARNING: Abstract is {word_count} words, limit is {max_words}"
            )
        return para

    def format_keywords(self, para: dict) -> dict:
        rules = self.rules.get("abstract", {})
        prefix = rules.get("keywords_prefix", "Keywords:")
        text = para["text"]
        # Normalize prefix
        for kw in ["Keywords:", "keywords:", "Key words:", "INDEX TERMS:"]:
            text = text.replace(kw, prefix)
        para["text"] = text
        para["italic"] = True
        self.log_change(para["text"], text, f"Keywords prefix normalized to '{prefix}'")
        return para

    def format_references_label(self, para: dict) -> dict:
        rules = self.rules.get("references", {})
        original = para["text"]
        para["text"] = rules.get("label", "References")
        para["bold"] = rules.get("label_bold", True)
        para["centered"] = rules.get("label_centered", True)
        self.log_change(original, para["text"], "References label formatted")
        return para

    def format_reference_entry(self, para: dict) -> dict:
        rules = self.rules.get("references", {})
        para["hanging_indent"] = rules.get("hanging_indent", True)
        para["bold"] = False
        para["italic"] = False
        return para

    def format_body(self, para: dict) -> dict:
        para["bold"] = False
        para["italic"] = False
        para["centered"] = False
        para["indent"] = True
        return para

    def get_heading_level(self, ptype: str) -> int:
        mapping = {
            "heading_1": 1,
            "heading_2": 2,
            "heading_3": 3,
            "heading_unknown": 1
        }
        return mapping.get(ptype, 1)

    def apply_case(self, text: str, case_type: str) -> str:
        if case_type == "title":
            # Title case but skip small words
            small_words = {"a","an","the","and","but","or","for","nor",
                          "on","at","to","by","in","of","up","as","is"}
            words = text.split()
            result = []
            for i, word in enumerate(words):
                if i == 0 or word.lower() not in small_words:
                    result.append(word.capitalize())
                else:
                    result.append(word.lower())
            return " ".join(result)
        elif case_type == "upper":
            return text.upper()
        elif case_type == "lower":
            return text.lower()
        return text

    def log_change(self, original: str, new: str, reason: str):
        self.change_log.append({
            "original": original[:80] if original else "",
            "formatted": new[:80] if new else "",
            "reason": reason
        })