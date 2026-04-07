from docx import Document
import os

def generate_docx(survey):
    os.makedirs("data/exports", exist_ok=True)
    doc = Document()
    doc.add_heading("Ingatlanfelmérés", level=1)
    doc.add_paragraph(f"Dátum: {survey.created_at}")
    doc.add_paragraph(f"Belmagasság: {survey.height_m:.2f} m")
    for i, room in enumerate(survey.rooms, 1):
        doc.add_heading(f"{i}. Helyiség: {room.name}", level=2)
        doc.add_paragraph(f"Szélesség: {room.width_m:.2f} m")
        doc.add_paragraph(f"Hosszúság: {room.length_m:.2f} m")
        doc.add_paragraph(f"Padló: {room.floor_area_m2:.2f} m²")
        doc.add_paragraph(f"Mennyezet: {room.ceiling_area_m2:.2f} m²")
        doc.add_paragraph(f"Oldalfalak: {room.wall_area_m2(survey.height_m):.2f} m²")
        doc.add_paragraph(f"Konnektorok: {room.sockets_count}")
        doc.add_paragraph(f"Kapcsolók: {room.switches_count}")
        doc.add_paragraph(f"Lámpák: {room.lights_count}")
        doc.add_paragraph("Hibák:")
        doc.add_paragraph(f"  - Konnektor: {'igen' if room.socket_issue else 'nem'}")
        doc.add_paragraph(f"  - Kapcsoló: {'igen' if room.switch_issue else 'nem'}")
        doc.add_paragraph(f"  - Lámpa: {'igen' if room.light_issue else 'nem'}")
        if room.notes:
            doc.add_paragraph(f"Megjegyzés: {room.notes}")
    path = f"data/exports/{survey.id}.docx"
    doc.save(path)
    return path
