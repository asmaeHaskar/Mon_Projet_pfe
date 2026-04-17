import io
import pandas as pd
from datetime import datetime
import numpy as np


def export_excel_report(data: pd.DataFrame) -> bytes:
    """Génère un rapport Excel professionnel multi-feuilles avec mise en forme avancée."""
    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        # ====================== FEUILLE 1 : DONNÉES COMPLÈTES ======================
        export_cols = ["Client_ID", "Age", "Depense", "Frequence", "Recency", "Segment_Label", 
                      "Risque_Churn", "Churn", "RFM_Score"]
        data[export_cols].to_excel(writer, sheet_name="Données Clients", index=False)

        # ====================== FEUILLE 2 : STATISTIQUES PAR SEGMENT ======================
        seg_stats = data.groupby("Segment_Label").agg(
            Nb_Clients=("Client_ID", "count"),
            Pourcentage=("Client_ID", lambda x: round(100 * len(x) / len(data), 1)),
            Age_Moyen=("Age", "mean"),
            Depense_Moy=("Depense", "mean"),
            Depense_Med=("Depense", "median"),
            Frequence_Moy=("Frequence", "mean"),
            Recency_Moy=("Recency", "mean"),
            RFM_Score_Moy=("RFM_Score", "mean"),
            Risque_Churn_Moy=("Risque_Churn", "mean"),
            Taux_Churn=("Churn", "mean")
        ).round(2).reset_index()
        seg_stats.to_excel(writer, sheet_name="Analyse Segments", index=False)

        # ====================== FEUILLE 3 : TOP RISQUE & VIP ======================
        top_risk = data.nlargest(30, "Risque_Churn")[
            ["Client_ID", "Segment_Label", "Age", "Depense", "Frequence", "Risque_Churn"]
        ]
        top_risk.to_excel(writer, sheet_name="Top Risque", index=False)

        top_vip = data.nlargest(20, "RFM_Score")[
            ["Client_ID", "Segment_Label", "Depense", "Frequence", "RFM_Score", "LTV" if "LTV" in data.columns else "Depense"]
        ]
        top_vip.to_excel(writer, sheet_name="Top VIP", index=False)

        # ====================== FEUILLE 4 : KPIs & RÉSUMÉ EXÉCUTIF ======================
        kpis = pd.DataFrame({
            "Indicateur": [
                "Date du rapport", "Total Clients", "Dépense Moyenne (€)", "Dépense Totale (€)",
                "Fréquence Moyenne", "Âge Moyen", "Clients à Risque Élevé (>70%)",
                "Clients à Risque Moyen", "Taux de Rétention Estimé (%)", "LTV Moyen (€)"
            ],
            "Valeur": [
                datetime.now().strftime("%d/%m/%Y %H:%M"),
                len(data),
                round(data["Depense"].mean(), 2),
                round(data["Depense"].sum(), 2),
                round(data["Frequence"].mean(), 2),
                round(data["Age"].mean(), 1),
                int((data["Risque_Churn"] > 0.7).sum()),
                int(((data["Risque_Churn"] >= 0.3) & (data["Risque_Churn"] <= 0.7)).sum()),
                round((1 - (data["Risque_Churn"] > 0.5).sum() / len(data)) * 100, 1),
                round(data.get("LTV", data["Depense"]*data["Frequence"]).mean(), 0)
            ]
        })
        kpis.to_excel(writer, sheet_name="KPIs", index=False)

        # ====================== FEUILLE 5 : RECOMMANDATIONS STRATÉGIQUES ======================
        recommendations = pd.DataFrame({
            "Priorité": ["URGENT", "HAUTE", "MOYENNE", "MOYENNE"],
            "Action": [
                f"Recontacter les {int((data['Risque_Churn'] > 0.7).sum())} clients à haut risque",
                "Développer des offres cross-selling pour le segment Premium",
                "Lancer une campagne de réactivation pour les clients Declining",
                "Renforcer le programme de fidélité pour le segment Régulier"
            ],
            "Impact Estimé": ["Très Élevé", "Élevé", "Moyen", "Moyen"],
            "Segment Concerné": ["Tous", "Premium", "Occasionnel", "Régulier"]
        })
        recommendations.to_excel(writer, sheet_name="Recommandations", index=False)

    # Ajout de mise en forme basique (optionnel mais recommandé)
    workbook = writer.book
    for sheet in workbook.sheetnames:
        ws = workbook[sheet]
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width

    return buffer.getvalue()


