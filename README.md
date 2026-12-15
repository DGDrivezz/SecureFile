# SecureFile
### A File Integrity Verification System Using Comparative Cryptographic Hashing Algorithms

---

# 1. How to Install and Run SecureFile

Follow these steps to run SecureFile on your computer.

## Requirements

- Python 3.15.3
- pip (Python package installer)
- Windows, macOS, or Linux

## Step 1: Download or Clone the Project

Open the project folder in VS Code.

Open the terminal and navigate to the project directory:

```powershell
cd "C:\Testing Softwares\SecureFile"
```

Change the path if your project is stored somewhere else.

## Step 2: Create a Virtual Environment

Create an isolated Python environment:

```powershell
python -m venv .venv
```

## Step 3: Activate the Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

## Step 4: Install Dependencies

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the required packages:

```powershell
python -m pip install -r requirements.txt
```

If you also want to run the project's tests, install the development dependencies:

```powershell
python -m pip install -r requirements-dev.txt
```

## Step 5: Run SecureFile

Start the application:

```powershell
python -m streamlit run app.py
```

Streamlit will start the application and provide a local URL, usually:

```text
http://localhost:8501
```

Open this address in your web browser.

## Step 6: Run Tests (Optional)

To execute the automated tests:

```powershell
python -m pytest
```

---

# 2. Project Overview

SecureFile is a file integrity verification system developed using Python and Streamlit.

The main purpose of this project is to calculate and compare cryptographic hash values of files using different hashing algorithms.

A hash is a fixed-length value generated from the contents of a file. Even a small change in the file can produce a completely different hash value.

SecureFile allows users to:

- Generate hash values for files.
- Compare different cryptographic hashing algorithms.
- Verify whether a file has been changed.
- Study the performance of hashing algorithms.
- Examine the avalanche effect.
- Save and manage previous analyses.
- Generate downloadable reports.

The project focuses on understanding how different cryptographic hashing algorithms perform when processing files.

# 3. Project Objectives

The main objectives of SecureFile are:

1. Implement multiple cryptographic hashing algorithms.
2. Generate hash values from uploaded files.
3. Compare the performance of different algorithms.
4. Verify file integrity using hash comparisons.
5. Demonstrate the avalanche effect in cryptographic hashing.
6. Store previous analysis results in a database.
7. Present results through an interactive user interface.
8. Generate PDF and CSV reports.

# 4. Cryptographic Hashing Algorithms

SecureFile implements four cryptographic hashing algorithms.

## SHA-256

SHA-256 is part of the SHA-2 family. It generates a 256-bit hash value, represented by 64 hexadecimal characters.

## SHA-512

SHA-512 is also part of the SHA-2 family. It generates a 512-bit hash value, represented by 128 hexadecimal characters.

## SHA3-256

SHA3-256 belongs to the SHA-3 family. It uses a different internal design from SHA-2 and generates a 256-bit hash value.

## BLAKE2b-256

BLAKE2b is a cryptographic hashing algorithm designed for high performance. SecureFile uses its 256-bit digest configuration.

## Algorithm Comparison

| Algorithm | Hash Size | Family |
|---|---:|---|
| SHA-256 | 256 bits | SHA-2 |
| SHA-512 | 512 bits | SHA-2 |
| SHA3-256 | 256 bits | SHA-3 |
| BLAKE2b-256 | 256 bits | BLAKE2 |

The project compares these algorithms based on their hashing performance and behavior.

# 5. Main Features

## Dashboard

The dashboard provides an overview of SecureFile and gives users access to the main application sections.

## File Analysis

Users can upload files and generate hash values using all four implemented algorithms.

The analysis section also provides file information and hashing results.

## File Verification

Users can upload a file and compare its calculated hash with an expected hash value.

This helps identify whether the file contents have changed.

## Hash Calculator

This section allows users to calculate hash values using a selected algorithm.

It provides a simple way to generate and inspect individual hash values.

## Performance Lab

The Performance Lab allows users to compare the performance of the implemented hashing algorithms.

It provides benchmark results and visual comparisons to help study their behavior.

## Avalanche Effect

The avalanche effect demonstrates how a small change in input data can produce a significantly different hash value.

This feature helps users understand an important property of cryptographic hashing.

## Saved Analysis

