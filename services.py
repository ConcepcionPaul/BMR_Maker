# cosmetics_bmr/services.py
from openpyxl import load_workbook
from docx import Document
import os
import re

class ExcelService:
    def get_client_names(self, folder):
        if not os.path.exists(folder):
            return ["Select client folder first"]
        clients = [
            os.path.splitext(f)[0] 
            for f in os.listdir(folder) 
            if f.lower().endswith(('.xlsx', '.xls'))
        ]
        return clients or ["No clients found"]
    
    def get_sheet_names(self, path):
        try:
            wb = load_workbook(path)
            sheets = wb.sheetnames
            wb.close()
            return sheets
        except Exception as e:
            print(f"Error getting sheet names: {e}")
            return ["No sheets found"]
    
    def get_raw_materials(self, path, sheet_name):
        try:
            wb = load_workbook(path, data_only=True)
            sheet = wb[sheet_name]

            print(f"\n[DEBUG] Scanning sheet: {sheet_name} for raw materials")
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.value and "RAWMATS" in str(cell.value).upper():
                        print(f"[DEBUG] Found RAWMATS header at row {cell.row}")
                        materials = self._extract_materials(sheet, cell.row)
                        wb.close()
                        return materials

            print("[DEBUG] RAWMATS header not found.")
            wb.close()
            return None
        except Exception as e:
            print(f"[ERROR] Excel error in get_raw_materials: {e}")
            if 'wb' in locals():
                wb.close()
            return None
    
    def _extract_materials(self, sheet, header_row):
        materials = []
        headers = [str(cell.value).strip().upper() if cell.value else "" for cell in sheet[header_row]]
        print(f"[DEBUG] Extracted headers: {headers}")

        # Map columns with more flexible matching
        cols = {
            'name': self._find_column(headers, ["RAWMATS"]),
            'lot_no': self._find_column(headers, [""]),
            'supplier': self._find_column(headers, [""]),
            'qty_required': self._find_column(headers, ["USAGE IN KG"])
        }

        print(f"[DEBUG] Matched column indexes: {cols}")

        # Don't require supplier column - will leave blank if not found
        if None in [cols['name'], cols['lot_no'], cols['qty_required']]:
            print("[WARNING] Required columns were not found.")
            return None

        # Extract rows until we hit an empty row or end of sheet
        for row in sheet.iter_rows(min_row=header_row + 1):
            print(f"\n[DEBUG] Processing row {row[0].row}")  # Debug print
            print(f"[DEBUG] Row values: {[cell.value for cell in row]}")
            
            # Skip empty rows
            if not any(cell.value for cell in row):
                print(f"[DEBUG] Row {row[0].row} is empty - stopping extraction")
                break
                
            try:
                # Convert quantity from kg to grams
                qty_value = row[cols['qty_required']].value
                qty_kg = float(qty_value) if qty_value else 0
                qty_grams = qty_kg * 1000
                
                material = {
                    'name': str(row[cols['name']].value or "").strip(),
                    'lot_no': str(row[cols['lot_no']].value or "").strip(),
                    'supplier': str(row[cols['supplier']].value).strip() if cols['supplier'] is not None else "",
                    'qty_required': f"{qty_grams:.2f}"  # Format to 2 decimal places
                }
                
                if material['name']:
                    print(f"[DEBUG] Found material: {material}")
                    materials.append(material)
                else:
                    print("[DEBUG] Empty material name - skipping")
                    
            except (ValueError, TypeError) as e:
                print(f"[ERROR] Error converting quantity for row {row[0].row}: {e}")
                material = {
                    'name': str(row[cols['name']].value or "").strip(),
                    'lot_no': str(row[cols['lot_no']].value or "").strip(),
                    'supplier': str(row[cols['supplier']].value).strip() if cols['supplier'] is not None else "",
                    'qty_required': "0.00"  # Default to 0 grams if conversion fails
                }
                if material['name']:
                    materials.append(material)
            except IndexError as e:
                print(f"[ERROR] Row skipped due to column index error: {e}")
                print(f"[DEBUG] Problematic row: {[cell.value for cell in row]}")

        print(f"[DEBUG] Extracted {len(materials)} materials")
        return materials if materials else None
    
    def _find_column(self, headers, keywords):
        if not isinstance(keywords, list):
            keywords = [keywords]
            
        for i, header in enumerate(headers):
            if not header:
                continue
            header_text = str(header).upper()
            if any(kw.upper() in header_text for kw in keywords):
                print(f"[DEBUG] Found column '{header_text}' matching {keywords} at index {i}")
                return i
        print(f"[DEBUG] No column found matching keywords: {keywords}")
        return None
    
    def get_procedure(self, path, sheet_name):
        try:
            wb = load_workbook(path, data_only=True)
            sheet = wb[sheet_name]
            procedures = []
            found_procedure_section = False

            print(f"\n[DEBUG] Scanning sheet: {sheet_name} for procedures")
            
            # Look for "PROCEDURE" text in any cell
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.value and "PROCEDURE" in str(cell.value).upper():
                        found_procedure_section = True
                        print(f"[DEBUG] Found procedure header at row {cell.row}")
                        
                        # Get all rows below until empty row
                        for proc_row in sheet.iter_rows(min_row=cell.row + 1):
                            # Stop if we hit an empty row
                            if not any(cell.value for cell in proc_row):
                                print(f"[DEBUG] Encountered empty row at {proc_row[0].row} - stopping extraction")
                                break
                                
                            print(f"[DEBUG] Processing procedure row: {[cell.value for cell in proc_row]}")
                            
                            # Get step number (either from first cell or auto-increment)
                            first_cell = proc_row[0].value
                            if first_cell and str(first_cell).strip().isdigit():
                                step_num = str(first_cell).strip()
                            else:
                                step_num = str(len(procedures) + 1)
                            
                            # Get description (from appropriate cell)
                            description = ""
                            if len(proc_row) > 1 and proc_row[1].value:
                                description = str(proc_row[1].value).strip()
                            elif proc_row[0].value and not str(proc_row[0].value).strip().isdigit():
                                description = str(proc_row[0].value).strip()
                            
                            # Always add the step, even if description is empty
                            procedures.append({
                                'step': step_num,
                                'description': description,
                                'time_started': "",
                                'time_finished': "",
                                'performed_by': "",
                                'checked_by': ""
                            })
                            print(f"[DEBUG] Added procedure step {step_num} (description: '{description}')")
                        
                        break  # Stop after first procedure section
            
            wb.close()
            return procedures if found_procedure_section else None
        except Exception as e:
            print(f"[ERROR] Procedure extraction failed: {e}")
            if 'wb' in locals():
                wb.close()
            return None
    

