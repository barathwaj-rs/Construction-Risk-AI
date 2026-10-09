import re
from pathlib import Path

import pandas as pd


class DatasetCleaner:

    def __init__(self):

        self.min_content_length = 40

        self.cross_reference_pattern = re.compile(
            r'^\[.*\]$'
        )

        self.invalid_clause_pattern = re.compile(
            r'^[A-Za-z]+$'
        )

        self.valid_clause_pattern = re.compile(
            r'^\d+(\.\d+)*$'
        )

    # ---------------------------------------------------------

    def load(self, csv_path):

        df = pd.read_csv(
            csv_path,
            encoding="utf-8-sig"
        )

        return df

    # ---------------------------------------------------------

    def remove_empty_rows(self, df):

        df = df.dropna(
            subset=["content"]
        )

        df = df[
            df["content"].str.strip() != ""
        ]

        return df

    # ---------------------------------------------------------

    def remove_short_rows(self, df):

        df = df[
            df["content"].str.len() >
            self.min_content_length
        ]

        return df

    # ---------------------------------------------------------

    def remove_contents(self, df):

        blacklist = [

            "contents",
            "table of contents",
            "index",
            "alphabetical index",
            "alphabetical list",

            "errata",

            "foreword",

            "copyright",

            "preface"

        ]

        mask = ~df["title"].fillna("").str.lower().isin(
            blacklist
        )

        return df[mask]

    # ---------------------------------------------------------

    def remove_cross_references(self, df):

      mask = []

      for _, row in df.iterrows():

          title = str(row["title"]).strip()
          clause = str(row["clause_number"]).strip().lower()

          remove = False

          if self.cross_reference_pattern.match(title):
              remove = True

          if clause in {"to", "from", "of", "and"}:
              remove = True

          mask.append(not remove)

      return df[mask].copy()

    # ---------------------------------------------------------

    def normalize_clause_numbers(self, df):

        numbers = []

        for clause in df["clause_number"]:

            clause = str(clause)

            clause = clause.strip()

            clause = clause.replace("Clause ", "")

            clause = clause.replace("Sub-Clause ", "")

            clause = clause.replace("Article ", "")

            clause = clause.replace("Section ", "")

            clause = clause.strip()

            numbers.append(clause)

        df["clause_number"] = numbers

        return df

    # ---------------------------------------------------------

    def remove_invalid_clause_numbers(self, df):

        mask = []

        for value in df["clause_number"]:

            value = str(value).strip()

            if self.valid_clause_pattern.match(value):

                mask.append(True)

            else:

                mask.append(False)

        return df[mask]

    # ---------------------------------------------------------

    def remove_duplicate_clause_numbers(self, df):

      columns = []

      if "contract_name" in df.columns:
          columns.append("contract_name")

      if "clause_number" in df.columns:
          columns.append("clause_number")

      if not columns:
          return df

      return df.drop_duplicates(
          subset=columns,
          keep="first"
      )
    # ---------------------------------------------------------

    def remove_duplicate_content(self, df):

      columns = []

      if "contract_name" in df.columns:
          columns.append("contract_name")

      if "content" in df.columns:
          columns.append("content")

      if not columns:
          return df

      return df.drop_duplicates(
          subset=columns,
          keep="first"
      )

    # ---------------------------------------------------------

    def clean_whitespace(self, df):

      df = df.copy()

      df["title"] = (
          df["title"]
          .fillna("")
          .str.replace(r"\s+", " ", regex=True)
          .str.strip()
      )

      df["content"] = (
          df["content"]
          .fillna("")
          .str.replace(r"\s+", " ", regex=True)
          .str.strip()
      )

      return df

    # ---------------------------------------------------------

    def remove_ocr_noise(self, df):

        noise = [

            "....",

            ".....",

            ".......",

            "___",

            "©",

            "www.",

            "ISBN",

        ]

        for word in noise:

            df = df[
                ~df["content"].str.contains(
                    word,
                    case=False,
                    na=False,
                    regex=False,
                )
            ]

        return df

    # ---------------------------------------------------------

    def sort(self, df):

      columns = []

      if "contract_name" in df.columns:
          columns.append("contract_name")

      if "clause_number" in df.columns:
          columns.append("clause_number")

      if not columns:
          return df

      return df.sort_values(by=columns)

    # ---------------------------------------------------------

    def clean(self, csv_path):

      df = self.load(csv_path)

      print(f"Loaded: {len(df)}")

      df = self.remove_empty_rows(df)
      df = self.remove_short_rows(df)
      df = self.remove_contents(df)
      df = self.remove_cross_references(df)
      df = self.normalize_clause_numbers(df)
      df = self.remove_invalid_clause_numbers(df)
      df = self.remove_duplicate_clause_numbers(df)
      df = self.remove_duplicate_content(df)
      df = self.clean_whitespace(df)
      df = self.remove_ocr_noise(df)
      df = self.sort(df)

      df = df.reset_index(drop=True)

      print(f"Remaining: {len(df)}")

      return df