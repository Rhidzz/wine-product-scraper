import requests
from bs4 import BeautifulSoup as BS
import pandas as pd
import time
import random
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

product_link = []
products = []

def get_source_code(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/77.0.3865.75Safari/537.36'}
    resp = requests.get(url, headers=headers, timeout=30)
    soup = BS(resp.content, "html.parser")
    return soup

def get_driver():

    # Selenium Manager handles ChromeDriver setup for current Selenium versions.
    driver = webdriver.Chrome()
    url = 'https://www.wine.com/auth/signin?'
    response = driver.get(url)
    time.sleep(2)
    try:
        driver.find_element(By.XPATH, '//*[@id="promoBarModal"]/div/a/i').click()
    except Exception as e:
        pass
    username = driver.find_element(By.XPATH, '//*[@id="signinFormEmail"]')
    password = driver.find_element(By.XPATH, '//*[@id="signinFormPassword"]')

    email = os.getenv("WINE_SITE_EMAIL")
    site_password = os.getenv("WINE_SITE_PASSWORD")
    if not email or not site_password:
        raise RuntimeError("Set WINE_SITE_EMAIL and WINE_SITE_PASSWORD before running.")
    username.send_keys(email)
    password.send_keys(site_password)
    driver.find_element(By.XPATH, "/html/body/div[1]/main/div/form/button").click()
    time.sleep(2)
    driver.find_element(By.XPATH, '/html/body/header/div[3]/div/a[1]').click()
    driver.find_element(By.XPATH, '//*[@id="stateSelect-header"]/option[6]').click()
    # scroll_bar_timeout(driver)
    get_product_link(driver)
    

def get_product_link(driver):

    time.sleep(5)
    soup = BS(driver.page_source, "html.parser")
    href = soup.select('nav > section.mainNav_section.mainNav_section-region.mainNavList_item-level0 > a')[0]
    link = 'https://www.wine.com' + href.get('href')

    page_number = 1
    time.sleep(10)
    while page_number <= 2:
        url = f"{link}/{page_number}"
        print(url)
        soup = get_source_code(url)
    
        time.sleep(random.randint(10, 31))
        product_link_tags = soup.find_all('div', {'class': 'prodItemInfo'})
        if product_link_tags:
            for li in product_link_tags:
                for href in li.find_all('a', {'class': 'prodItemInfo_link'}):
                    product_url = 'https://www.wine.com' + href.get('href')
                    if product_url not in product_link:
                        product_link.append(product_url)
            print(len(product_link))
            page_number += 1
        else:
            print(f"No products found on page {page_number}; stopping pagination.")
            break

    print(len(product_link))
    get_product_detail(product_link)
    driver.quit()

def get_product_detail(product_link):

    """This function get the product details of all products"""

    for url in product_link:
        soup = get_source_code(url)
        
        try:
            product_name = soup.select('div.pipProdInfo > h1')[0].text
        except Exception as e:
            product_name = None
        
        try:
            product_price = '$' + soup.select('span.productPrice_price-regWhole')[0].text
        except Exception as e:
            product_price = None
        
        try:
            sale_price = '$' + soup.select('span.productPrice_price-saleWhole')[0].text
        except Exception as e:
            sale_price = None

        try:
            shipping_details = soup.find('div', {'class': 'prodItemStock_status'}).text
        except Exception as e:
            shipping_details = None

        try:
            unavailable = soup.select('div.productUnavailable > span')[0].text.split('$')[0].strip()
        except Exception as e:
            unavailable = None

        try:
            grapes = soup.find('a', {'class': 'pipOrigin_link'}).text
        except Exception as e:
            grapes = None
        
        try:
            maker_origin= soup.select('span.prodItemInfo_originText > a')[0].text
        except Exception as e:
            maker_origin = None
        
        try:
            rating_1 = soup.select('div.prodInfo > ul.wineRatings_list > li')[0].text
        except Exception as e:
            rating_1 = None
        
        try:
            rating_2 = soup.select('div.prodInfo > ul.wineRatings_list > li:nth-child(2)')[0].text
        except Exception as e:
            rating_2 = None

        try:
            rating_3 = soup.select('div.prodInfo > ul.wineRatings_list > li:nth-child(3)')[0].text
        except Exception as e:
            rating_3 = None

        try:
            rating_4 = soup.select('div.prodInfo > ul.wineRatings_list > li:nth-child(4)')[0].text
        except Exception as e:
            rating_4 = None
        
        try:
            rating_5 = soup.select('div.prodInfo > ul.wineRatings_list > li:nth-child(5)')[0].text
        except Exception as e:
            rating_5 = None

        try:
            size = soup.find('span', {'class': 'prodAlcoholVolume_text'}).text + 'ML'
        except Exception as e:
            size = None
        
        try:
            alcohol = soup.find('span', {'class': 'prodAlcoholPercent_percent'}).text + '% ABV'
        except Exception as e:
            alcohol = None
        
        try:
            description = soup.find('div', {'class': 'pipWineNotes'}).text
        except Exception as e:
            description = None
        
        try:
            critical_acclaimed = soup.find('div', {'class': 'pipProfessionalReviews'}).text
        except Exception as e:
            critical_acclaimed = None
        
        try:
            image_url1 = soup.select('div > picture > img')[0]
            image_url1 = 'https://www.wine.com' + image_url1['src']
        except Exception as e:
            image_url1 = None
        
        try:
            image_url2 = soup.select('div > span.pipThumb.pipThumb-1 > img')[0]['src']
            image_url2 = 'https://www.wine.com' + image_url2
        except Exception as e:
            image_url2 = None
    
        data = {"Date": time.ctime(),
                "Product Name": product_name,
                "Price": product_price, 
                "Sale Price": sale_price,
                "Shipping Details": shipping_details, 
                "Out of Stock": unavailable,
                "Grapes": grapes,
                "Maker & Origin": maker_origin,
                "Rating 1": rating_1,
                "Rating 2": rating_2,
                "Rating 3": rating_3,
                "Rating 4": rating_4,
                "Rating 5": rating_5,
                "Size": size,
                "Alcohol": alcohol,
                "Description": description,
                "Critically Acclaimed": critical_acclaimed,
                "Image Url 1": image_url1,
                "Image Url 2": image_url2,
                "Product Url": url
        }
        
        products.append(data)
        df = pd.DataFrame.from_dict(products, orient='columns')
        df.to_excel("wine_extract.xlsx", index=False)
        print('save to excel sheet')
        


get_driver()