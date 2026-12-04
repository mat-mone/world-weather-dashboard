from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

import pandas as pd

driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))

driver.get("https://www.timeanddate.com/weather/?low=popular")

weather_data = []

try:
    rows = driver.find_elements(By.CSS_SELECTOR, "tbody tr")
    print(f"Rows found: {len(rows)}")

    for row in rows:
            
        city = row.find_element(By.CLASS_NAME, "tad-weather-table__city-cell").text.strip()

        country = row.find_element(By.CLASS_NAME, "tad-weather-table__country-cell").text.strip()
                      
        try:    
            condition_element = row.find_element(By.CLASS_NAME, "tad-weather-table__conditions-text")

            condition = condition_element.get_attribute("textContent").strip()

        except NoSuchElementException:
            condition = "Weather data unavailable"
            
        try:
            temperature = row.find_element(By.CLASS_NAME, "tad-weather-table__temperature-cell").text.strip()

        except NoSuchElementException:
            temperature = None

        try:
            wind = row.find_element(By.CLASS_NAME, "tad-weather-table__wind-cell").text.strip()

        except NoSuchElementException:
            wind = None

        try:
            time = row.find_element(By.CLASS_NAME, "tad-weather-table__time-cell").text.strip()

        except NoSuchElementException:
            time = None

        city_link = row.find_element(By.TAG_NAME, "a")

        url = city_link.get_attribute("href")

        weather_data.append({
            "City": city,
            "Country": country,
            "Condition": condition,
            "Temperature": temperature,
            "Wind": wind,
            "Time": time,
            "Url": url
        })
        
    for city_data in weather_data:

        driver.get(city_data["Url"])

        try:
            humidity = driver.find_element(By.XPATH, "//th[contains(text(),'Humidity')]/following-sibling::td").text
        except NoSuchElementException:
            humidity = None

        city_data["Humidity"] = humidity        

finally:
    driver.quit()

weather_raw = pd.DataFrame(weather_data)

# save raw data as csv
weather_raw.to_csv("weather_raw_data.csv", index=False)

# BEFORE CLEANING:
print("Before Cleaning - Raw Data:")
print()

print("raw data shape:")
print(weather_raw.shape)
print()

print("raw data head:")
print(weather_raw.head())
print()

print("missing values in each column:")
print(weather_raw.isna().sum())
print()

print("duplicate rows:", weather_raw.duplicated().sum())

# CLEANING / TRANSFORMATION:

# create working copy
weather_raw = pd.read_csv("weather_raw_data.csv")
weather_clean = weather_raw.copy()

# drop Url column
weather_clean = weather_clean.drop(columns=["Url"])
print("dropped 'Url' and it should not be part of the column labels below:")
print(weather_clean.columns)
print()

# convert humidity
weather_clean["Humidity"] = weather_clean["Humidity"].str.replace("%", "", regex=False)
weather_clean["Humidity"] = pd.to_numeric(weather_clean["Humidity"])
print("Humidity:")
print(weather_clean["Humidity"].head())
print()

# convert temperature
weather_clean["Temperature"] = weather_clean["Temperature"].str.replace(" °F", "", regex=False)
weather_clean["Temperature"] = pd.to_numeric(weather_clean["Temperature"], errors="coerce")
print("Temperature:")
print(weather_clean["Temperature"].head())
print()

# convert wind
weather_clean["Wind"] = weather_clean["Wind"].str.replace(" mph", "", regex=False)
weather_clean["Wind"] = pd.to_numeric(weather_clean["Wind"], errors="coerce")
print("Wind:")
print(weather_clean["Wind"].head())

# chech data types
print()
print("data types:")
print(weather_clean.dtypes)

# AFTER CLEANING:
print("After Cleaning - Clean Data:")
print()

print("clean data shape:")
print(weather_clean.shape)
print()

print("clean data head:")
print(weather_clean.head())
print()

print("missing values in each column:")
print(weather_clean.isna().sum())

# save clean data as csv
# weather_clean.to_csv("weather_clean_data.csv", index=False)
