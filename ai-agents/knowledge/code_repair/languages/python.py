
import ast
import re

from knowledge.code_repair.languages.base import BaseCodeRepairHandler
from knowledge.code_repair.models import CodeRepairResult, RepairStatus


class PythonRepairHandler(BaseCodeRepairHandler):
    @property
    def language(self) -> str:
        return "python"

    def validate(self, code: str) -> bool:
        try:
            ast.parse(code)
            return True
        except (SyntaxError, ValueError):
            return False

    def repair(self, code: str) -> CodeRepairResult:
        original = code

        if self.validate(code):
            return CodeRepairResult(
                original_code=original,
                repaired_code=original,
                language=self.language,
                status=RepairStatus.UNCHANGED,
                is_valid=True,
            )

        
        lines = self._normalize_lines(code)
        lines = self._join_broken_assignments(lines)

        if (
            self._has_ambiguous_indentation(lines)
            or self._has_ambiguous_top_level_statements(lines)
        ):
            return CodeRepairResult(
                original_code=original,
                repaired_code=original,
                language=self.language,
                status=RepairStatus.FAILED,
                is_valid=False,
                warnings=[
                    "Python code contains ambiguous indentation or scope. "
                    "Original code was preserved."
                ],
            )

        
        candidate = "\n".join(lines)

        if self.validate(candidate):
            repaired = candidate
        else:
            repaired = self._repair_simple_indentation(lines)



        if not self.validate(repaired):
            return CodeRepairResult(
                original_code=original,
                repaired_code=original,
                language=self.language,
                status=RepairStatus.FAILED,
                is_valid=False,
                warnings=[
                    "Unable to repair Python code safely. "
                    "Original code was preserved."
                ],
            )

        return CodeRepairResult(
            original_code=original,
            repaired_code=repaired,
            language=self.language,
            status=RepairStatus.REPAIRED,
            is_valid=True,
            warnings=[
                "Indentation was inferred from Python syntax. "
                "Review the repaired code before execution."
            ],
        )


    def _normalize_lines(self, code: str) -> list[str]:
        """
        Normalize line endings and trailing whitespace
        without destroying existing indentation.
        """
        normalized = code.replace("\r\n", "\n").replace("\r", "\n")

        return [
            line.rstrip()
            for line in normalized.split("\n")
            if line.strip()
        ]


    def _join_broken_assignments(
        self,
        lines: list[str],
    ) -> list[str]:
        result: list[str] = []

        for line in lines:
            stripped = line.lstrip()

            if (
                result
                and re.match(r"^=(?!=)", stripped)
                and re.match(
                    r"^[a-zA-Z_][\w.]*$",
                    result[-1].strip(),
                )
            ):
                # Preserve indentation from the previous line.
                result[-1] = (
                    result[-1].rstrip()
                    + " "
                    + stripped
                )
            else:
                result.append(line)

        return result

    def _repair_simple_indentation(
        self,
        lines: list[str],
    ) -> str:
        result: list[str] = []
        indent_level = 0

        for line in lines:
            if line.startswith(("class ", "def ", "async def ")):
                if line.startswith("class "):
                    indent_level = 0

                result.append(
                    ("    " * indent_level) + line
                )
                indent_level += 1
            else:
                result.append(
                    ("    " * indent_level) + line
                )

        return "\n".join(result)


    def _has_ambiguous_indentation(
        self,
        lines: list[str],
    ) -> bool:
        """
        Detect multiple function declarations when
        indentation information has been lost.

        This is conservative: it may reject some
        repairable snippets rather than guessing.
        """
        function_count = sum(
            1
            for line in lines
            if line.startswith(("def ", "async def "))
        )

        return function_count > 1


    def _has_ambiguous_top_level_statements(
        self,
        lines: list[str],
    ) -> bool:
        """
        Detect statements that may belong outside
        a class or function after indentation is lost.

        We cannot reliably determine their original
        scope from flattened code alone.
        """
        has_declaration = any(
            line.startswith(("class ", "def ", "async def "))
            for line in lines
        )

        if not has_declaration:
            return False

        return any(
            re.match(
                r"^[A-Za-z_]\w*\s*=\s*[A-Za-z_]\w*\s*\(",
                line,
            )
            for line in lines
        )