Previous analysis results can be saved in the database.

Users can search, view, and manage their saved analysis records.

## Download Manager

The Download Manager allows users to download files through the application and work with their downloaded files.

It also supports checksum verification and file analysis.

## Project Overview

This section explains the project, its objectives, algorithms, workflow, and technologies.

## Settings

The Settings section provides application configuration and data-management options.

## Report Generation

SecureFile supports exporting analysis results into:

- PDF reports
- CSV files

# 6. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application interface |
| Pandas | Data handling and processing |
| Plotly | Interactive charts and visualizations |
| Requests | Downloading files from URLs |
| ReportLab | PDF report generation |
| SQLite | Storing analysis history |
| Hashlib | Cryptographic hashing |
| Pytest | Automated testing |

# 7. Project Implementation

The project was developed in separate modules to keep the code organized and easier to maintain.

## Frontend Development

The user interface was developed using Streamlit.

The interface includes:

- Dark-themed visual design.
- Horizontal navigation.
- Separate pages for different features.
- Interactive controls and file upload areas.
- Result displays and data visualizations.
- Consistent styling through a custom CSS file.

## Backend Development

The backend was divided into separate Python modules.

The core functionality includes:

- File hashing.
- File information extraction.
- Hash verification.
- Performance benchmarking.
- Avalanche effect calculations.
- File downloading.
- Report generation.

## Database Development

SQLite was used to store previous analysis results.

The database supports saving, retrieving, and deleting analysis records.

## Testing

Pytest was used to create and execute automated tests for project functionality.

# 8. Application Workflow

The general workflow of SecureFile is:

1. The user opens the application.
2. The user selects a feature from the navigation bar.
3. The user uploads a file or provides the required input.
4. SecureFile processes the input using the selected functionality.
5. Hash values and analysis results are generated.
6. The results are displayed through the interface.
7. The user can save results, verify integrity, or export reports.

# 9. Project Structure

The project is organized into the following folders and files:

```text
SecureFile/
│
├── app.py
│
├── assets/
│   └── style.css
│
├── core/
│   ├── hashing.py
│   ├── analyzer.py
│   ├── benchmark.py
│   ├── avalanche.py
│   ├── verification.py
│   ├── file_info.py
│   ├── downloader.py
│   └── report_generator.py
│
├── database/
│   └── db.py
│
├── pages/
│   ├── dashboard.py
│   ├── file_analysis.py
│   ├── verification.py
│   ├── hash_calculator.py
│   ├── performance_lab.py
│   ├── saved_analysis.py
│   ├── download_manager.py
│   ├── project_overview.py
│   └── settings.py
│
├── reports/
│
├── storage/
│
├── tests/
│
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
└── README.md
```

**Note:** The project may contain additional files created during development or application use.

# 10. Dependencies

The main dependencies are listed in `requirements.txt`.

Current pinned versions:

| Package | Version |
|---|---|
| Streamlit | 1.68.0 |
| Pandas | 3.1.2 |
| Plotly | 7.2.0 |
| Requests | 2.34.2 |
| ReportLab | 5.1.3 |

Pytest is included separately in `requirements-dev.txt` for development and testing.

# 11. Important Notes

- SecureFile calculates cryptographic hashes; it does not encrypt files.
- File integrity verification depends on comparing a calculated hash with a trusted expected hash.
- A matching hash indicates that the file contents produce the same digest, but does not independently prove who created the file.
- The `.venv` directory is not included in the project submission because it can be recreated using the installation instructions.
- Generated reports and downloaded files may be stored in the project's designated folders.

# 12. Conclusion

SecureFile provides an interactive environment for studying cryptographic hashing algorithms and file integrity verification.

By implementing SHA-256, SHA-512, SHA3-256, and BLAKE2b-256, the project allows users to generate hashes, compare algorithm performance, verify file integrity, and explore the avalanche effect.

The application combines cryptographic functionality, database storage, performance analysis, and an interactive interface into one system.

The project demonstrates the practical use of cryptographic hashing in file integrity verification while providing a way to study and compare different hashing algorithms.

---

**Project Name:** SecureFile  
**Project Type:** Comparative Analysis of Algorithms  
**Primary Language:** Python  
**Framework:** Streamlit  
**Database:** SQLite