# ================================================
# PDF REPORT - VERSION PROFESSIONNELLE
# ================================================
def export_pdf_report(data: pd.DataFrame) -> bytes:
    """Génère un rapport PDF professionnel et visuellement attractif."""
    try:
        from fpdf import FPDF

        class PDF(FPDF):
            def header(self):
                self.set_fill_color(10, 10, 15)
                self.rect(0, 0, 210, 30, "F")
                self.set_font("Helvetica", "B", 22)
                self.set_text_color(200, 255, 0)
                self.cell(0, 15, "FIDELITYIQ", ln=True, align="C")
                self.set_font("Helvetica", "", 12)
                self.set_text_color(139, 139, 160)
                self.cell(0, 8, "Rapport de Fidélisation Client - Intelligence Platform", ln=True, align="C")
                self.ln(5)

            def footer(self):
                self.set_y(-15)
                self.set_font("Helvetica", "I", 9)
                self.set_text_color(139, 139, 160)
                self.cell(0, 10, f"Page {self.page_no()} - Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", align="C")

        pdf = PDF(orientation="P", unit="mm", format="A4")
        pdf.set_auto_page_break(auto=True, margin=20)
        pdf.add_page()

        # ====================== FONCTIONS AUXILIAIRES ======================
        def section_title(title):
            pdf.set_font("Helvetica", "B", 16)
            pdf.set_text_color(200, 255, 0)
            pdf.cell(0, 10, title, ln=True)
            pdf.set_draw_color(200, 255, 0)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(8)

        def body_text(text, size=11, color=(232, 228, 220)):
            pdf.set_font("Helvetica", "", size)
            pdf.set_text_color(*color)
            pdf.multi_cell(0, 6, text)
            pdf.ln(3)

        # ====================== RÉSUMÉ EXÉCUTIF ======================
        section_title("1. RÉSUMÉ EXÉCUTIF")
        body_text(f"Date du rapport : {datetime.now().strftime('%d %B %Y')}")
        body_text(f"Nombre total de clients analysés : {len(data):,}")
        body_text(f"Dépense moyenne par client : {data['Depense'].mean():,.0f} €")
        body_text(f"Taux de rétention estimé : {round((1 - (data['Risque_Churn'] > 0.5).sum() / len(data)) * 100, 1)}%")
        body_text(f"Valeur client moyenne (RFM) : {data.get('RFM_Score', data['Depense']).mean():.1f}/15")

        # ====================== ANALYSE PAR SEGMENT ======================
        section_title("2. ANALYSE PAR SEGMENT")
        seg_stats = data.groupby("Segment_Label").agg(
            Clients=("Client_ID", "count"),
            Depense_Moy=("Depense", "mean"),
            Frequence_Moy=("Frequence", "mean"),
            Risque=("Risque_Churn", "mean")
        ).round(2)

        for seg, row in seg_stats.iterrows():
            color = "#c8ff00" if seg == "Premium" else ("#ffa040" if seg == "Régulier" else "#ff4b6e")
            body_text(f"• {seg} : {int(row['Clients'])} clients ({row['Clients']/len(data)*100:.1f}%)", color=(200,255,0))
            body_text(f"   Dépense moyenne : {int(row['Depense_Moy']):,} € | Fréquence : {row['Frequence_Moy']:.1f}x | Risque churn : {row['Risque']:.1%}")

        # ====================== RECOMMANDATIONS STRATÉGIQUES ======================
        section_title("3. RECOMMANDATIONS STRATÉGIQUES")
        high_risk = int((data["Risque_Churn"] > 0.7).sum())
        body_text(f"1. ACTION URGENTE : Recontacter les {high_risk} clients à haut risque de churn avec des offres personnalisées.")
        body_text("2. Développer un programme de fidélité renforcé pour le segment Régulier afin d'augmenter leur fréquence d'achat.")
        body_text("3. Exploiter le potentiel cross-selling sur le segment Premium (produits haut de gamme).")
        body_text("4. Mettre en place un système d'alertes automatiques pour les clients dont le risque churn dépasse 50%.")

        # ====================== CONCLUSION ======================
        pdf.ln(10)
        section_title("CONCLUSION")
        body_text("Ce rapport met en évidence une segmentation claire de votre base clients. "
                  "Une action ciblée sur les clients à risque et le développement du segment Premium permettront "
                  "d'améliorer significativement la rétention et le revenu par client.", size=11)

        # Output
        buffer = io.BytesIO()
        pdf_bytes = pdf.output()
        return bytes(pdf_bytes)

    except Exception as e:
        # Fallback ultra-robuste
        content = f"""FIDELITYIQ - RAPPORT DE FIDÉLISATION
Généré le : {datetime.now().strftime('%d/%m/%Y %H:%M')}

Total Clients : {len(data)}
Dépense Moyenne : {data['Depense'].mean():,.0f} €
Taux Rétention Estimé : {round((1 - (data['Risque_Churn'] > 0.5).sum() / len(data)) * 100, 1)}%

Rapport complet disponible dans la version Excel.
"""
        return content.encode("utf-8")