class DocxService:
    def generate(self, template_path, save_path, client, materials, procedures=None):
        try:
            doc = Document(template_path)
            self._fill_document(doc, client, materials, procedures)
            doc.save(save_path)
            print("[DEBUG] Successfully generated BMR document")
            return True
        except Exception as e:
            print(f"[ERROR] DOCX generation error: {e}")
            return False
    
    def _fill_document(self, doc, client, materials, procedures=None):
        # Define all possible fields with default values
        fields = {
            "Client Name:": getattr(client, 'name', ''),
            "Product Name:": getattr(client, 'product_name', ''),
            "Address:": getattr(client, 'address', ''),
            "Batch Number:": getattr(client, 'batch_number', ''),
            "Manufacturing Date:": getattr(client, 'manufacturing_date', ''),
            "Expiry Date:": getattr(client, 'expiry_date', ''),
            "Brand:": getattr(client, 'brand', ''),
            "Product Code:": getattr(client, 'product_code', ''),
            "Type of Product:": getattr(client, 'product_type', ''),
            "Net Content Per Unit:": getattr(client, 'net_content', ''),
            "Batch Size:": getattr(client, 'batch_size', ''),
            "Theoretical Yield": getattr(client, 'theoretical_yield', ''),
            "Actual Yield": getattr(client, 'actual_yield', ''),
            "Percentage Yield": getattr(client, 'percentage_yield', '')
        }

        print("[DEBUG] Filling document fields")
        # Fill all tables in the document
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    self._fill_cell(cell, fields)
        
        # Fill materials table if materials exist
        if materials:
            print("[DEBUG] Processing materials table")
            for table in doc.tables:
                if self._fill_materials(table, materials):
                    print("[DEBUG] Successfully filled materials table")
                    break
        
        # Fill procedures if they exist
        if procedures:
            print("[DEBUG] Processing procedures table")
            for table in doc.tables:
                if self._fill_procedures(table, procedures):
                    print("[DEBUG] Successfully filled procedures table")
                    break
    
    def _fill_cell(self, cell, fields):
        for field, value in fields.items():
            if field in cell.text:
                for paragraph in cell.paragraphs:
                    if field in paragraph.text:
                        new_text = field + " " + str(value)
                        print(f"[DEBUG] Replacing '{paragraph.text}' with '{new_text}'")
                        paragraph.text = new_text

    def _fill_materials(self, table, materials):
        # Look for table with Material Name and Lot No headers
        header_found = False
        header_row_idx = -1
        
        for i, row in enumerate(table.rows):
            cell_texts = [cell.text.upper() for cell in row.cells]
            if ("MATERIAL" in " ".join(cell_texts) and 
                "LOT" in " ".join(cell_texts)):
                header_found = True
                header_row_idx = i
                print(f"[DEBUG] Found materials table header at row {i}")
                break
                
        if not header_found:
            print("[DEBUG] No material table found in document")
            return False
            
        print(f"[DEBUG] Identified material table header at row {header_row_idx}")
        
        # Clear existing rows below header (except header itself)
        for i in range(len(table.rows)-1, header_row_idx, -1):
            table._tbl.remove(table.rows[i]._tr)
        
        # Add new rows for materials
        for mat in materials:
            new_row = table.add_row()
            self._fill_row(new_row, mat)
        
        return True
    
    def _fill_procedures(self, table, procedures):
        # More flexible table identification
        header_found = False
        header_row_idx = -1
        
        for i, row in enumerate(table.rows):
            cell_texts = " ".join(cell.text.upper() for cell in row.cells)
            
            # Match multiple possible headers
            if (("STEP" in cell_texts and "DESCRIPTION" in cell_texts) or
                ("PROCESS" in cell_texts and "OPERATION" in cell_texts) or
                ("MANUFACTURING" in cell_texts and "PROCESS" in cell_texts)):
                header_found = True
                header_row_idx = i
                print(f"[DEBUG] Found manufacturing process table at row {i}")
                break
                
        if not header_found:
            print("[DEBUG] No manufacturing process table identified")
            return False
            
        # Clear existing procedure rows
        for i in range(len(table.rows)-1, header_row_idx, -1):
            table._tbl.remove(table.rows[i]._tr)
        
        # Add all procedure steps
        for proc in procedures:
            new_row = table.add_row()
            cells = new_row.cells
            
            # Map to available columns
            if len(cells) >= 1:
                cells[0].text = proc['step']
            if len(cells) >= 2:
                cells[1].text = proc['description']
            if len(cells) >= 5:
                cells[4].text = proc['performed_by']
            if len(cells) >= 6:
                cells[5].text = proc['checked_by']
            
            print(f"[DEBUG] Added procedure to table: {proc['step']} - {proc['description']}")
        
        return True

    def _fill_procedure_row(self, row, procedure):
        values = [
            procedure['step'],
            procedure['description'],
            procedure.get('time_started', ''),
            procedure.get('time_finished', ''),
            procedure.get('performed_by', ''),
            procedure.get('checked_by', '')
        ]
        print(f"[DEBUG] Adding procedure row: {values}")
        for i, value in enumerate(values):
            if i < len(row.cells):
                row.cells[i].text = str(value) if value else ""

    def _fill_row(self, row, material):
        values = [
            material['name'],
            "", # Lot No (left empty)
            "",  # Supplier (left empty)
            material['qty_required'],
            "",  # Quantity Issued (left empty)
            ""  # Checked by (left empty)
        ]
        print(f"[DEBUG] Adding material row: {values}")
        for i, value in enumerate(values):
            if i < len(row.cells):
                row.cells[i].text = str(value) if value else ""