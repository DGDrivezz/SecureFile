import pandas as pd
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_csv_report(results):

    output = BytesIO()

    file_info = results.get("file_info", {})
    hashes = results.get("hashes", {})
    benchmarks = results.get("benchmark_results", {})
    avalanche = results.get("avalanche")

    rows = [
        ["Category", "Property", "Value"]
    ]

    # File information
    for key, value in file_info.items():
        rows.append(["File Information", key, str(value)])

    # Hash values
    for algorithm, value in hashes.items():
        rows.append(["Hash Results", algorithm, str(value)])

    # Benchmark results
    for algorithm, result in benchmarks.items():

        if isinstance(result, dict):
            average_time = result.get("average_time", 0)
        else:
            average_time = result

        rows.append([
            "Performance",
            algorithm,
            str(average_time)
        ])

    # Avalanche results
    if avalanche:

        for key, value in avalanche.items():
            rows.append([
                "Avalanche Effect",
                key,
                str(value)
            ])

    df = pd.DataFrame(
        rows[1:],
        columns=rows[0]
    )

    df.to_csv(
        output,
        index=False
    )

    output.seek(0)

    return output.getvalue()


def generate_pdf_report(results):

    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    file_info = results.get("file_info", {})
    hashes = results.get("hashes", {})
    benchmarks = results.get("benchmark_results", {})
    avalanche = results.get("avalanche")

    # Title
    story.append(
        Paragraph("SecureFile Analysis Report", styles["Title"])
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph("File Information", styles["Heading2"])
    )

    file_data = [
        ["Property", "Value"]
    ]

    for key, value in file_info.items():
        file_data.append([str(key), str(value)])

    file_table = Table(
        file_data,
        colWidths=[150, 350]
    )

    file_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D3557")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("WORDWRAP", (0, 0), (-1, -1), True),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(file_table)
    story.append(Spacer(1, 20))

    # Hash results
    story.append(
        Paragraph("Cryptographic Hashes", styles["Heading2"])
    )

    hash_data = [
        ["Algorithm", "Hash Value"]
    ]

    for algorithm, value in hashes.items():
        hash_data.append([algorithm, str(value)])

    hash_table = Table(
        hash_data,
        colWidths=[100, 400]
    )

    hash_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D3557")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("WORDWRAP", (0, 0), (-1, -1), True),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(hash_table)
    story.append(Spacer(1, 20))

    # Performance
    story.append(
        Paragraph("Performance Comparison", styles["Heading2"])
    )

    performance_data = [
        ["Algorithm", "Average Time (seconds)"]
    ]

    for algorithm, result in benchmarks.items():

        if isinstance(result, dict):
            average_time = result.get("average_time", 0)
        else:
            average_time = result

        performance_data.append([
            algorithm,
            str(average_time)
        ])

    performance_table = Table(performance_data)

    performance_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D3557")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(performance_table)

    # Avalanche Effect
    story.append(Spacer(1, 20))

    story.append(
        Paragraph("Avalanche Effect", styles["Heading2"])
    )

    if avalanche:

        avalanche_data = [
            ["Property", "Value"]
        ]

        for key, value in avalanche.items():
            avalanche_data.append([str(key), str(value)])

        avalanche_table = Table(
            avalanche_data,
            colWidths=[150, 350]
        )

        avalanche_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1D3557")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("WORDWRAP", (0, 0), (-1, -1), True),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
        ]))

        story.append(avalanche_table)

    else:
        story.append(
            Paragraph(
                "Avalanche test was unavailable for this file.",
                styles["Normal"]
            )
        )

    document.build(story)

    output.seek(0)

    return output.getvalue()