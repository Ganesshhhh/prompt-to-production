- name: load_dataset
  description: >
    Loads the ward budget dataset from a CSV file, validates required columns,
    and identifies rows with null actual_spend values along with their reasons.

  input: >
    file_path: string (path to CSV file)

  output: >
    dataset: list/dictionary structure of rows
    null_report: list of rows where actual_spend is null including period, ward, category, and notes

  error_handling: >
    If file is missing or unreadable, raise an error and stop execution.
    If required columns (period, ward, category, budgeted_amount, actual_spend, notes) are missing,
    raise a validation error.
    If actual_spend contains null values, do not ignore them — return a structured null_report
    listing all such rows before any computation.

- name: compute_growth
  description: >
    Computes growth metrics (e.g., MoM) for a given ward and category using actual_spend values,
    producing a per-period table with formulas explicitly shown.

  input: >
    dataset: structured data from load_dataset
    ward: string (specific ward name)
    category: string (specific category name)
    growth_type: string (e.g., MoM)

  output: >
    growth_table: table with columns:
      period, ward, category, actual_spend, growth_value, formula_used, notes_if_any

  error_handling: >
    If ward or category not found in dataset, return an error.
    If growth_type is not provided or invalid, refuse computation and request clarification.
    If actual_spend is null for a row, do not compute growth — mark as NULL and include note.
    If previous period value required for growth calculation is null or missing,
    skip computation for that row and flag it.
    If an attempt is made to compute aggregated growth across multiple wards or categories,
    refuse execution.