"""
Création d'un Template Excel pour l'Audit de Conformité
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

def create_compliance_template(output_path='excel/compliance_template.xlsx'):
    """Crée un template Excel pour l'audit de conformité"""
    
    wb = Workbook()
    
    # Supprimer la feuille par défaut
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])
    
    # Styles
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Feuille 1: Résumé Exécutif
    ws_summary = wb.create_sheet("Résumé Exécutif")
    ws_summary['A1'] = "RAPPORT D'AUDIT DE CONFORMITÉ BANCAIRE"
    ws_summary['A1'].font = Font(bold=True, size=16)
    ws_summary['A1'].fill = header_fill
    ws_summary['A1'].font = Font(bold=True, size=16, color="FFFFFF")
    
    ws_summary['A3'] = "Date du Rapport:"
    ws_summary['B3'] = datetime.now().strftime("%Y-%m-%d")
    ws_summary['A4'] = "Période Analysée:"
    ws_summary['B4'] = "2023-01-01 au 2024-12-31"
    
    summary_data = [
        ["Métrique", "Valeur"],
        ["Total de Transactions", "=SUMIF(Transactions!A:A,\"<>\",Transactions!A:A)"],
        ["Montant Total (EUR)", "=SUM(Transactions!E:E)"],
        ["Transactions Suspectes", "=COUNTIF(Transactions!J:J,\"OUI\")"],
        ["Clients à Risque", "=COUNTA(UNIQUE(Transactions!B:B))"],
        ["Taux d'Anomalies (%)", "=C6/C5*100"]
    ]
    
    for row_idx, row_data in enumerate(summary_data, start=6):
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws_summary.cell(row=row_idx, column=col_idx)
            cell.value = value
            if row_idx == 6:
                cell.fill = header_fill
                cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal='center')
    
    # Feuille 2: Transactions Suspectes
    ws_transactions = wb.create_sheet("Transactions Suspectes")
    headers = ["ID Transaction", "ID Client", "Date", "Montant (EUR)", "Type", 
               "Catégorie", "Pays", "Score Risque", "Raison", "Action Requise"]
    
    for col_idx, header in enumerate(headers, start=1):
        cell = ws_transactions.cell(row=1, column=col_idx)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # Ajuster la largeur des colonnes
    column_widths = [18, 15, 12, 15, 12, 18, 8, 12, 25, 20]
    for col_idx, width in enumerate(column_widths, start=1):
        ws_transactions.column_dimensions[get_column_letter(col_idx)].width = width
    
    # Feuille 3: Analyse par Client
    ws_customers = wb.create_sheet("Analyse par Client")
    customer_headers = ["ID Client", "Segment", "Niveau Risque", "Nb Transactions", 
                        "Montant Total", "Montant Moyen", "Nb Anomalies", "Dernière Transaction"]
    
    for col_idx, header in enumerate(customer_headers, start=1):
        cell = ws_customers.cell(row=1, column=col_idx)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    customer_widths = [15, 15, 15, 15, 15, 15, 15, 18]
    for col_idx, width in enumerate(customer_widths, start=1):
        ws_customers.column_dimensions[get_column_letter(col_idx)].width = width
    
    # Feuille 4: Analyse Temporelle
    ws_temporal = wb.create_sheet("Analyse Temporelle")
    temporal_headers = ["Date", "Nb Transactions", "Montant Total", "Nb Anomalies", 
                        "Taux Anomalies (%)", "Nb Clients Uniques"]
    
    for col_idx, header in enumerate(temporal_headers, start=1):
        cell = ws_temporal.cell(row=1, column=col_idx)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.border = border
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    temporal_widths = [12, 15, 15, 15, 18, 18]
    for col_idx, width in enumerate(temporal_widths, start=1):
        ws_temporal.column_dimensions[get_column_letter(col_idx)].width = width
    
    # Feuille 5: Recommandations
    ws_recommendations = wb.create_sheet("Recommandations")
    ws_recommendations['A1'] = "RECOMMANDATIONS POUR L'AUDIT DE CONFORMITÉ"
    ws_recommendations['A1'].font = Font(bold=True, size=14)
    ws_recommendations['A1'].fill = header_fill
    ws_recommendations['A1'].font = Font(bold=True, size=14, color="FFFFFF")
    
    recommendations = [
        ["Priorité", "Recommandation", "Responsable", "Date Limite"],
        ["HAUTE", "Vérifier toutes les transactions > 10,000 EUR", "Équipe Compliance", "2024-12-31"],
        ["HAUTE", "Analyser les clients avec > 5 anomalies", "Équipe Risque", "2024-12-31"],
        ["MOYENNE", "Réviser les transactions dans pays étrangers", "Équipe Compliance", "2025-01-15"],
        ["MOYENNE", "Examiner les patterns de transactions multiples", "Équipe Analyse", "2025-01-15"],
        ["BASSE", "Mettre à jour les règles de détection", "Équipe Technique", "2025-02-01"]
    ]
    
    for row_idx, row_data in enumerate(recommendations, start=3):
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws_recommendations.cell(row=row_idx, column=col_idx)
            cell.value = value
            if row_idx == 3:
                cell.fill = header_fill
                cell.font = header_font
            else:
                # Colorier selon la priorité
                if value == "HAUTE":
                    cell.fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
                    cell.font = Font(bold=True, color="FFFFFF")
                elif value == "MOYENNE":
                    cell.fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")
                elif value == "BASSE":
                    cell.fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center')
    
    rec_widths = [12, 50, 20, 15]
    for col_idx, width in enumerate(rec_widths, start=1):
        ws_recommendations.column_dimensions[get_column_letter(col_idx)].width = width
    
    # Sauvegarder
    import os
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    wb.save(output_path)
    print(f"Template Excel créé: {output_path}")


if __name__ == "__main__":
    create_compliance_template()
