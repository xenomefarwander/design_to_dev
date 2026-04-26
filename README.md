# PROD_Translations

Linguistic middleware and synchronization pipeline for PROD. This repository manages the transformation of raw data from the **Ditto** string server into simplified formats for XTM and finalizes them as production-ready Qt `.ts` files.

## Project Structure

- `ditto/`: Contains the **simplified source JSON files** transformed from raw server data, ready for ingestion by XTM.
- `plurals/`: Localized JSON files (post-translation) containing standard and pluralized strings (using `_one`, `_few`, `_many`, `_other` suffixes).
- `i18n/`: Production PROD Qt `.ts` files.
- `sync/`: Core integration scripts:
    - `source.py`: Updates `<source>` and `<extracomment>` in `.ts` production files.
    - `translations.py`: Syncs `plurals/*.json` content into `i18n/*.ts` `<numerusform>` blocks.
- `utilities/`: Maintenance scripts (e.g., raw-to-simple transformation, plural expansion).
- `projects.yaml`: Manifest for filtering PROD-specific projects from the Ditto server.
- `test/`: Mock data for demonstration and validation.

## Prerequisites

- **Environment**: Python 3.11+ (Conda `ditto` environment).
- **Dependencies**: `pip install lxml`.
- **API Access**: A `.env` file is required in the root directory:
  ```text
  DITTO_API_KEY=your_key_here