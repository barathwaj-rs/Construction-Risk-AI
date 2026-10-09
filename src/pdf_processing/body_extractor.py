"""
body_extractor.py

Detects the contract type and extracts the contract body.
"""

from __future__ import annotations

from src.clause_processing.models import ContractType
from src.pdf_processing.models import PDFInfo

from src.pdf_processing.extractors.fidic import FIDICExtractor
from src.pdf_processing.extractors.nec import NECExtractor
from src.pdf_processing.extractors.world_bank import WorldBankExtractor
from src.pdf_processing.extractors.sec_epc import SECExtractor


class ContractBodyExtractor:

    def __init__(self):

        self.extractors = {
            ContractType.FIDIC: FIDICExtractor(),
            ContractType.NEC: NECExtractor(),
            ContractType.WORLD_BANK: WorldBankExtractor(),
            ContractType.SEC_EPC: SECExtractor(),
        }

    # --------------------------------------------------------
    # PUBLIC API
    # --------------------------------------------------------

    def extract(self, pdf_info: PDFInfo) -> PDFInfo:
        """
        Detect the contract type and extract the contract body.
        """

        contract_type = self._detect_contract(pdf_info)

        pdf_info.contract_type = contract_type

        extractor = self.extractors.get(contract_type)

        if extractor is None:
            print("Unknown contract type. Skipping body extraction.")
            return pdf_info

        body_pages = extractor.extract_body(pdf_info.pages)

        if not body_pages:
            print("Contract body could not be located.")
            return pdf_info

        pdf_info.body_start_page = body_pages[0].page_number
        pdf_info.body_end_page = body_pages[-1].page_number

        pdf_info.pages = body_pages
        pdf_info.total_pages = len(body_pages)

        return pdf_info

    # --------------------------------------------------------
    # CONTRACT DETECTION
    # --------------------------------------------------------

    def _detect_contract(self, pdf_info: PDFInfo) -> ContractType:
        """
        Detect contract family from the first few cleaned pages.
        """

        text = "\n".join(
            page.cleaned_text
            for page in pdf_info.pages[:10]
        ).upper()

        # ---------- FIDIC ----------
        if "FIDIC" in text:
            return ContractType.FIDIC

        # ---------- NEC ----------
        if (
            "NEC4" in text
            or "ENGINEERING AND CONSTRUCTION CONTRACT" in text
        ):
            return ContractType.NEC

        # ---------- WORLD BANK ----------
        if (
            "WORLD BANK" in text
            or "STANDARD PROCUREMENT DOCUMENT" in text
        ):
            return ContractType.WORLD_BANK

        # ---------- SEC EPC ----------
        if (
            "SAUDI ELECTRICITY" in text
            or "TURNKEY PROJECTS" in text
            or "ENGINEERING PROCUREMENT CONSTRUCTION" in text
        ):
            return ContractType.SEC_EPC

        return ContractType.UNKNOWN