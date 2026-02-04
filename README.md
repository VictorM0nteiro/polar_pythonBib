# Polar Testing Project

## Overview
This project demonstrates the use of the Polars library for advanced data manipulation and analysis. The main script processes customer data from a CSV file and simulates sales data to perform various transformations, joins, and analyses.

## Features
- **Data Preparation**: Reads customer data from a CSV file and generates a synthetic sales dataset.
- **Data Transformation Pipeline**:
  - Cleans and engineers features, such as converting city names to uppercase and extracting postal regions.
  - Implements conditional logic to classify customers by macro-region.
  - Performs a left join to integrate sales data with customer data.
  - Handles missing values by filling them with default values.
- **Advanced Analysis**:
  - Uses window functions to calculate metrics like the total number of customers per city and state.
  - Computes the percentage representation of cities within states.
- **Filtering and Sorting**: Filters data to include only customers from the Southeast region, large cities, and those with significant sales, and sorts the results by sales value.

## Requirements
- Python
- Polars
- NumPy

## How to Run
1. Ensure you have Python installed on your system.
2. Install the required libraries:
   ```bash
   pip install polars numpy
   ```
3. Place the `olist_customers_dataset.csv` file in the project directory.
4. Run the script:
   ```bash
   python main.py
   ```

## Output
- Displays the top 10 customers based on sales value.
- Provides summary statistics of total sales by state for the filtered data.

## File Structure
- `main.py`: The main script containing the data processing pipeline.
- `olist_customers_dataset.csv`: The input dataset containing customer information.

## Notes
- The sales data is simulated for demonstration purposes.
- The project highlights the efficiency and simplicity of the Polars library for data analysis tasks.
