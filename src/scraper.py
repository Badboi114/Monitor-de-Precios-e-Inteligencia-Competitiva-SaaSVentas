"""
Web Scraper para Monitor de Precios - E-commerce España
Extrae precios de competidores usando técnicas de web scraping éticas y robustas
"""

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import re
from typing import Dict, List, Optional
from datetime import datetime
from loguru import logger
import yaml


class PriceScraper:
    """Scraper de precios para múltiples competidores"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Inicializa el scraper con configuración
        
        Args:
            config_path: Ruta al archivo de configuración
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.scraping_config = self.config['scraping']
        self.user_agent = self.scraping_config['user_agent']
        self.timeout = self.scraping_config['timeout_seconds']
        self.retry_attempts = self.scraping_config['retry_attempts']
        self.delay = self.scraping_config['delay_between_requests']
        
        logger.info("PriceScraper inicializado correctamente")
    
    def setup_selenium_driver(self) -> webdriver.Chrome:
        """
        Configura el driver de Selenium para scraping dinámico
        
        Returns:
            WebDriver de Chrome configurado
        """
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # Sin interfaz gráfica
        chrome_options.add_argument(f'user-agent={self.user_agent}')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(self.timeout)
        
        return driver
    
    def extract_price_from_text(self, text: str) -> Optional[float]:
        """
        Extrae el precio numérico de un texto
        
        Args:
            text: Texto que contiene el precio
            
        Returns:
            Precio como float o None si no se encuentra
        """
        # Patrones comunes de precios en España
        patterns = [
            r'(\d+[.,]\d{2})\s*€',  # 99,99 €
            r'€\s*(\d+[.,]\d{2})',  # € 99,99
            r'(\d+[.,]\d{2})',      # 99,99
            r'(\d+)\s*€',           # 99 €
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.replace('.', '').replace(',', '.'))
            if match:
                try:
                    price = float(match.group(1).replace(',', '.'))
                    return price
                except ValueError:
                    continue
        
        return None
    
    def scrape_amazon_es(self, product_name: str, product_url: str) -> Optional[Dict]:
        """
        Scraping específico para Amazon España
        
        Args:
            product_name: Nombre del producto
            product_url: URL del producto en Amazon
            
        Returns:
            Diccionario con información del precio
        """
        for attempt in range(self.retry_attempts):
            try:
                headers = {
                    'User-Agent': self.user_agent,
                    'Accept-Language': 'es-ES,es;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1'
                }
                
                response = requests.get(product_url, headers=headers, timeout=self.timeout)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'lxml')
                
                # Múltiples selectores para Amazon (cambian frecuentemente)
                price_selectors = [
                    'span.a-price-whole',
                    'span.a-offscreen',
                    'span#priceblock_ourprice',
                    'span#priceblock_dealprice',
                    'span.a-price span.a-offscreen'
                ]
                
                price_text = None
                for selector in price_selectors:
                    element = soup.select_one(selector)
                    if element:
                        price_text = element.get_text(strip=True)
                        break
                
                if price_text:
                    price = self.extract_price_from_text(price_text)
                    if price:
                        logger.info(f"Amazon ES - {product_name}: {price}€")
                        return {
                            'competidor': 'Amazon España',
                            'producto': product_name,
                            'precio': price,
                            'moneda': 'EUR',
                            'url': product_url,
                            'timestamp': datetime.now().isoformat(),
                            'disponible': True
                        }
                
                time.sleep(self.delay)
                
            except requests.exceptions.RequestException as e:
                logger.warning(f"Intento {attempt + 1}/{self.retry_attempts} fallido para Amazon: {e}")
                time.sleep(self.delay * (attempt + 1))
        
        logger.error(f"No se pudo extraer precio de Amazon para {product_name}")
        return None
    
    def scrape_elcorteingles(self, product_name: str, product_url: str) -> Optional[Dict]:
        """
        Scraping específico para El Corte Inglés
        
        Args:
            product_name: Nombre del producto
            product_url: URL del producto
            
        Returns:
            Diccionario con información del precio
        """
        driver = None
        try:
            driver = self.setup_selenium_driver()
            driver.get(product_url)
            
            # Esperar a que el precio cargue
            wait = WebDriverWait(driver, self.timeout)
            price_element = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".product-price, .prices__current"))
            )
            
            price_text = price_element.text
            price = self.extract_price_from_text(price_text)
            
            if price:
                logger.info(f"El Corte Inglés - {product_name}: {price}€")
                return {
                    'competidor': 'El Corte Inglés',
                    'producto': product_name,
                    'precio': price,
                    'moneda': 'EUR',
                    'url': product_url,
                    'timestamp': datetime.now().isoformat(),
                    'disponible': True
                }
            
        except Exception as e:
            logger.error(f"Error scraping El Corte Inglés: {e}")
        finally:
            if driver:
                driver.quit()
        
        return None
    
    def scrape_mediamarkt(self, product_name: str, product_url: str) -> Optional[Dict]:
        """
        Scraping específico para MediaMarkt España
        
        Args:
            product_name: Nombre del producto
            product_url: URL del producto
            
        Returns:
            Diccionario con información del precio
        """
        driver = None
        try:
            driver = self.setup_selenium_driver()
            driver.get(product_url)
            
            # Esperar a que el precio cargue
            wait = WebDriverWait(driver, self.timeout)
            price_element = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-test='mms-product-price']"))
            )
            
            price_text = price_element.text
            price = self.extract_price_from_text(price_text)
            
            if price:
                logger.info(f"MediaMarkt - {product_name}: {price}€")
                return {
                    'competidor': 'MediaMarkt',
                    'producto': product_name,
                    'precio': price,
                    'moneda': 'EUR',
                    'url': product_url,
                    'timestamp': datetime.now().isoformat(),
                    'disponible': True
                }
            
        except Exception as e:
            logger.error(f"Error scraping MediaMarkt: {e}")
        finally:
            if driver:
                driver.quit()
        
        return None
    
    def scrape_all_competitors(self, products_data: List[Dict]) -> List[Dict]:
        """
        Scraping de todos los competidores para una lista de productos
        
        Args:
            products_data: Lista de diccionarios con info de productos
                          [{'nombre': 'iPhone 15', 'urls': {'amazon': '...', 'eci': '...'}}]
        
        Returns:
            Lista de resultados de scraping
        """
        results = []
        
        for product in products_data:
            product_name = product['nombre']
            urls = product.get('urls', {})
            
            logger.info(f"Scraping precios para: {product_name}")
            
            # Amazon España
            if 'amazon' in urls:
                result = self.scrape_amazon_es(product_name, urls['amazon'])
                if result:
                    results.append(result)
                time.sleep(self.delay)
            
            # El Corte Inglés
            if 'elcorteingles' in urls:
                result = self.scrape_elcorteingles(product_name, urls['elcorteingles'])
                if result:
                    results.append(result)
                time.sleep(self.delay)
            
            # MediaMarkt
            if 'mediamarkt' in urls:
                result = self.scrape_mediamarkt(product_name, urls['mediamarkt'])
                if result:
                    results.append(result)
                time.sleep(self.delay)
        
        logger.info(f"Scraping completado: {len(results)} precios extraídos")
        return results


# Ejemplo de uso
if __name__ == "__main__":
    # Configurar logging
    logger.add("logs/scraper.log", rotation="10 MB")
    
    # Productos de ejemplo
    productos_ejemplo = [
        {
            'nombre': 'iPhone 15 Pro 256GB',
            'urls': {
                'amazon': 'https://www.amazon.es/dp/B0CHXB8W4Y',
                # Agregar URLs reales de productos
            }
        }
    ]
    
    scraper = PriceScraper()
    resultados = scraper.scrape_all_competitors(productos_ejemplo)
    
    for resultado in resultados:
        print(f"{resultado['competidor']}: {resultado['producto']} - {resultado['precio']}€")
