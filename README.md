# 🇦🇷 Argentina Education & Public Libraries Analysis

This project analyzes public datasets from Argentina related to educational institutions, population demographics, and public libraries.

The data was cleaned, transformed into a relational model, queried using DuckDB (SQL), and analyzed through visualizations created with Pandas and Matplotlib.

The objective is to explore the relationship between educational infrastructure, population distribution, and the presence of public libraries across different departments and provinces of Argentina.

---

## 📖 Project Overview

This project integrates three public datasets published by the Argentine government to perform an end-to-end data analysis workflow.

The process includes:

- Data cleaning and preprocessing
- Relational data modeling
- SQL analysis using DuckDB
- Exploratory Data Analysis (EDA)
- Data visualization

---

## 📂 Datasets

The project integrates three public datasets:

- **Educational Institutions:** Official registry of educational establishments in Argentina.
- **Public Libraries:** Registry of CONABIP public libraries.
- **Population:** Population data organized by department and age.

The datasets are cleaned and transformed into a relational model before performing the analysis.

---

## 🛠 Technologies

- Python
- Pandas
- NumPy
- DuckDB
- Matplotlib

---

## 📊 Analysis Performed

The project answers the following questions:

1. Number of educational institutions by educational level for each department.
2. Number of public libraries founded since 1950.
3. Relationship between population, educational institutions, and public libraries.
4. Most frequently used email domain among public libraries in each department.

The results are exported as CSV files and complemented with graphical visualizations.

---

## 📁 Project Structure

```text
argentina-education-libraries-analysis/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── outputs/
│   ├── figures/
│   └── tables/
│
├── report/
│
├── src/
│   └── main.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🚀 How to Run

Clone the repository:

```bash
git clone https://github.com/luciamiramontes/argentina-education-libraries-analysis.git
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Run the project:

```bash
cd src
python main.py
```

The project will automatically:

- Clean the datasets
- Generate the relational tables
- Execute the SQL queries
- Export the query results
- Generate all visualizations

---

## 📄 Output

The project generates:

- Cleaned datasets (`data/processed`)
- SQL query results (`outputs/tables`)
- Figures (`outputs/figures`)

---

## 📈 Sample Results

The following visualizations are generated automatically when running the project.

### Public Libraries by Province

![Public Libraries by Province](outputs/figures/bibliotecas_por_provincia.png)

### Population vs. Educational Institutions

![Population vs Educational Institutions](outputs/figures/poblacion_vs_escuelas_por_nivel.png)


### Distribution of Educational Institutions by Province

![Distribution of Educational Institutions](outputs/figures/distribucion_establecimientos_por_sector.png)


### Educational Institutions vs. Public Libraries

![Educational Institutions vs Public Libraries](outputs/figures/relacion_poblacion_establecimientos_bibliotecas.png)

---

## 🎯 Skills Demonstrated

- Data Cleaning
- Data Preprocessing
- Relational Data Modeling
- SQL with DuckDB
- Exploratory Data Analysis (EDA)
- Data Visualization
- Python Programming

---

## 👥 Authors

Developed as part of the Data Laboratory course at the University of Buenos Aires (UBA).

- Marcos Matascuso
- Lucía Miramontes
- Florencia González Rouco

---

## 📜 License

This repository is shared for educational and portfolio purposes. The datasets belong to their respective public sources.