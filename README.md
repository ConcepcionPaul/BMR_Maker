# Cosmetics BMR Generator

A professional Batch Manufacturing Record (BMR) generator for cosmetics, developed by Fcstro OJT2025.

---

## Overview

The Cosmetics BMR Generator is a robust desktop application designed to automate and streamline the creation of Batch Manufacturing Records for cosmetic products. It empowers users to efficiently select client data from Excel files, input product and batch details, and generate a fully formatted BMR document using a customizable Word template.

---

## Features

- **Client & Product Selection:** Effortlessly browse and select clients and products from Excel files within a specified folder.
- **Template-Based Generation:** Utilize your own Word (.docx) template for consistent and professional BMR output.
- **Automated Data Extraction:** Seamlessly extracts raw materials and manufacturing procedures from Excel sheets.
- **Modern User Interface:** Intuitive and visually appealing GUI built with Tkinter for an enhanced user experience.
- **Persistent Configuration:** Automatically remembers your last-used template and client folder for maximum convenience.

---

## How It Works

1. **Select a Word Template:** Choose a .docx file to serve as your BMR template.
2. **Select Client Folder:** Specify a folder containing client Excel files (one file per client).
3. **Choose Client & Product:** Search for and select a client, then pick a product (sheet) from their Excel file.
4. **Generate BMR:** The application extracts all relevant data and populates your template, saving a new BMR document.

---

## Installation

1. **Clone or Download** this repository.
2. **Install Dependencies:**
   ```sh
   pip install openpyxl python-docx
   ```
3. **Run the Application:**
   ```sh
   python app.py
   ```

---

## Requirements

- Python 3.8 or higher
- `openpyxl` (for Excel file handling)
- `python-docx` (for Word document generation)
- Windows OS (tested and recommended)

---

## Developed By

**Fcstro OJT2025**

---

*For inquiries, support, or further information, please contact the developer or your OJT supervisor.*